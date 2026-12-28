"""Runs the real pipeline and API on a small amount of data in a temporary folder."""
from datetime import date

import duckdb
import polars as pl
import pytest
from fastapi.testclient import TestClient

from cognistream import config, pipeline, warehouse
from cognistream.api import app
from cognistream.extract import extract
from cognistream.mock_apis import fetch
from cognistream.transform import slack_kind, transform

END, DAYS = date(2026, 12, 25), 14


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    patch = pytest.MonkeyPatch()
    patch.setattr(config, "DATA_DIR", tmp_path_factory.mktemp("data"))
    for source in config.SOURCES:
        extract(source, END, DAYS)
    pipeline.run_transform(END, DAYS)
    pipeline.run_flow()
    warehouse.load_duckdb()
    yield TestClient(app)
    patch.undo()


def test_mock_data_is_repeatable():
    assert fetch("slack", END) == fetch("slack", END)
    assert fetch("slack", date(2026, 12, 26)) == []  # Saturday


def test_clean_events(client):
    events = transform(END, DAYS)
    raw_ids = {r["id"] for d in range(14, 26) for r in fetch("github", date(2026, 12, d))}
    assert events["event_id"].is_unique().all()
    assert events.null_count().sum_horizontal().item() == 0
    assert events.filter(pl.col("source") == "github").height == len(raw_ids)  # no real record lost
    assert set(events["developer"]) == {p[0] for p in config.PEOPLE}


def test_slack_classification():
    assert slack_kind({"username": "CI Bot", "channel_type": "channel"}) == "ci_alert"
    assert slack_kind({"username": "Jira Bot", "channel_type": "channel"}) == "jira_bot"
    assert slack_kind({"username": None, "channel_type": "im"}) == "direct_message"
    assert slack_kind({"username": "Lucia", "channel_type": "channel"}) == "mention"


def test_planted_pattern_is_found(client):
    teams = {t["team"]: t for t in client.get("/api/teams").json()}
    assert teams["Team A"]["tax_percent"] > teams["Team B"]["tax_percent"] + 15
    assert client.get("/api/interruptions", params={"team": "Team A"}).json()["causes"][0]["cause"] == "ci_alert"


def test_api_numbers_match_the_database(client):
    with duckdb.connect(str(warehouse.db_path()), read_only=True) as db:
        commits = db.execute("SELECT sum(quantity) FROM events WHERE event_type = 'commit'").fetchone()[0]
    teams = client.get("/api/teams").json()
    assert client.get("/api/summary").json()["commits"] == commits == sum(t["commits"] for t in teams)


def test_timeline(client):
    day = client.get("/api/timeline", params={"developer": "Riya", "day": "2026-12-22"}).json()
    assert day["blocks"] and all(0 <= b["start_minute"] < b["end_minute"] <= 1440 for b in day["blocks"])


def test_bad_input_is_rejected(client):
    assert client.get("/api/summary", params={"team": "x' OR 1=1 --"}).status_code == 422
    assert client.get("/api/timeline", params={"developer": "Nobody", "day": "2026-12-22"}).status_code == 404


def test_reload_while_api_is_used(client):
    client.get("/api/summary")
    warehouse.load_duckdb()
    assert client.get("/api/summary").status_code == 200
