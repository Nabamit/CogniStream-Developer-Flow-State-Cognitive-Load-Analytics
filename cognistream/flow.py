"""Step 3: find focus blocks and what stopped them. The heart of the project.

  events   -> sessions   join activity with pauses of 5 minutes or less
  sessions -> blocks     add the reason why each one ended
  blocks   -> stretches  link blocks with pauses of 45 minutes or less between them

A block of 90+ minutes is a FLOW BLOCK. A stretch of 90+ minutes shows that there was
enough time for one, so comparing the two shows how much focus was lost to pauses.

The real data and the live simulation differ only in how a block ends:
  real data        a pause, explained by what happened just before it  (find_real_blocks)
  live simulation  a Slack message                                     (find_blocks)
"""
import polars as pl

from . import config

HAS_WINDOW_DATA = 10  # some old recorder versions did not log switching to other apps


def _minutes(end: str, start: str) -> pl.Expr:
    return (pl.col(end) - pl.col(start)).dt.total_seconds(fractional=True) / 60


def find_sessions(activity: pl.DataFrame, gap_minutes: float = config.SESSION_GAP_MIN) -> pl.DataFrame:
    return (
        activity.sort("developer", "event_time")
        .with_columns(prev_end=pl.col("end_time").cum_max().shift(1).over("developer"))
        .with_columns(is_new=(_minutes("event_time", "prev_end") > gap_minutes).fill_null(True))
        .with_columns(session_id=pl.col("is_new").cum_sum())
        .group_by("session_id", "developer")
        .agg(start_time=pl.col("event_time").min(), end_time=pl.col("end_time").max())
        .sort("developer", "start_time")
        .with_columns(minutes=_minutes("end_time", "start_time"))
    )


def _link(pieces: pl.DataFrame) -> pl.DataFrame:
    """Turn pieces with a possible reason (ended_by) into blocks that belong to stretches."""
    # It is an interruption only if the developer came back soon.
    returned = pl.col("ended_by").is_not_null() & (pl.col("gap") <= config.MAX_RECOVERY_MIN)
    return (
        pieces.filter(pl.col("minutes") >= config.MIN_BLOCK_MIN)
        .sort("developer", "start_time")
        .with_columns(next_start=pl.col("start_time").shift(-1).over("developer"))
        .with_columns(gap=_minutes("next_start", "end_time"))
        .with_columns(interrupted=returned.fill_null(False))
        .with_columns(
            ended_by=pl.when("interrupted").then("ended_by").otherwise(pl.lit("break")),
            lost_minutes=pl.when("interrupted").then("gap").otherwise(0.0),
            is_flow=pl.col("minutes") >= config.FLOW_BLOCK_MIN,
            new_stretch=(~pl.col("interrupted")).shift(1).over("developer").fill_null(True))
        .with_columns(stretch_id=pl.col("new_stretch").cum_sum(), block_date=pl.col("start_time").dt.date())
        .select("stretch_id", "block_date", "developer", "start_time", "end_time",
                "minutes", "is_flow", "ended_by", "lost_minutes")
    )


def find_real_blocks(events: pl.DataFrame) -> pl.DataFrame:
    """Real data. The reason is what happened in the last 2 minutes before the pause.

    This shows what came BEFORE a pause. It does not prove that it CAUSED the pause.
    """
    sessions = find_sessions(events)
    last = (
        sessions.join(events.select("developer", "event_time", "event_type"), on="developer")
        .filter(pl.col("event_time") <= pl.col("end_time"),
                pl.col("event_time") >= pl.col("end_time") - pl.duration(minutes=config.MESSAGE_GRACE_MIN),
                pl.col("event_time") >= pl.col("start_time"))
        .sort("event_time")
        .group_by("session_id")
        .agg(failure=pl.col("event_type").is_in(["build_failed", "test_failed"]).any(),
             debugging=(pl.col("event_type") == "debugging").any(),
             # Left the editor, and did not come back before the pause
             left=pl.col("event_type").filter(pl.col("event_type").is_in(["left_editor", "returned"])).last()
             == "left_editor")
    )
    return _link(
        sessions.join(last, on="session_id", how="left")
        .with_columns(ended_by=pl.when("failure").then(pl.lit("failure"))
                      .when("debugging").then(pl.lit("debugging"))
                      .when("left").then(pl.lit("left_editor"))
                      .otherwise(pl.lit("no_signal"))))


