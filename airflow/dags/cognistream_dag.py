"""Runs the CogniStream pipeline once a day in Airflow 3.

    extract github ----+
    extract slack -----+--> transform --> find flow blocks --> load ClickHouse
    extract jira ------+
    extract activity --+
"""
from datetime import timedelta

import pendulum
from airflow.sdk import dag, get_current_context, task

from cognistream import config


def last_day():
    """The data ends the day before this run, because that day is complete."""
    return (get_current_context()["dag_run"].run_after - timedelta(days=1)).date()


@dag(
    dag_id="cognistream_daily",
    schedule="@daily",
    start_date=pendulum.datetime(2026, 11, 1, tz="Asia/Kolkata"),
    catchup=False,
    max_active_runs=1,  # the runs share files, so never run two together
    default_args={"retries": 2, "retry_delay": timedelta(seconds=30)},
    tags=["cognistream"],
)
def cognistream_daily():
    @task
    def extract_source(source: str) -> int:
        from cognistream.extract import extract
        return extract(source, last_day(), config.DEFAULT_DAYS)

    @task
    def transform_events() -> int:
        from cognistream.pipeline import run_transform
        return run_transform(last_day(), config.DEFAULT_DAYS)

    @task
    def find_flow_blocks() -> int:
        from cognistream.pipeline import run_flow
        return run_flow()

    @task
    def load_to_clickhouse() -> None:
        from cognistream.load_clickhouse import load_clickhouse
        load_clickhouse()

    extracts = [extract_source.override(task_id=f"extract_{s}")(s) for s in config.SOURCES]
    extracts >> transform_events() >> find_flow_blocks() >> load_to_clickhouse()


cognistream_daily()
