"""Runs the CogniStream pipeline once a day in Airflow 3.

    fetch survey (Kaggle) --+
                            +--> clean --> find focus blocks --> load ClickHouse
    fetch KaVE logs --------+

The two sources are finished studies, so the fetch steps use their saved copy after the
first run. With a source that still grows, the same daily schedule would pick up new data.
"""
from datetime import timedelta

import pendulum
from airflow.sdk import dag, task


@dag(
    dag_id="cognistream_daily",
    schedule="@daily",
    start_date=pendulum.datetime(2026, 11, 1, tz="Asia/Kolkata"),
    catchup=False,
    max_active_runs=1,  # the runs share files, so never run two together
    default_args={"retries": 2, "retry_delay": timedelta(minutes=1)},
    tags=["cognistream"],
)
def cognistream_daily():
    @task
    def fetch_survey() -> int:
        from cognistream.survey import extract_survey
        return extract_survey()

    @task
    def fetch_coding_logs() -> int:
        from cognistream.kave import extract_kave
        return extract_kave()

    @task
    def clean() -> int:
        from cognistream.pipeline import run_transform
        return run_transform()

    @task
    def find_focus_blocks() -> int:
        from cognistream.pipeline import run_flow
        return run_flow()

    @task
    def load_to_clickhouse() -> None:
        from cognistream.load_clickhouse import load_clickhouse
        load_clickhouse()

    [fetch_survey(), fetch_coding_logs()] >> clean() >> find_focus_blocks() >> load_to_clickhouse()


cognistream_daily()
