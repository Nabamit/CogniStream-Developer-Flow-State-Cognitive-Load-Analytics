"""Runs cleaning, loading and the API on tiny made-up files. The internet is never used."""
import io
import json
import zipfile
from datetime import datetime, timedelta

import polars as pl
import pytest
from fastapi.testclient import TestClient

from cognistream import config, kave, pipeline, survey, warehouse
from cognistream.api import app
from cognistream.transform import clean_events


def raw(rows):
    return pl.DataFrame([("Developer 01", *r) for r in rows], orient="row", schema=kave.SCHEMA)


def stamp(minute):
    return (datetime(2016, 5, 19, 10) + timedelta(minutes=minute)).isoformat() + ".1234567+02:00"


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    patch = pytest.MonkeyPatch()
    patch.setattr(config, "DATA_DIR", tmp_path_factory.mktemp("data"))
    kave.folder().mkdir(parents=True)
    # 100 minutes of work, 15 minutes away in another app, 30 more minutes
    rows = [(stamp(m), "00:00:01", "ActivityEvent", "") for m in [*range(101), *range(115, 146)]]
    rows += [(stamp(100), "00:00:00", "WindowEvent", "main:4"), (stamp(115), "00:00:00", "WindowEvent", "main:1")]
    raw(rows).write_parquet(kave.folder() / "01.parquet")

    header = [*survey.COLUMNS, "Country"]
    pro, wait = "I am a developer by profession", "Less than 15 minutes a day"
    people = [["1", pro, "Remote", "Agree", wait, wait, "Amount of technical debt;Tracking my work", "India"],
              ["2", pro, "Remote", "Disagree", wait, wait, "Tracking my work", "India"],
              ["3", pro, "Remote", "NA", wait, wait, "NA", "India"],                       # did not answer
              ["4", "I am learning to code", "NA", "Agree", "NA", "NA", "NA", "India"]]    # not a professional
    with zipfile.ZipFile(survey.path(), "w") as z:
        z.writestr("survey.csv", "\n".join(",".join(r) for r in [header, *people]))
    pipeline.run_transform()
    pipeline.run_flow()
    warehouse.load_duckdb()
    yield TestClient(app)
    patch.undo()


def test_machine_events_and_duplicates_are_removed():
    rows = [(stamp(1), "", "CommandEvent", "")] * 3 + [(stamp(2), "", "CommandEvent", "")]
    rows += [(stamp(3), "00:00:30", "ActivityEvent", "")] * 2 + [("broken", "", "EditEvent", "")]
    events, quality = clean_events(raw(rows))
    assert quality["events"].to_list() == [7, 3, 2, 1, 1]
    assert (events["end_time"] - events["event_time"]).to_list() == [timedelta(seconds=30)]
    assert events["event_time"][0].hour == 10  # the developer's own clock


@pytest.mark.parametrize("kind, detail, expected", [
    ("WindowEvent", "main:4", "left_editor"), ("WindowEvent", "main:1", "returned"), ("WindowEvent", "", "activity"),
    ("BuildEvent", "failed", "build_failed"), ("BuildEvent", "ok", "build_ok"),
    ("TestRunEvent", "1,2", "test_failed"), ("TestRunEvent", "1", "test_ok"),
    ("DebuggerEvent", "1", "debugging"), ("DebuggerEvent", "0", "activity")])
def test_event_types(kind, detail, expected):
    assert clean_events(raw([(stamp(0), "", kind, detail)]))[0]["event_type"].to_list() == [expected]


def test_private_details_are_never_kept():
    event = {"$type": "KaVE.Commons.Model.Events.VisualStudio.SolutionEvent, KaVE.Commons",
             "Target": "0Sln:C:\\Users\\secret.name\\work.sln", "TriggeredAt": stamp(0),
             "Duration": "00:00:01", "ActiveDocument": "0Doc:CSharp \\Secret\\Program.cs"}
    assert kave.read_event(json.dumps(event).encode()) == (stamp(0), "00:00:01", "SolutionEvent", "")


def test_sample_is_repeatable_and_within_budget():
    files = []
    for i in range(60):
        f = zipfile.ZipInfo(f"{i}.zip")
        f.compress_size = (i + 1) * 1_000_000
        files.append(f)
    chosen = kave.choose_files(files)
    assert chosen == kave.choose_files(files[::-1])
    assert sum(f.compress_size for f in chosen) <= config.KAVE_BUDGET_MB * 1e6
    assert all(2e6 <= f.compress_size <= 20e6 for f in chosen)


def test_whole_archive_is_never_downloaded(monkeypatch):
    class Whole(io.BytesIO):
        status = 200  # the server ignored the request for a part
    monkeypatch.setattr(kave.urllib.request, "urlopen", lambda *a, **k: Whole(b"x"))
    with pytest.raises(RuntimeError):
        kave.fetch_range("https://example.test/big.zip", 0, 10)


def test_focus_api(client):
    result = client.get("/api/focus").json()
    s = result["summary"]
    assert (s["blocks"], s["flow_blocks"], s["pauses"], s["long_periods"], s["periods_with_flow"]) == (2, 1, 1, 1, 1)
    assert [r["reason"] for r in result["reasons"]] == ["left_editor"]
    assert sum(x["blocks"] for x in result["lengths"]) == 2 and len(result["lengths"]) == 6


def test_survey_api(client):
    result = client.get("/api/survey").json()
    assert result["summary"] == {"developers": 2, "disrupted_percent": 50.0}
    assert result["frustrations"][0] == {"item": "Tracking my work", "percent": 100.0}


def test_timeline_api(client):
    day = client.get("/api/days").json()[0]
    blocks = client.get("/api/timeline", params={"developer": day["developer"], "day": day["day"]}).json()["blocks"]
    assert blocks[0]["start_minute"] == 600 and blocks[0]["label"] == "Switched to another app"
    assert client.get("/api/timeline", params={"developer": "x' OR 1=1 --", "day": day["day"]}).status_code == 404


def test_reload_while_api_is_used(client):
    client.get("/api/focus")
    warehouse.load_duckdb()
    assert client.get("/api/focus").status_code == 200
