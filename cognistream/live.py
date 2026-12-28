"""Live mode: a simulated working day that plays while you watch.

One real second is one simulated minute, so a 90-minute flow block takes 90 seconds.
Nothing is stored: the day lives in memory and stands still when nobody is watching.
The focus rules are not repeated here. They come from flow.py, like in the report.
"""
import random
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timedelta

import polars as pl

from . import config
from .flow import find_blocks, find_stretches

DAY_START, DAY_END = 9 * 60 + 40, 18 * 60  # minutes after midnight
MINUTES_PER_SECOND = 1
MAX_JUMP = 5        # after a pause in watching, continue instead of rushing ahead
FEED_LENGTH = 40
COMMITS_PER_MINUTE = 3 / 420
MIDNIGHT = datetime(2026, 1, 1)  # any date works, only times are shown
TEAMS = ("Team A", "Team B")
PEOPLE = [(name, "Team A") for name in ("Riya", "Arjun", "Meera", "Kabir", "Sana")] \
    + [(name, "Team B") for name in ("Dev", "Isha", "Rohan", "Tara", "Vikram")]

# Average number of messages per person and day. Team A gets more alerts ON PURPOSE.
MESSAGES_PER_DAY = {
    "Team A": {"ci_alert": 5.0, "direct_message": 1.3, "mention": 0.9, "jira_bot": 0.6},
    "Team B": {"ci_alert": 0.6, "direct_message": 1.2, "mention": 0.9, "jira_bot": 0.5},
}
# (minimum, maximum) minutes before the developer is coding again
RECOVERY_MIN = {"ci_alert": (8, 22), "direct_message": (8, 25), "mention": (6, 16), "jira_bot": (6, 14)}
IGNORE_CHANCE = 0.10  # sometimes the developer does not react to a message


@dataclass
class Worker:
    name: str
    team: str
    plan: list[tuple[int, int]]       # planned (start, end) of work
    coding_from: int | None = None    # start of the current coding event
    focus_since: int = 0              # start of the current focus block
    away_until: int = 0
    away_cause: str | None = None


