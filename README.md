# CogniStream

**Developer flow-state and cognitive load analytics.** CogniStream uses real activity data to show how long developers can focus, what happens just before their focus stops, and how common interruptions are.

Made by **Nabamit Dutta** as an internship project. To run it, see [GUIDE.md](GUIDE.md).

## Problem statement

Companies often measure developers by lines of code, commits or closed tickets. These numbers show **output**. They do not show what **blocks** good work.

Example: a developer is fixing a difficult bug. An alert arrives, they check it, and need 15 minutes to get back into the problem. This happens many times a day. The manager sees only "2 commits today", and the real cause stays invisible.

## Our solution

CogniStream turns raw activity logs into answers:

1. **How long** do developers focus without a pause?
2. **What happened just before** a pause?
3. **How many** developers feel interrupted, and is it linked to searching for answers?

## Findings from real data

| Question | Result | Source |
|---|---|---|
| How many focus blocks reached 90 minutes? | **3 of 402** | KaVE |
| How long is a typical focus block? | **10 minutes** (median) | KaVE |
| How many work periods of 90+ minutes contained a flow block? | **3 of 32** | KaVE |
| How long is a typical switch to another app? | **15 seconds** (1,703 switches) | KaVE |
| How many developers say waiting for answers interrupts their work? | **53%** of 25,388 | Survey |
| ...if they search for answers under 15 minutes a day? | 37% | Survey |
| ...if they search for more than 2 hours a day? | 66% | Survey |

Check: Stack Overflow itself also published 53% for this survey question.

## Data sources

| | KaVE Interaction Data | Stack Overflow Developer Survey 2024 |
|---|---|---|
| What it is | Activity recorded inside Visual Studio | Answers from developers |
| From | [TU Darmstadt](https://www.kave.cc/datasets) | [Kaggle](https://www.kaggle.com/datasets/berkayalan/stack-overflow-annual-developer-survey-2024), through the Kaggle API |
| We use | 12 of 85 developers, 450,310 events | 25,388 professional developers |
| Fetched | 99 MB of 3 GB | 18 MB |

- The 12 developers are a **random sample with a fixed seed** from logs of 2 to 20 MB, chosen before any result was seen.
- **KaVE terms:** scientific purposes only, and nobody may try to identify the developers. Raw logs can contain names and file paths, so CogniStream reads them in memory and saves only times and event types.
- The data itself is not in this repository. The pipeline fetches it from the original sources.

KaVE reference: S. Proksch, S. Amann, S. Nadi, *Enriched Event Streams: A General Dataset for Empirical Studies on In-IDE Activities of Software Developers*, MSR 2018.

## Architecture

```text
 +----------------------+        +-----------------------------+
 |  KaVE coding logs    |        |  Stack Overflow survey      |
 |  (partial download)  |        |  (Kaggle API)               |
 +----------+-----------+        +--------------+--------------+
            v                                   v
 1. EXTRACT    kave.py                     survey.py
            +-----------------+-----------------+
                              v
 2. TRANSFORM  remove duplicates and machine events    transform.py  (Polars)
                              v
 3. FLOW       find focus blocks and pauses            flow.py       (Polars)
                              v
 4. LOAD       analytics database                      warehouse.py  (DuckDB)
                              v
 5. API        read-only JSON                          api.py        (FastAPI)
                              v
 6. DASHBOARD  real-data report and live simulation    dashboard/    (React + Tremor)

 LIVE TAB  live.py plays a SIMULATED day -> flow.py -> browser, every second

 Run by:  a Python script (daily use)   or  Apache Airflow (optional)
 Stored:  DuckDB (daily use)            and ClickHouse     (optional)
```

### The most important cleaning step

Visual Studio also fires commands by itself, in one case 22,000 in a single minute. If these counted as work, the data would show focus that never happened. CogniStream uses only events that need a person.

| Step | Events |
|---|---:|
| Raw events | 450,310 |
| Duplicates removed | 12,135 |
| Machine events removed | 350,912 |
| Broken times removed | 3 |
| **Events used** | **87,260** |

### How focus is calculated

| Term | Rule |
|---|---|
| Focus block | Activity with pauses of 5 minutes or less |
| **Flow block** | A focus block of **90 minutes or more** |
| Pause | 5 to 45 minutes without activity. Anything longer is a break |
| Before the pause | What happened in the last 2 minutes: a failed build or test, debugging, or leaving the editor |

All limits can be changed in [cognistream/config.py](cognistream/config.py). The dashboard also shows the result for pause limits of 10 and 15 minutes: 18 and 29 flow blocks.

## The Live tab is a simulation

No public source streams real developers' activity, so the **Live** tab plays an invented day with invented people, where 1 second is 1 minute. It shows how the system would react to events as they arrive. Team A gets more build alerts on purpose. Nothing from this tab is used in the findings.

## Tools used

| Tool | Why we use it | Free? |
|---|---|---|
| Python 3.11 | Extraction and pipeline | Open source |
| Polars | Fast data cleaning and flow logic | Open source |
| DuckDB | Analytics database inside Python, with no server, so it suits 8 GB RAM | Open source |
| FastAPI | Sends results to the dashboard | Open source |
| React, Tremor, Tailwind CSS, Vite | The dashboard | Open source |
| pytest | Automatic tests | Open source |
| Apache Airflow (optional) | Runs the pipeline every day and shows each step | Open source |
| ClickHouse (optional) | Columnar database for very large event logs | Open source |

## Project folders

```text
cognistream/          Python code: the pipeline and the API
  config.py             all rules and settings
  kave.py  survey.py    fetch the two real data sources
  transform.py  flow.py  warehouse.py  pipeline.py  api.py
  live.py               the live simulation
  load_clickhouse.py    optional copy to ClickHouse
dashboard/            React + Tremor dashboard
tests/                automatic tests
airflow/dags/         optional Airflow DAG
clickhouse/           optional tables and review queries
docker-compose.yml    optional: starts Airflow and ClickHouse
data/                 created by the pipeline; safe to delete (it is fetched again)
```

## Limits

- **Small sample:** 12 Visual Studio users from 2016 and 2017. The findings do not describe all developers.
- **No Slack, Jira or team data:** KaVE did not record them, so we do not claim anything about them.
- **Quiet work looks like a pause.** Reading or thinking for more than 5 minutes without touching the editor ends a focus block, so real focus is probably longer than measured.
- **Before is not because.** We know what happened before a pause, not what caused it. For 172 of 239 pauses there was no clear trigger.
- **The survey shows opinions**, and its link between searching and interruption is not proof of a cause.
- The two sources describe different people, so they are never joined.
- The Airflow and ClickHouse files are written but **not yet tested**, because they are too heavy for the development laptop. The dashboard reads DuckDB.

## Privacy

CogniStream uses only the **times and types** of events, never code, names or messages. It is meant to improve working conditions, not to judge individual people.
