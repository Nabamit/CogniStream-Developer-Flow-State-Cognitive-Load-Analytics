"""Step 2: clean the raw KaVE logs into one events table.

The most important rule: COMMAND EVENTS ARE DROPPED. Visual Studio also fires commands by
itself, in one case 22,000 in a single minute. Counting them as work would invent focus
time that never happened. We use only events that need a person.
"""
import polars as pl

from . import config
from .kave import folder

HUMAN_EVENTS = ["ActivityEvent", "EditEvent", "CompletionEvent", "NavigationEvent", "WindowEvent",
                "DocumentEvent", "FindEvent", "BuildEvent", "TestRunEvent", "DebuggerEvent"]
MAIN_WINDOW = {"main:4": "left_editor", "main:1": "returned"}  # KaVE: 1 = activated, 4 = deactivated


def event_type() -> pl.Expr:
    detail, kind = pl.col("detail"), pl.col("event_type")
    return (
        pl.when(detail.is_in(list(MAIN_WINDOW))).then(detail.replace(MAIN_WINDOW))
        .when((kind == "BuildEvent") & (detail == "failed")).then(pl.lit("build_failed"))
        .when(kind == "BuildEvent").then(pl.lit("build_ok"))
        .when((kind == "TestRunEvent") & detail.str.contains("[23]")).then(pl.lit("test_failed"))  # failed, error
        .when(kind == "TestRunEvent").then(pl.lit("test_ok"))
        .when((kind == "DebuggerEvent") & (detail != "0")).then(pl.lit("debugging"))  # 0 = back to editing
        .otherwise(pl.lit("activity"))
    )


def seconds(column: str) -> pl.Expr:
    """'00:01:30.5' -> 90.5"""
    part = pl.col(column).str.split(":")
    return (part.list.get(0, null_on_oob=True).cast(pl.Float64, strict=False) * 3600
            + part.list.get(1, null_on_oob=True).cast(pl.Float64, strict=False) * 60
            + part.list.get(2, null_on_oob=True).cast(pl.Float64, strict=False)).fill_null(0)


def clean_events(raw: pl.DataFrame) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Returns the events and a small table that says how many rows each rule removed."""
    unique = raw.unique()
    human = unique.filter(pl.col("event_type").is_in(HUMAN_EVENTS))
    lasts = pl.col("event_type").is_in(["ActivityEvent", "EditEvent"])
    events = (
        human
        # Developers live in many time zones. Their local clock time is what matters here.
        .with_columns(event_time=pl.col("time_text").str.slice(0, 23)
                      .str.to_datetime("%Y-%m-%dT%H:%M:%S%.f", time_unit="us", strict=False))
        .drop_nulls("event_time")
        .with_columns(length=pl.when(lasts).then(seconds("duration_text")).otherwise(0.0)
                      .clip(0, config.SESSION_GAP_MIN * 60))
        .with_columns(end_time=pl.col("event_time") + pl.duration(milliseconds=(pl.col("length") * 1000).cast(pl.Int64)),
                      event_date=pl.col("event_time").dt.date(), event_type=event_type())
        .select("developer", "event_time", "end_time", "event_date", "event_type")
        .sort("developer", "event_time", "end_time", "event_type")
    )
    quality = pl.DataFrame({
        "step": ["Raw events", "Duplicates removed", "Machine events removed", "Broken times removed", "Events used"],
        "events": [len(raw), len(raw) - len(unique), len(unique) - len(human), len(human) - len(events), len(events)]})
    return events, quality


def transform() -> tuple[pl.DataFrame, pl.DataFrame]:
    return clean_events(pl.concat([pl.read_parquet(p) for p in sorted(folder().glob("*.parquet"))]))
