# How to run CogniStream

## Quick start (this laptop, everything is already installed)

1. Open **VS Code**, choose **File > Open Folder**, and select `CogniStream`.
2. Open the terminal with **Terminal > New Terminal**.
3. Start the project:

```powershell
.venv\Scripts\python -m cognistream.api
```

4. Open **http://127.0.0.1:8000** in your browser.
   The **Live** tab starts playing immediately. The **30-day report** tab shows the full analysis.
5. To stop, click the terminal and press **Ctrl + C**.

You do not need Docker, internet or any account for this.

To create the data again (about 5 seconds):

```powershell
.venv\Scripts\python -m cognistream.pipeline
```

You can also use **Terminal > Run Task** in VS Code and pick a task by name.

## Setup on a new computer

Install these free programs first: [Python 3.11 or newer](https://www.python.org/downloads/), [Node.js](https://nodejs.org/) 22.12 or newer, and [VS Code](https://code.visualstudio.com/). Then run these commands one by one inside the `CogniStream` folder. The downloads need about 500 MB of disk space.

**1. Create a private Python environment**

```powershell
python -m venv .venv
```

**2. Install the Python libraries**

```powershell
.venv\Scripts\python -m pip install -r requirements.txt
```

**3. Install the dashboard libraries**

```powershell
npm --prefix dashboard ci
```

**4. Build the dashboard**

```powershell
npm --prefix dashboard run build
```

**5. Create the data**

```powershell
.venv\Scripts\python -m cognistream.pipeline
```

**6. Start the project**, then open http://127.0.0.1:8000

```powershell
.venv\Scripts\python -m cognistream.api
```

This project was tested with Python 3.11. If a library fails to install on a very new Python, use 3.11, 3.12 or 3.13.

## Run the tests

```powershell
.venv\Scripts\python -m pytest -q
```

You should see `23 passed`.

## Change something

| I want to change | Do this |
|---|---|
| Flow rules, such as 90 minutes | Edit `cognistream/config.py`, run the pipeline, restart the API |
| How many alerts each team gets | Edit `MESSAGES_PER_DAY` in `cognistream/mock_apis.py`, run the pipeline |
| Speed of the Live tab | Edit `MINUTES_PER_SECOND` in `cognistream/live.py` (whole numbers from 1 to 5), restart the API |
| The dates | `.venv\Scripts\python -m cognistream.pipeline --end 2026-12-31 --days 60` |
| The dashboard | Edit `dashboard/src`, then build it again (step 4 above) |

While you edit the dashboard, you can see changes live. Keep the API running in one terminal, run this in a second one, and open http://localhost:5173

```powershell
npm --prefix dashboard run dev
```

## Using the Live tab

| Button | What it does |
|---|---|
| **Send build alert to Team A** | Everybody in Team A gets a build alert. Most of them stop coding |
| **To Team B** | The same for Team B |
| **Pause** | Stops the clock, so you have time to explain |
| **Restart** | Starts the same day again from 09:40 |

- 1 real second is 1 simulated minute. The first flow blocks appear after about 100 seconds, and a full day takes about 8 minutes. Then the next day starts.
- Day 1 is the same after every restart until you press an alert button, so you can practise with it.
- The simulation waits when no browser is showing the Live tab.

## 6-minute demo for mentors

**Before you begin:** open the Live tab, press Restart, and let it run for about 2 minutes while you introduce yourself.

1. **Problem (1 min).** "Commits show output, not what blocks developers." Explain the Riya example from the README.
2. **Live (1 min).** On the Live tab, point at the dark bars (flow blocks). Press **Send build alert to Team A**. Team A stops coding and the bars turn red, while Team B continues.
3. **Pipeline (1 min).** Run the pipeline. Point at the four steps: extract, transform, flow, load.
4. **Result (1 min).** Open the 30-day report on Team A and read the headline. Then show "Similar output, different focus": commits are close, but the tax is not.
5. **Cause and fix (1 min).** Show "Why focus breaks", then the "What if" table. Switch to Team B to compare.
6. **Method (1 min).** Show one developer's day and explain a flow block. Open `cognistream/flow.py`, then run the tests.

Say this clearly: *"This prototype uses simulated data with a known pattern. It proves that the method works. Real data can be connected later."*

**Questions you may get**

- *Is the Live tab real data?* No. It is a live simulation. The same rules process each event as it arrives, so a real source could replace the simulator later.
- *Why not real data?* Real activity data is private. The project plan also asks for mock APIs.
- *How do you know the result is correct?* The tests compare the logic with small cases calculated by hand, and we know which pattern was put into the data.
- *Is this spying on developers?* No. It uses only event times and types, and the goal is to fix alert settings.
- *Why DuckDB?* It is columnar like ClickHouse but needs no server. The ClickHouse tables are included too.

## Optional: Airflow and ClickHouse for the review

**Do not run this on an 8 GB laptop.** Use an online machine such as [GitHub Codespaces](https://github.com/features/codespaces) with at least 8 GB of memory, preferably 16 GB. Check its current free limits first. These files **have not been tested yet**, so try them several days before the review.

1. Put the project on GitHub, open the repository, and choose **Code > Codespaces**.
2. In its terminal, start both services. The first start takes several minutes.

```bash
docker compose up -d
```

3. Open port **8080** from the **Ports** tab (keep it private). In Airflow, turn on `cognistream_daily` and press **Trigger**. All seven tasks should turn green.
4. Run the review queries in ClickHouse:

```bash
docker compose exec -T clickhouse clickhouse-client --user cognistream --password local-demo-only --multiquery < clickhouse/demo_queries.sql
```

5. Stop everything, so that you do not use up free hours:

```bash
docker compose down
```

Airflow uses the last 30 days up to yesterday, so its numbers differ from the laptop demo. Query 4 uses dates in December 2026; change them if you run it much later.

If a task fails, click it in Airflow and read **Logs**. If the services do not start, run `docker compose logs`.

## Problems and fixes

| Problem | Fix |
|---|---|
| "No data yet" | Run the pipeline |
| The page says "Not Found" | Build the dashboard (step 4), then restart the API |
| "Connection lost" on the Live tab | The API stopped. Start it again; the page reconnects by itself |
| "The backend is not running" | Start the API and refresh the page |
| Port 8000 is already in use | CogniStream is probably running in another terminal. Stop it there with Ctrl + C |
| `npm` "running scripts is disabled" | Type `npm.cmd` instead of `npm` |
| "No module named cognistream" | Open the terminal in the main `CogniStream` folder |
