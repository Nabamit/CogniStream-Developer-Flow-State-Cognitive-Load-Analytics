"""Step 1: save what each API returns as raw JSON, one file per source per day."""
import json
from datetime import date, timedelta
from pathlib import Path

from . import config
from .mock_apis import fetch


def date_range(end: date, days: int) -> list[date]:
    return [end - timedelta(days=i) for i in reversed(range(days))]


def raw_path(source: str, day: date) -> Path:
    return config.DATA_DIR / "raw" / source / f"{day}.json"


def extract(source: str, end: date, days: int) -> int:
    count = 0
    for day in date_range(end, days):
        records = fetch(source, day)
        path = raw_path(source, day)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(records), encoding="utf-8")
        count += len(records)
    return count
