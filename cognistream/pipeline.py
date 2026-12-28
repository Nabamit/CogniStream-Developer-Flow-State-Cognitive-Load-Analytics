"""Runs every step in order:  python -m cognistream.pipeline"""
import argparse
import time
from datetime import date

import polars as pl

from . import config, warehouse
from .extract import extract
from .flow import find_blocks, find_stretches
from .transform import transform


def run_transform(end: date, days: int) -> int:
    events = transform(end, days)
    warehouse.save_parquet("events", events)
    return len(events)


def run_flow() -> int:
    blocks = find_blocks(pl.read_parquet(warehouse.parquet_path("events")))
    warehouse.save_parquet("focus_blocks", blocks)
    warehouse.save_parquet("stretches", find_stretches(blocks))
    return len(blocks)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the CogniStream database from mock data.")
    parser.add_argument("--end", type=date.fromisoformat, default=config.DEFAULT_END, help="last day, YYYY-MM-DD")
    parser.add_argument("--days", type=int, default=config.DEFAULT_DAYS, help="number of days")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be at least 1")

    began = time.perf_counter()
    print(f"CogniStream pipeline: {args.days} days ending {args.end}")
    for source in config.SOURCES:
        print(f"  1. Extract    {source:<14}{extract(source, args.end, args.days):>7,} records")
    print(f"  2. Transform  {'clean events':<14}{run_transform(args.end, args.days):>7,} rows")
    print(f"  3. Flow       {'focus blocks':<14}{run_flow():>7,} rows")
    warehouse.load_duckdb()
    print(f"  4. Load       {warehouse.db_path()}")
    print(f"Finished in {time.perf_counter() - began:.1f} seconds")


if __name__ == "__main__":
    main()
