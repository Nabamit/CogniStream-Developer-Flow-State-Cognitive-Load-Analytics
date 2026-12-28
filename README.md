# CogniStream

**Developer flow-state and cognitive load analytics.** CogniStream shows when, why and how often developers lose their focus, so that a manager can fix the cause.

Made by **Nabamit Dutta** as an internship project.

> This is a working prototype that uses **simulated data**. All people and teams are fictional. To run it, see [GUIDE.md](GUIDE.md).

## Problem statement

Companies often measure developers by lines of code, commits or closed tickets. These numbers show **output**. They do not show what **blocks** good work.

Example: Riya is fixing a difficult bug. A Slack alert says "Build failed". It is not about her code, but she checks it, and needs 15 minutes to get back into the problem. This happens many times a day. Her manager sees only "2 commits today", and the real cause stays invisible.

## Our solution

CogniStream merges the event logs of four tools into one timeline, and answers three questions:

1. **How much** focus time is lost? (the "context-switching tax")
2. **What** causes it, and at what time of day?
3. **What would improve** if one type of message stopped interrupting people?

The dashboard has two tabs:

- **Live:** a simulated working day that streams to the screen, where 1 second is 1 minute. Press **Send build alert to Team A** and watch the team's focus break.
- **30-day report:** the analysis of 30 days of data from the pipeline.

### What the 30-day report shows

| | Team A | Team B |
|---|---:|---:|
| Commits | 505 | 570 |
| Hours in the IDE | 475 | 515 |
| Interruptions | 432 | 166 |
| Flow blocks (90+ minutes) | 81 | 164 |
| **Context-switching tax** | **70%** | **32%** |

The output of the teams is similar, but Team A loses far more focus. The main cause is CI/CD build alerts. Without those interruptions, Team A's tax would be about 31%. A manager could therefore send build alerts only to the person responsible, or group them together.

**Team A's extra alerts were put into the mock data on purpose.** Because we know the right answer, we can check that the system finds it. These numbers are not facts about real teams.

## Architecture

```text
 +----------+  +---------+  +--------+  +-----------------+
 |  GitHub  |  |  Slack  |  |  Jira  |  |  ActivityWatch  |   mock APIs
 +----+-----+  +----+----+  +---+----+  +--------+--------+   (4 formats, 4 kinds of user ID)
      +-------------+-----+-----+----------------+
                          v
               1. EXTRACT   raw JSON files          extract.py
                          v
               2. TRANSFORM clean and merge         transform.py   (Polars)
                          v
               3. FLOW      find focus blocks       flow.py        (Polars)
                          v
               4. LOAD      analytics database      warehouse.py   (DuckDB)
                          v
               5. API       read-only JSON          api.py         (FastAPI)
                          v
               6. DASHBOARD charts                  dashboard/     (React + Tremor)

 LIVE MODE   live.py plays a simulated day in memory -> flow.py (same rules)
             -> pushed to the browser every second (server-sent events)

 Run by:  a Python script (daily use)   or  Apache Airflow (optional, for the review)
 Stored:  DuckDB (daily use)            and ClickHouse     (optional, for the review)
```

### How focus is calculated

| Step | Rule |
|---|---|
| Coding session | Coding events with pauses of 5 minutes or less are joined |
| Focus block | A session is cut wherever a Slack message arrives |
| **Flow block** | A focus block of **90 minutes or more** |
| Interruption | A message that ended a block, where coding started again within 45 minutes |
| Possible flow | Work periods that would have lasted 90+ minutes without messages |
| **Context-switching tax** | (possible flow - actual flow) / possible flow |

Worked example: 100 min coding, a build alert, 20 min lost, then 80 min coding. Possible flow is 200 min. Actual flow is 100 min, because the second block is shorter than 90. The tax is 50%.

All limits can be changed in [cognistream/config.py](cognistream/config.py).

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

**Why DuckDB as well as ClickHouse?** The original plan uses Airflow and ClickHouse, which need more memory than an 8 GB laptop can spare. Both databases are columnar and hold the same tables, so the project can be developed on DuckDB and also loaded into ClickHouse.

## Project folders

```text
cognistream/          Python code: the pipeline and the API
  config.py             all rules and settings
  mock_apis.py          simulated GitHub, Slack, Jira and ActivityWatch
  extract.py  transform.py  flow.py  warehouse.py  pipeline.py  api.py
  live.py               the live simulation
  load_clickhouse.py    optional copy to ClickHouse
dashboard/            React + Tremor dashboard
tests/                automatic tests
airflow/dags/         optional Airflow DAG
clickhouse/           optional tables and review queries
docker-compose.yml    optional: starts Airflow and ClickHouse
data/                 created by the pipeline; safe to delete
```

## Limits

- All data is simulated, **including the Live tab**. Real GitHub, Slack and Jira connections are not built.
- The live day is kept in memory only. It is not saved to the database, and it does not change the 30-day report.
- Live numbers are "so far today". They can go down again when a focus block that is still running reaches 90 minutes.
- The Airflow and ClickHouse files are written but **not yet tested**, because they are too heavy for the development laptop.
- The dashboard reads DuckDB, not ClickHouse.
- Every Slack message during coding ends a focus block, even if the developer ignored it. This follows the project's definition of flow.
- The "what if" numbers are estimates. In real life another message might interrupt instead.
- There is no login, so the app only accepts connections from the same computer.

## Privacy

CogniStream uses only the **times and types** of events. It never records the screen, keys or the content of code. The one-developer view is there to explain the method. With real people, use team totals only and ask for consent first.
