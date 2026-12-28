"""Runs every step in order:  python -m cognistream.pipeline"""
import time

import polars as pl

from . import flow, warehouse
from .kave import extract_kave
from .survey import clean_survey, extract_survey
from .transform import transform


def run_transform() -> int:
    events, quality = transform()
    warehouse.save_parquet("events", events)
    warehouse.save_parquet("quality", quality)
    warehouse.save_parquet("survey", clean_survey())
    return len(events)


def run_flow() -> int:
    events = pl.read_parquet(warehouse.parquet_path("events"))
    blocks = flow.find_real_blocks(events)
    warehouse.save_parquet("focus_blocks", blocks)
    warehouse.save_parquet("stretches", flow.find_stretches(blocks))
    warehouse.save_parquet("switches", flow.find_switches(events))
    warehouse.save_parquet("rules", flow.compare_rules(events))
    return len(blocks)


def main() -> None:
    began = time.perf_counter()
    print("CogniStream pipeline. The first run fetches about 120 MB and takes a few minutes.")
    print(f"  1. Extract    survey from Kaggle  {extract_survey() / 1e6:>9.1f} MB")
    print(f"  1. Extract    KaVE coding logs    {extract_kave():>9,} events")
    print(f"  2. Transform  clean events        {run_transform():>9,} events")
    print(f"  3. Flow       focus blocks        {run_flow():>9,} blocks")
    warehouse.load_duckdb()
    print(f"  4. Load       {warehouse.db_path()}")
    print(f"Finished in {time.perf_counter() - began:.1f} seconds")


if __name__ == "__main__":
    main()
