"""Step 2: clean the four raw formats and merge them into one events table."""
import json
from datetime import date

import polars as pl

from . import config
from .extract import date_range, raw_path

UTC = pl.Datetime("us", "UTC")
EVENT_COLUMNS = ["event_id", "event_time", "end_time", "event_date", "developer", "team",
                 "source", "event_type", "quantity"]


def _read(source: str, end: date, days: int) -> list[dict]:
    records = []
    for day in date_range(end, days):
        records += json.loads(raw_path(source, day).read_text(encoding="utf-8"))
    return records


def _frame(rows: list[tuple]) -> pl.DataFrame:
    return pl.DataFrame(rows, orient="row", schema={
        "event_id": pl.String, "time_text": pl.String, "person_key": pl.String,
        "event_type": pl.String, "seconds": pl.Float64, "quantity": pl.Int64})


def _iso(column: str = "time_text") -> pl.Expr:
    return pl.col(column).str.to_datetime("%+", time_unit="us", time_zone="UTC", strict=False)


def clean_github(records: list[dict]) -> pl.DataFrame:
    types = {"PushEvent": "commit", "PullRequestEvent": "pull_request"}
    return _frame([(r["id"], r["created_at"], r["actor"]["login"], types.get(r["type"], "other"),
                    0.0, r["payload"].get("size") or 1) for r in records]
                  ).with_columns(event_time=_iso())


def slack_kind(record: dict) -> str:
    """Slack does not label interruptions, so work it out from the sender and channel."""
    sender = (record.get("username") or "").lower()
    if "ci" in sender.split():
        return "ci_alert"
    if "jira" in sender:
        return "jira_bot"
    return "direct_message" if record["channel_type"] == "im" else "mention"


def clean_slack(records: list[dict]) -> pl.DataFrame:
    return _frame([(f"sl-{r['delivered_to']}-{r['ts']}", r["ts"], r["delivered_to"], slack_kind(r), 0.0, 1)
                   for r in records]).with_columns(
        event_time=(pl.col("time_text").cast(pl.Float64) * 1_000_000).round().cast(pl.Int64)
        .cast(pl.Datetime("us")).dt.replace_time_zone("UTC"))


def clean_jira(records: list[dict]) -> pl.DataFrame:
    return _frame([(f"ji-{r['id']}", r["created"], r["author"]["accountId"], "ticket_update", 0.0, 1)
                   for r in records]).with_columns(
        event_time=pl.col("time_text").str.to_datetime(
            "%Y-%m-%dT%H:%M:%S%.3f%z", time_unit="us", strict=False).dt.convert_time_zone("UTC"))


def clean_activitywatch(records: list[dict]) -> pl.DataFrame:
    apps = {"Code.exe": "coding", "slack.exe": "slack_open"}
    rows = []
    for r in records:
        host = r["bucket"].split("_", 1)[1]
        rows.append((f"aw-{host}-{r['timestamp']}", r["timestamp"], host,
                     apps.get(r["data"]["app"], "other_app"), r["duration"], 1))
    return _frame(rows).with_columns(event_time=_iso())


CLEANERS = {"github": clean_github, "slack": clean_slack, "jira": clean_jira,
            "activitywatch": clean_activitywatch}


def people() -> pl.DataFrame:
    """One row per person per tool: which developer owns which ID."""
    rows = []
    for name, team, github, slack, jira, host in config.PEOPLE:
        ids = {"github": github, "slack": slack, "jira": jira, "activitywatch": host}
        rows += [(source, key, name, team) for source, key in ids.items()]
    return pl.DataFrame(rows, orient="row", schema=["source", "person_key", "developer", "team"])


def transform(end: date, days: int) -> pl.DataFrame:
    frames = [clean(_read(source, end, days)).with_columns(source=pl.lit(source))
              for source, clean in CLEANERS.items()]
    return (
        pl.concat(frames)
        .drop_nulls(["event_time"])  # broken times
        # Drop unknown users before duplicates, or an unknown copy could replace a real record.
        .join(people(), on=["source", "person_key"], how="inner")
        .unique("event_id", keep="first", maintain_order=True)
        .with_columns(
            end_time=pl.col("event_time")
            + pl.duration(microseconds=(pl.col("seconds") * 1_000_000).round().cast(pl.Int64)),
            event_date=pl.col("event_time").dt.convert_time_zone(str(config.OFFICE_TZ)).dt.date())
        .with_columns(pl.col("event_time", "end_time").cast(UTC))
        .select(EVENT_COLUMNS)
        .sort("developer", "event_time", "event_id")
    )
