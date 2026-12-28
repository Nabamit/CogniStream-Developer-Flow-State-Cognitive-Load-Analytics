"""Small cases where the right answer can be worked out by hand."""
from datetime import datetime, timedelta

import polars as pl
import pytest

from cognistream.flow import compare_rules, find_blocks, find_real_blocks, find_stretches, find_switches

DAY = datetime(2026, 12, 1, 10, 0)


def events(coding, messages=(), developer="Riya"):
    """coding = [(start minute, end minute)], messages = [(minute, kind)]"""
    rows = [(DAY + timedelta(minutes=s), DAY + timedelta(minutes=e), developer, "coding")
            for s, e in coding]
    rows += [(DAY + timedelta(minutes=m), DAY + timedelta(minutes=m), developer, kind)
             for m, kind in messages]
    time = pl.Datetime("us")
    return pl.DataFrame(rows, orient="row", schema={
        "event_time": time, "end_time": time, "developer": pl.String, "event_type": pl.String})


def minutes(blocks):
    return blocks["minutes"].to_list()


def test_ninety_minutes_is_flow_but_89_is_not():
    assert find_blocks(events([(0, 90)]))["is_flow"].to_list() == [True]
    assert find_blocks(events([(0, 89)]))["is_flow"].to_list() == [False]


def test_short_pause_joins_and_long_pause_splits():
    assert minutes(find_blocks(events([(0, 50), (55, 100)]))) == [100]
    assert minutes(find_blocks(events([(0, 50), (56, 100)]))) == [50, 44]


def test_message_ends_block_and_recovery_time_is_measured():
    blocks = find_blocks(events([(0, 50.2), (73, 133)], [(50, "ci_alert")]))
    assert minutes(blocks) == [50, 60]
    assert blocks["ended_by"].to_list() == ["ci_alert", "break"]
    assert blocks["lost_minutes"].to_list() == [23, 0]


def test_message_during_a_break_is_not_an_interruption():
    blocks = find_blocks(events([(0, 50), (80, 100)], [(65, "ci_alert")]))
    assert blocks["ended_by"].to_list() == ["break", "break"]


def test_message_before_lunch_is_not_charged_with_lunch():
    blocks = find_blocks(events([(0, 60), (120, 180)], [(59, "ci_alert")]))
    assert blocks["lost_minutes"].sum() == 0


def test_two_messages_close_together_blame_the_first():
    blocks = find_blocks(events([(0, 40.7), (60, 100)], [(40, "ci_alert"), (40.5, "direct_message")]))
    assert blocks["ended_by"].to_list() == ["ci_alert", "break"]


def test_developers_do_not_affect_each_other():
    both = pl.concat([events([(0, 100)]), events([(0, 100)], [(50, "mention")], developer="Arjun")])
    blocks = find_blocks(both)
    assert minutes(blocks.filter(pl.col("developer") == "Riya")) == [100]
    assert minutes(blocks.filter(pl.col("developer") == "Arjun")) == [50, 50]


def test_possible_and_actual_flow():
    # 0-100 coding, alert, 20 lost, 120-160 coding
    stretch = find_stretches(find_blocks(events([(0, 100), (120, 160)], [(100, "ci_alert")]))).row(0, named=True)
    assert stretch["possible_flow"] == pytest.approx(160)
    assert stretch["actual_flow"] == pytest.approx(100)  # only the first block is 90+


# --- Rules for the real data ---

def work(*spans, extra=()):
    """Activity every minute in each (start, end) span, plus extra (minute, type) events."""
    points = [(m, "activity") for start, end in spans for m in range(start, end + 1)] + list(extra)
    return pl.DataFrame([(DAY + timedelta(minutes=m), DAY + timedelta(minutes=m), "Developer 01", kind)
                         for m, kind in points], orient="row", schema={
        "event_time": pl.Datetime("us"), "end_time": pl.Datetime("us"), "developer": pl.String,
        "event_type": pl.String})


@pytest.mark.parametrize("extra, reason", [
    ([], "no_signal"),
    ([(30, "left_editor")], "left_editor"),
    ([(29, "left_editor"), (30, "returned")], "no_signal"),   # came back before the pause
    ([(29, "debugging")], "debugging"),
    ([(29, "build_failed"), (30, "left_editor")], "failure"),  # the failure came first
    ([(10, "build_failed")], "no_signal"),                     # too long ago
])
def test_reason_for_a_pause(extra, reason):
    blocks = find_real_blocks(work((0, 30), (45, 60), extra=extra))
    assert blocks["ended_by"].to_list() == [reason, "break"]
    assert blocks["lost_minutes"].to_list() == [15, 0]


def test_long_pause_is_a_break():
    assert find_real_blocks(work((0, 30), (80, 100)))["ended_by"].to_list() == ["break", "break"]


def test_switches_need_enough_window_data():
    moves = [(m, "left_editor" if m % 2 else "returned") for m in range(1, 13)]
    assert find_switches(work((0, 20), extra=moves))["away_minutes"].to_list() == [1] * 6
    assert find_switches(work((0, 20), extra=moves[:4])).height == 0


def test_compare_rules():
    rules = compare_rules(work((0, 50), (58, 100)))
    assert rules["blocks"].to_list() == [2, 1, 1]    # an 8 minute pause splits only under the 5 minute rule
    assert rules["over_90"].to_list() == [0, 1, 1]
