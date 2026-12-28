"""Step 4: put the tables into DuckDB."""
import os
import time

import duckdb

from . import config

TABLES = ("events", "focus_blocks", "stretches")


def db_path():
    return config.DATA_DIR / "cognistream.duckdb"


def parquet_path(table: str):
    return config.DATA_DIR / "processed" / f"{table}.parquet"


def save_parquet(table: str, frame) -> None:
    path = parquet_path(table)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.write_parquet(path)


def load_duckdb() -> None:
    """Build a new database file, then swap it in, so the API never sees half a load."""
    new = db_path().with_suffix(".new")
    new.unlink(missing_ok=True)
    with duckdb.connect(str(new), config={"memory_limit": "512MB", "threads": 2}) as db:
        db.execute("SET TimeZone = 'UTC'")
        for table in TABLES:
            db.execute(f"CREATE TABLE {table} AS SELECT * FROM read_parquet(?)", [str(parquet_path(table))])
    for attempt in range(20):
        try:
            os.replace(new, db_path())
            return
        except PermissionError:  # Windows: the API is reading the old file right now
            if attempt == 19:
                raise
            time.sleep(0.25)