def find_blocks(events: pl.DataFrame) -> pl.DataFrame:
    """Live simulation. A session is cut wherever a Slack message arrived."""
    sessions = find_sessions(events.filter(pl.col("event_type") == "coding"))
    messages = events.filter(pl.col("event_type").is_in(list(config.INTERRUPTION_LABELS))).select(
        "developer", cut_time="event_time", cause="event_type")

    # Messages that arrived during a session, or just after it stopped
    cuts = (
        sessions.join(messages, on="developer")
        .filter(pl.col("cut_time") > pl.col("start_time"),
                pl.col("cut_time") <= pl.col("end_time") + pl.duration(minutes=config.MESSAGE_GRACE_MIN))
        .select("session_id", "cut_time", "cause")
    )
    # Every session start and every cut begins a piece; the next one ends it
    starts = sessions.select("session_id", cut_time="start_time", cause=pl.lit(None, pl.String))
    return _link(
        pl.concat([starts, cuts]).sort("session_id", "cut_time")
        .with_columns(piece_end=pl.col("cut_time").shift(-1).over("session_id"),
                      ended_by=pl.col("cause").shift(-1).over("session_id"))
        .join(sessions, on="session_id")
        .with_columns(start_time=pl.col("cut_time"),
                      end_time=pl.min_horizontal(pl.col("piece_end").fill_null(pl.col("end_time")), "end_time"))
        .with_columns(minutes=_minutes("end_time", "start_time")))


def find_stretches(blocks: pl.DataFrame) -> pl.DataFrame:
    """One row per work period: how long it was, and how much of it was flow."""
    span = pl.col("focus_minutes") + pl.col("lost_minutes")
    return (
        blocks.group_by("stretch_id", "developer")
        .agg(stretch_date=pl.col("block_date").min(), focus_minutes=pl.col("minutes").sum(),
             lost_minutes=pl.col("lost_minutes").sum(),
             actual_flow=pl.col("minutes").filter("is_flow").sum())
        .with_columns(possible_flow=pl.when(span >= config.FLOW_BLOCK_MIN).then(span).otherwise(0.0))
        .sort("stretch_id")
    )


def find_switches(events: pl.DataFrame) -> pl.DataFrame:
    """Every time a developer left the editor for another app and came back."""
    moves = events.filter(pl.col("event_type").is_in(["left_editor", "returned"]))
    return (
        moves.filter(pl.len().over("developer") >= HAS_WINDOW_DATA)
        .sort("developer", "event_time")
        .with_columns(next_type=pl.col("event_type").shift(-1).over("developer"),
                      back=pl.col("event_time").shift(-1).over("developer"))
        .filter(pl.col("event_type") == "left_editor", pl.col("next_type") == "returned")
        .select("developer", left_time="event_time", away_minutes=_minutes("back", "event_time"))
        .filter(pl.col("away_minutes") <= config.MAX_RECOVERY_MIN)
    )


def compare_rules(events: pl.DataFrame) -> pl.DataFrame:
    """Would another pause rule change the answer? Count focus blocks for several rules."""
    rows = []
    for gap in (5, 10, 15):
        length = find_sessions(events, gap)["minutes"]
        length = length.filter(length >= config.MIN_BLOCK_MIN)
        rows.append((gap, len(length), length.median(), *(int((length >= m).sum()) for m in (25, 60, 90))))
    return pl.DataFrame(rows, orient="row", schema={
        "pause_minutes": pl.Int64, "blocks": pl.Int64, "median_minutes": pl.Float64,
        "over_25": pl.Int64, "over_60": pl.Int64, "over_90": pl.Int64})
