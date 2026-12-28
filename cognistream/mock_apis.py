"""Pretends to be the GitHub, Slack, Jira and ActivityWatch APIs.

Each source answers in its own format, with its own user IDs and time format,
and some records are duplicated or broken, just like real exports. The same
date always gives the same data.

THE PATTERN IS PLANTED ON PURPOSE: Team A gets many more CI/CD alerts than
Team B. We know the right answer, so we can check that the system finds it.
"""
import random
from datetime import date, datetime, time, timedelta, timezone

from .config import OFFICE_TZ, PEOPLE, SEED

# Average number of messages each developer receives in a working day.
MESSAGES_PER_DAY = {
    "Team A": {"ci_alert": 5.0, "direct_message": 1.3, "mention": 0.9, "jira_bot": 0.6},
    "Team B": {"ci_alert": 0.6, "direct_message": 1.2, "mention": 0.9, "jira_bot": 0.5},
}
# (minimum, maximum) minutes before the developer is coding again.
RECOVERY_MIN = {
    "ci_alert": (8, 22), "direct_message": (8, 25), "mention": (6, 16), "jira_bot": (6, 14),
}
IGNORE_CHANCE = 0.10  # sometimes the developer does not react to a message

MESSAGE_TEXT = {
    "ci_alert": ["Build failed on main", "Pipeline #{n} failed: unit tests", "Deploy to staging finished"],
    "direct_message": ["Hey, got a minute?", "Can you check something for me?", "Quick question about the API"],
    "mention": ["please review this approach", "any update on this?", "can you join the discussion?"],
    "jira_bot": ["PAY-{n} was assigned to you", "PAY-{n} changed priority to High"],
}


def _utc_z(t: datetime) -> str:
    return t.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _simulate_messages(rng: random.Random, day: date, team: str) -> list[tuple[datetime, str]]:
    start = datetime.combine(day, time(9, 30), OFFICE_TZ)
    messages = []
    for kind, per_day in MESSAGES_PER_DAY[team].items():
        # Random waiting times give a natural, uneven spread over 8.5 hours.
        t = rng.expovariate(per_day / 510)
        while t < 510:
            messages.append((start + timedelta(minutes=t), kind))
            t += rng.expovariate(per_day / 510)
    return sorted(messages)


def _simulate_screen(rng, day, messages):
    """Return (start, end, app) screen events for one developer's day."""
    def at(hour, minute, jitter):
        base = datetime.combine(day, time(hour, minute), OFFICE_TZ)
        return base + timedelta(minutes=rng.uniform(-jitter, jitter))

    # Two long stretches of planned work and usually a short one at the end.
    plan = [(at(10, 0, 15), rng.uniform(125, 175)), (at(14, 0, 15), rng.uniform(110, 165))]
    if rng.random() < 0.7:
        plan.append((at(17, 5, 5), rng.uniform(30, 55)))

    screen = []
    for now, length in plan:
        stop = now + timedelta(minutes=length)
        while now < stop:
            end = min(now + timedelta(minutes=rng.uniform(3, 12)), stop)
            hit = next(((t, k) for t, k in messages if now < t <= end), None)
            if hit and rng.random() > IGNORE_CHANCE:
                message_time, kind = hit
                left_editor = message_time + timedelta(seconds=rng.uniform(3, 20))
                screen.append((now, left_editor, "Code.exe"))
                back = left_editor + timedelta(minutes=rng.uniform(*RECOVERY_MIN[kind]))
                in_slack = left_editor + (back - left_editor) * rng.uniform(0.2, 0.5)
                screen.append((left_editor, in_slack, "slack.exe"))
                screen.append((in_slack, back, "chrome.exe"))
                now = back
            else:
                screen.append((now, end, "Code.exe"))
                now = end + timedelta(seconds=rng.uniform(0, 60))
    return screen


def _simulate_developer(day: date, person: tuple) -> dict[str, list[dict]]:
    name, team, github, slack, jira, host = person
    rng = random.Random(f"{SEED}-{day}-{name}")
    messages = _simulate_messages(rng, day, team)
    screen = _simulate_screen(rng, day, messages)
    coding = [(s, e) for s, e, app in screen if app == "Code.exe"]

    out = {"activitywatch": [], "slack": [], "github": [], "jira": []}
    for start, end, app in screen:
        out["activitywatch"].append({
            "bucket": f"aw-watcher-window_{host}",
            "timestamp": start.astimezone(timezone.utc).isoformat(),
            "duration": round((end - start).total_seconds(), 3),
            "data": {"app": app},
        })
    for sent, kind in messages:
        text = rng.choice(MESSAGE_TEXT[kind]).format(n=rng.randint(100, 999))
        out["slack"].append({
            "type": "message",
            "ts": f"{sent.timestamp():.6f}",
            "channel_type": "im" if kind == "direct_message" else "channel",
            "username": {"ci_alert": "CI Bot", "jira_bot": "Jira Bot"}.get(kind),
            "text": f"<@{slack}> {text}",
            "delivered_to": slack,
        })
    for _ in range(rng.randint(1, 4)):
        _, end = rng.choice(coding)
        out["github"].append({
            "id": f"gh-{rng.getrandbits(48)}", "type": "PushEvent",
            "actor": {"login": github}, "created_at": _utc_z(end),
            "payload": {"size": rng.randint(1, 3)},
        })
    if rng.random() < 0.4:
        _, end = rng.choice(coding)
        out["github"].append({
            "id": f"gh-{rng.getrandbits(48)}", "type": "PullRequestEvent",
            "actor": {"login": github}, "created_at": _utc_z(end), "payload": {"size": None},
        })
    if rng.random() < 0.6:
        _, end = rng.choice(coding)
        out["jira"].append({
            "id": str(rng.getrandbits(40)), "key": f"PAY-{rng.randint(100, 999)}",
            "author": {"accountId": jira},
            "created": end.strftime("%Y-%m-%dT%H:%M:%S.000%z"),
            "toStatus": rng.choice(["In Progress", "In Review", "Done"]),
        })
    return out


def fetch(source: str, day: date) -> list[dict]:
    """Call one mock API for one day. Weekends are empty."""
    if day.weekday() >= 5:
        return []
    records = [r for person in PEOPLE for r in _simulate_developer(day, person)[source]]
    # Make it messy: repeat about 2% of records and add one from an unknown user.
    rng = random.Random(f"{SEED}-{day}-{source}-mess")
    records += [r for r in records if rng.random() < 0.02]
    unknown = {
        "github": {"actor": {"login": "unknown-bot"}}, "slack": {"delivered_to": "U999"},
        "jira": {"author": {"accountId": "deleted-user"}},
        "activitywatch": {"bucket": "aw-watcher-window_OLD-PC"},
    }[source]
    if records:
        records.append({**records[0], **unknown})
    rng.shuffle(records)
    return records
