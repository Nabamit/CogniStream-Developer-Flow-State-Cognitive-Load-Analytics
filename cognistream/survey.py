"""Source 2: the Stack Overflow Developer Survey 2024, fetched with Kaggle's API (18 MB).

https://www.kaggle.com/datasets/berkayalan/stack-overflow-annual-developer-survey-2024
The dataset is public, so no Kaggle key is needed.
"""
import io
import urllib.error
import urllib.request
import zipfile

import polars as pl

from . import config

URL = ("https://www.kaggle.com/api/v1/datasets/download/"
       "berkayalan/stack-overflow-annual-developer-survey-2024/survey_results_public.csv")

# Survey column -> our name. The other 100+ columns are not needed.
COLUMNS = {
    "ResponseId": "response_id", "MainBranch": "main_branch", "RemoteWork": "work_mode",
    "Knowledge_7": "waiting_disrupts",   # "Waiting on answers to questions often causes interruptions..."
    "TimeSearching": "time_searching", "TimeAnswering": "time_answering", "Frustration": "frustrations",
}


def path():
    return config.DATA_DIR / "raw" / "survey_2024.zip"


def extract_survey() -> int:
    """Fetch the survey once. Later runs use the saved copy."""
    if not path().exists():
        path().parent.mkdir(parents=True, exist_ok=True)
        try:
            with urllib.request.urlopen(URL, timeout=120) as response:
                data = response.read()
        except urllib.error.URLError as error:
            raise RuntimeError(f"Kaggle could not be reached ({error}). Check the internet and try again.") from error
        if not zipfile.is_zipfile(io.BytesIO(data)):
            raise RuntimeError("Kaggle did not send the survey file. Try again later.")
        path().write_bytes(data)
    return path().stat().st_size


def clean_survey() -> pl.DataFrame:
    """Keep professional developers who answered the question about interruptions."""
    with zipfile.ZipFile(path()) as z:
        raw = pl.read_csv(z.read(z.namelist()[0]), columns=list(COLUMNS), infer_schema=False, null_values=["NA"])
    return (
        raw.rename(COLUMNS)
        .filter(pl.col("main_branch") == "I am a developer by profession", pl.col("waiting_disrupts").is_not_null())
        .unique("response_id")
        .with_columns(
            response_id=pl.col("response_id").cast(pl.Int64),
            work_mode=pl.col("work_mode").str.replace(r" \(.*\)", ""),
            disrupted=pl.col("waiting_disrupts").is_in(["Agree", "Strongly agree"]))
        .drop("main_branch")
        .sort("response_id")
    )
