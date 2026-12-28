"""All settings and rules live here, so they are easy to find and change."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("COGNISTREAM_DATA_DIR", ROOT / "data"))
DASHBOARD_DIR = ROOT / "dashboard" / "dist"
SEED = 42

# --- Flow-state rules (minutes) ---
FLOW_BLOCK_MIN = 90      # focus needed to count as a flow block
SESSION_GAP_MIN = 5      # shorter pauses still belong to the same focus block
MESSAGE_GRACE_MIN = 2    # what happened this shortly before a pause is linked to it
MIN_BLOCK_MIN = 1        # ignore shorter pieces
MAX_RECOVERY_MIN = 45    # a longer pause is a break, not an interruption

# --- Real data: how much of KaVE to fetch ---
KAVE_BUDGET_MB = 100     # never fetch more than this
KAVE_FILE_MB = (2, 20)   # skip nearly empty logs and very large ones

# What happened just before focus stopped (real data)
PAUSE_LABELS = {
    "left_editor": "Switched to another app",
    "debugging": "Running or debugging the program",
    "failure": "Failed build or test",
    "no_signal": "No clear trigger",
}
# What interrupted a developer (live simulation)
INTERRUPTION_LABELS = {
    "ci_alert": "CI/CD build alert",
    "direct_message": "Direct message",
    "mention": "Channel mention",
    "jira_bot": "Jira notification",
}
