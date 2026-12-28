"""All settings and rules live here, so they are easy to find and change."""
import os
from datetime import date
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("COGNISTREAM_DATA_DIR", ROOT / "data"))
DASHBOARD_DIR = ROOT / "dashboard" / "dist"

# Everything is stored in UTC. Days and displayed times use the office time zone.
OFFICE_TZ = ZoneInfo("Asia/Kolkata")

# The mock data window. It is fixed so that every demo shows the same numbers.
DEFAULT_END = date(2026, 12, 25)
DEFAULT_DAYS = 30
SEED = 42

# --- Flow-state rules (minutes) ---
FLOW_BLOCK_MIN = 90      # uninterrupted coding needed to count as a flow block
SESSION_GAP_MIN = 5      # shorter pauses still belong to the same coding session
MESSAGE_GRACE_MIN = 2    # a message this soon after coding stops still explains the stop
MIN_BLOCK_MIN = 1        # ignore leftovers, such as the seconds before opening Slack
MAX_RECOVERY_MIN = 45    # a longer pause is a break, not recovery from a message

SOURCES = ("github", "slack", "jira", "activitywatch")

INTERRUPTION_LABELS = {
    "ci_alert": "CI/CD build alert",
    "direct_message": "Direct message",
    "mention": "Channel mention",
    "jira_bot": "Jira notification",
}

# Fictional people. Each tool knows the same person by a different ID,
# so this table is what lets us merge the four sources.
# (name, team, GitHub login, Slack ID, Jira account, laptop name)
PEOPLE = [
    ("Riya", "Team A", "riya-codes", "U001", "jira-101", "LAPTOP-RIYA"),
    ("Arjun", "Team A", "arjun-dev", "U002", "jira-102", "LAPTOP-ARJUN"),
    ("Meera", "Team A", "meera-m", "U003", "jira-103", "LAPTOP-MEERA"),
    ("Kabir", "Team A", "kabir42", "U004", "jira-104", "LAPTOP-KABIR"),
    ("Sana", "Team A", "sana-js", "U005", "jira-105", "LAPTOP-SANA"),
    ("Dev", "Team B", "dev-ops", "U006", "jira-106", "LAPTOP-DEV"),
    ("Isha", "Team B", "isha-i", "U007", "jira-107", "LAPTOP-ISHA"),
    ("Rohan", "Team B", "rohan-r", "U008", "jira-108", "LAPTOP-ROHAN"),
    ("Tara", "Team B", "tara-py", "U009", "jira-109", "LAPTOP-TARA"),
    ("Vikram", "Team B", "vikram-v", "U010", "jira-110", "LAPTOP-VIKRAM"),
]
