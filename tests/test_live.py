"""The live simulation, tested with a hand-moved clock instead of waiting."""
import pytest
from fastapi.testclient import TestClient

from cognistream import live
from cognistream.api import app
from cognistream.live import DAY_END, DAY_START, LiveDay, LiveSession


class Clock:
    now = 100.0

    def __call__(self):
        return self.now


@pytest.fixture
def session():
    clock = Clock()
    s = LiveSession(clock)
    s.clock = clock
    return s


def play(day, minutes):
    for _ in range(minutes):
        day.step()
    return day.snapshot()


def test_empty_day_does_not_crash():
    first = LiveDay(1).snapshot()
    assert first["teams"][0]["tax_percent"] is None and first["feed"] == []


def test_same_day_number_plays_the_same_day():
    assert play(LiveDay(1), 200) == play(LiveDay(1), 200)


def test_alert_breaks_the_focus_of_that_team_only(monkeypatch):
    monkeypatch.setattr(live, "IGNORE_CHANCE", 0)
    quiet = {team: dict.fromkeys(kinds, 0) for team, kinds in live.MESSAGES_PER_DAY.items()}
    monkeypatch.setattr(live, "MESSAGES_PER_DAY", quiet)
    day = LiveDay(1)
    before = play(day, 60)
    assert [t["coding_now"] for t in before["teams"]] == [5, 5]

    day.pending_alerts.add("Team A")
    after = play(day, 1)
    assert [t["coding_now"] for t in after["teams"]] == [0, 5]
    assert {d["detail"] for d in after["developers"] if d["team"] == "Team A"} == {"CI/CD build alert"}
    assert [t["interruptions"] for t in after["teams"]] == [5, 0]  # counted immediately

    later = play(day, 30)  # everybody is back, so the interruptions are now measured
    assert [t["coding_now"] for t in later["teams"]] == [5, 5]
    assert [t["interruptions"] for t in later["teams"]] == [5, 0]
    assert later["teams"][1]["tax_percent"] == 0


def test_whole_day_has_valid_blocks():
    end = play(LiveDay(3), DAY_END - DAY_START)
    for developer in end["developers"]:
        blocks = developer["blocks"]
        assert all(DAY_START <= b["start_minute"] < b["end_minute"] <= DAY_END for b in blocks)
        assert all(a["end_minute"] <= b["start_minute"] for a, b in zip(blocks, blocks[1:]))


def test_clock_pause_and_absence(session):
    session.clock.now += 3
    assert session.snapshot()["minute"] == DAY_START + 3
    session.set_paused(True)
    session.clock.now += 50
    assert session.snapshot()["minute"] == DAY_START + 3
    session.set_paused(False)
    session.clock.now += 1000  # nobody was watching
    assert session.snapshot()["minute"] == DAY_START + 3 + live.MAX_JUMP


def test_next_day_starts_by_itself(session):
    for _ in range((DAY_END - DAY_START) // live.MAX_JUMP + 1):
        session.clock.now += live.MAX_JUMP
        session.snapshot()
    assert session.snapshot()["day"] == 2


def test_live_api():
    client = TestClient(app)
    assert client.post("/api/live/alert", params={"team": "Team A"}).status_code == 204
    assert client.post("/api/live/alert", params={"team": "all"}).status_code == 422
    assert client.post("/api/live/restart").status_code == 204
    assert client.get("/api/live").json()["day"] == 1
