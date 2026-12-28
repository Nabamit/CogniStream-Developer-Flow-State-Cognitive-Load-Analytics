"""Small cases where the right answer can be worked out by hand."""
from datetime import datetime, timedelta, timezone

import polars as pl
import pytest

from cognistream.flow import find_blocks, find_stretches

DAY = datetime(2026, 12, 1, 4, 30, tzinfo=timezone.utc)  # 10:00 in India


def events(coding, messages=(), developer="Riya"):
    """coding = [(start minute, end minute)], messages = [(minute, kind)]"""
    rows = [(DAY + timedelta(minutes=s), DAY + timedelta(minutes=e), developer, "Team A", "coding")
            for s, e in coding]
    rows += [(DAY + timedelta(minutes=m), DAY + timedelta(minutes=m), developer, "Team A", kind)
             for m, kind in messages]
    utc = pl.Datetime("us", "UTC")
    return pl.DataFrame(rows, orient="row", schema={
        "event_time": utc, "end_time": utc, "developer": pl.String, "team": pl.String, "event_type": pl.String})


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


def test_tax_and_what_if():
    # 0-100 coding, alert, 20 lost, 120-160 coding, direct message, 10 lost, 170-200 coding
    stretch = find_stretches(find_blocks(events(
        [(0, 100), (120, 160), (170, 200)], [(100, "ci_alert"), (160, "direct_message")]))).row(0, named=True)
    assert stretch["possible_flow"] == pytest.approx(200)
    assert stretch["actual_flow"] == pytest.approx(100)           # only the first block is 90+
    assert stretch["flow_without_ci_alert"] == pytest.approx(160)  # 100 + 20 + 40
    assert stretch["flow_without_direct_message"] == pytest.approx(100)  # 40+10+30 = 80, still too short
