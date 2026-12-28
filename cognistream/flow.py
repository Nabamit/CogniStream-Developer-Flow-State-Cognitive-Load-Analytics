"""Step 3: find focus blocks and what interrupted them. The heart of the project.

  coding events -> sessions   join coding with pauses of 5 minutes or less
  sessions      -> blocks     cut a session wherever a Slack message arrived
  blocks        -> stretches  link blocks that would have been one without messages

A block of 90+ minutes is a FLOW BLOCK. A stretch shows what was possible:

  possible flow = length of every stretch of 90+ minutes, including lost time
  actual flow   = minutes inside flow blocks
  tax           = (possible - actual) / possible
"""
import polars as pl

from . import config


def _minutes(end: str, start: str) -> pl.Expr:
    return (pl.col(end) - pl.col(start)).dt.total_seconds(fractional=True) / 60


def find_sessions(events: pl.DataFrame) -> pl.DataFrame:
    return (
        events.filter(pl.col("event_type") == "coding")
        .sort("developer", "event_time")
        .with_columns(prev_end=pl.col("end_time").cum_max().shift(1).over("developer"))
        .with_columns(is_new=(_minutes("event_time", "prev_end") > config.SESSION_GAP_MIN).fill_null(True))
        .with_columns(session_id=pl.col("is_new").cum_sum())
        .group_by("session_id", "developer", "team")
        .agg(start_time=pl.col("event_time").min(), end_time=pl.col("end_time").max())
        .sort("developer", "start_time")
    )


def find_blocks(events: pl.DataFrame) -> pl.DataFrame:
    sessions = find_sessions(events)
    messages = events.filter(pl.col("event_type").is_in(list(config.INTERRUPTION_LABELS))).select(
        "developer", cut_time="event_time", cause="event_type")

    # Messages that arrived during a session, or just after it stopped.
    cuts = (
        sessions.join(messages, on="developer")
        .filter(pl.col("cut_time") > pl.col("start_time"),
                pl.col("cut_time") <= pl.col("end_time") + pl.duration(minutes=config.MESSAGE_GRACE_MIN))
        .select("session_id", "cut_time", "cause")
    )
    # Every session start and every cut begins a piece; the next one ends it.
    starts = sessions.select("session_id", cut_time="start_time", cause=pl.lit(None, pl.String))
    pieces = (
        pl.concat([starts, cuts]).sort("session_id", "cut_time")
        .with_columns(piece_end=pl.col("cut_time").shift(-1).over("session_id"),
                      ended_by=pl.col("cause").shift(-1).over("session_id"))
        .join(sessions, on="session_id")
        .with_columns(start_time=pl.col("cut_time"),
                      end_time=pl.min_horizontal(pl.col("piece_end").fill_null(pl.col("end_time")), "end_time"))
        .with_columns(minutes=_minutes("end_time", "start_time"))
        .filter(pl.col("minutes") >= config.MIN_BLOCK_MIN)
        .sort("developer", "start_time")
    )
    # A message is an interruption only if the developer came back to coding soon.
    returned = pl.col("ended_by").is_not_null() & (pl.col("gap") <= config.MAX_RECOVERY_MIN)
    return (
        pieces
        .with_columns(next_start=pl.col("start_time").shift(-1).over("developer"))
        .with_columns(gap=_minutes("next_start", "end_time"))
        .with_columns(interrupted=returned.fill_null(False))
        .with_columns(
            ended_by=pl.when("interrupted").then("ended_by").otherwise(pl.lit("break")),
            lost_minutes=pl.when("interrupted").then("gap").otherwise(0.0),
            is_flow=pl.col("minutes") >= config.FLOW_BLOCK_MIN,
            new_stretch=(~pl.col("interrupted")).shift(1).over("developer").fill_null(True))
        .with_columns(
            stretch_id=pl.col("new_stretch").cum_sum(),
            block_date=pl.col("start_time").dt.convert_time_zone(str(config.OFFICE_TZ)).dt.date())
        .select("stretch_id", "block_date", "developer", "team", "start_time", "end_time",
                "minutes", "is_flow", "ended_by", "lost_minutes")
    )


def flow_minutes_without(blocks: pl.DataFrame, cause: str | None) -> pl.DataFrame:
    """Actual flow per stretch if messages of one kind had not interrupted anyone.

    Blocks separated only by that kind of message are joined back together,
    including the time lost between them. With cause=None nothing is joined.
    """
    joins_next = pl.col("ended_by") == (cause or "")
    return (
        blocks.sort("developer", "start_time")
        .with_columns(part=(~joins_next).shift(1).over("stretch_id").fill_null(True).cum_sum())
        .group_by("stretch_id", "part")
        .agg(minutes=_minutes("end_time", "start_time").sum()
             + pl.col("lost_minutes").filter(joins_next).sum())
        .group_by("stretch_id")
        .agg(flow=pl.col("minutes").filter(pl.col("minutes") >= config.FLOW_BLOCK_MIN).sum())
    )


def find_stretches(blocks: pl.DataFrame) -> pl.DataFrame:
    """One row per stretch: possible flow, actual flow and one 'what if' per cause."""
    span = pl.col("coding_minutes") + pl.col("lost_minutes")
    result = (
        blocks.group_by("stretch_id", "developer", "team")
        .agg(stretch_date=pl.col("block_date").min(), coding_minutes=pl.col("minutes").sum(),
             lost_minutes=pl.col("lost_minutes").sum())
        .with_columns(possible_flow=pl.when(span >= config.FLOW_BLOCK_MIN).then(span).otherwise(0.0))
        .join(flow_minutes_without(blocks, None).rename({"flow": "actual_flow"}), on="stretch_id")
    )
    for cause in config.INTERRUPTION_LABELS:
        result = result.join(
            flow_minutes_without(blocks, cause).rename({"flow": f"flow_without_{cause}"}), on="stretch_id")
    return result.sort("stretch_id")