class LiveDay:
    def __init__(self, number: int):
        self.number = number
        self.now = DAY_START
        self.rng = random.Random(f"{config.SEED}-live-{number}")
        self.workers = [Worker(name, team, self._plan()) for name, team in PEOPLE]
        self.coding: list[tuple[str, int, int]] = []    # name, start, end
        self.messages: list[tuple[str, int, str]] = []  # name, time, kind
        self.feed: list[dict] = []
        self.history: list[dict] = []
        self.pending_alerts: set[str] = set()
        self.event_count = 0

    def _plan(self):
        lunch = self.rng.randint(12 * 60 + 10, 13 * 60)
        back = lunch + self.rng.randint(48, 60)  # longer than MAX_RECOVERY_MIN, so it is a break
        return [(DAY_START + self.rng.randint(1, 12), lunch), (back, DAY_END - self.rng.randint(5, 25))]

    def _log(self, worker: Worker, source: str, text: str, broke_focus: bool = False) -> None:
        self.event_count += 1
        self.feed.insert(0, {"id": self.event_count, "minute": self.now, "source": source, "developer": worker.name,
                             "team": worker.team, "text": text, "broke_focus": broke_focus})
        del self.feed[FEED_LENGTH:]

    def _stop_coding(self, w: Worker) -> None:
        self.coding.append((w.name, w.coding_from, self.now))
        w.coding_from = None

    def _deliver(self, w: Worker, kind: str) -> None:
        self.messages.append((w.name, self.now, kind))
        label = config.INTERRUPTION_LABELS[kind]
        if w.coding_from is None:
            self._log(w, "Slack", f"{label} arrived while not coding")
            return
        self._log(w, "Slack", f"{label} ended {self.now - w.focus_since} min of focus", broke_focus=True)
        w.focus_since = self.now
        if self.rng.random() > IGNORE_CHANCE:
            self._stop_coding(w)
            w.away_until = self.now + round(self.rng.uniform(*RECOVERY_MIN[kind]))
            w.away_cause = kind

    def step(self) -> None:
        """Move the day forward by one minute."""
        self.now += 1
        alerts, self.pending_alerts = self.pending_alerts, set()
        for w in self.workers:
            working = any(start <= self.now < end for start, end in w.plan)
            if w.coding_from is not None and not working:
                self._stop_coding(w)
                self._log(w, "VS Code", "Stopped coding for a break")
            elif w.coding_from is None and working and self.now >= w.away_until:
                self._log(w, "VS Code", "Back to coding" if w.away_cause else "Started coding")
                w.coding_from = w.focus_since = self.now
                w.away_cause = None
            if not working:
                w.away_cause = None

            if w.team in alerts:
                self._deliver(w, "ci_alert")
            for kind, per_day in MESSAGES_PER_DAY[w.team].items():
                if self.rng.random() < per_day / 510:
                    self._deliver(w, kind)
            if w.coding_from is not None and self.rng.random() < COMMITS_PER_MINUTE:
                self._log(w, "GitHub", "Pushed a commit")
        if self.now % 2 == 0:
            self.history.append({"minute": self.now, **{
                t: sum(w.coding_from is not None for w in self.workers if w.team == t) for t in TEAMS}})

    def events(self) -> pl.DataFrame:
        """The day so far, in the same shape as the events table."""
        def at(minute):
            return MIDNIGHT + timedelta(minutes=minute)

        still_open = [(w.name, w.coding_from, self.now) for w in self.workers if w.coding_from is not None]
        rows = [(at(s), at(e), name, "coding") for name, s, e in self.coding + still_open]
        rows += [(at(t), at(t), name, kind) for name, t, kind in self.messages]
        time = pl.Datetime("us")
        return pl.DataFrame(rows, orient="row", schema={
            "event_time": time, "end_time": time, "developer": pl.String, "event_type": pl.String})

    def _status(self, w: Worker) -> dict:
        if w.coding_from is not None:
            return {"state": "coding", "detail": f"Focused for {self.now - w.focus_since} min"}
        if w.away_cause:
            return {"state": "interrupted", "detail": config.INTERRUPTION_LABELS[w.away_cause]}
        return {"state": "break", "detail": "On a break"}

    def snapshot(self) -> dict:
        """Everything the Live tab shows, as plain data."""
        blocks = find_blocks(self.events())
        stretches = find_stretches(blocks)

        def minute(t):
            return round((t - MIDNIGHT).total_seconds() / 60, 1)

        def lane(name):
            return [{
                "start_minute": minute(b["start_time"]), "end_minute": minute(b["end_time"]),
                "minutes": round(b["minutes"], 1), "is_flow": b["is_flow"], "ended_by": b["ended_by"],
                "label": config.INTERRUPTION_LABELS.get(b["ended_by"]), "lost_minutes": round(b["lost_minutes"], 1),
            } for b in blocks.filter(pl.col("developer") == name).to_dicts()]

        def team(name):
            workers = [w for w in self.workers if w.team == name]
            in_team = pl.col("developer").is_in([w.name for w in workers])
            own, flow = blocks.filter(in_team), stretches.filter(in_team)
            possible, actual = flow["possible_flow"].sum(), flow["actual_flow"].sum()
            # flow.py counts an interruption when the developer is back. Count open ones too,
            # so the number reacts immediately.
            still_away = sum(w.away_cause is not None for w in workers)
            return {"team": name, "coding_now": sum(w.coding_from is not None for w in workers),
                    "developers": len(workers), "flow_blocks": int(own["is_flow"].sum()),
                    "interruptions": own.filter(pl.col("ended_by") != "break").height + still_away,
                    # Unknown until somebody has worked long enough for a flow block
                    "tax_percent": round(100 * (possible - actual) / possible, 1) if possible else None}

        return {"day": self.number, "minute": self.now, "event_count": self.event_count,
                "teams": [team(t) for t in TEAMS], "feed": self.feed[:], "history": self.history[:],
                "developers": [{"name": w.name, "team": w.team, **self._status(w), "blocks": lane(w.name)}
                               for w in self.workers]}


class LiveSession:
    """Connects the simulated day to the real clock. Everybody watching sees the same day."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._paused = False
        self._start(1)

    def _start(self, number: int) -> None:
        self._day = LiveDay(number)
        self._last = self._clock()
        self._cache = None

    def snapshot(self) -> dict:
        with self._lock:
            now = self._clock()
            minutes = int((now - self._last) * MINUTES_PER_SECOND)
            if self._paused:
                self._last = now
            elif minutes:
                # Keep the unused part of a second, so the simulated clock does not drift
                self._last = now if minutes > MAX_JUMP else self._last + minutes / MINUTES_PER_SECOND
                for _ in range(min(minutes, MAX_JUMP)):
                    if self._day.now >= DAY_END:
                        self._day = LiveDay(self._day.number + 1)
                    self._day.step()
                self._cache = None
            if self._cache is None:
                self._cache = self._day.snapshot()
            return {**self._cache, "paused": self._paused}

    def send_alert(self, team: str) -> None:
        with self._lock:
            self._day.pending_alerts.add(team)

    def set_paused(self, paused: bool) -> None:
        with self._lock:
            self._paused = paused
            self._last = self._clock()

    def restart(self) -> None:
        with self._lock:
            self._paused = False
            self._start(1)
