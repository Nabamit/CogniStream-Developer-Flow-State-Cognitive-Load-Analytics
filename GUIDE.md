# How to run CogniStream

## Quick start (this laptop, everything is already installed)

1. Open **VS Code**, choose **File > Open Folder**, and select `CogniStream`.
2. Open the terminal with **Terminal > New Terminal**.
3. Start the project:

```powershell
.venv\Scripts\python -m cognistream.api
```

4. Open **http://127.0.0.1:8000** in your browser.
   The **Real-data report** tab shows the analysis. The **Live** tab plays a simulation.
5. To stop, click the terminal and press **Ctrl + C**.

You do not need Docker, internet or any account for this.

To run the pipeline again (about 5 seconds, it uses the saved data):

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

**5. Fetch and process the data.** The first run fetches about 120 MB and takes about 3 minutes. No Kaggle account or key is needed. Later runs need no internet.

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

You should see `41 passed`. The tests do not use the internet.

## Change something

| I want to change | Do this |
|---|---|
| Flow rules, such as 90 minutes | Edit `cognistream/config.py`, run the pipeline, restart the API |
| How many KaVE developers are used | Edit `KAVE_BUDGET_MB` in `cognistream/config.py`, delete `data/raw/kave`, run the pipeline |
| How many alerts each team gets on the Live tab | Edit `MESSAGES_PER_DAY` in `cognistream/live.py`, restart the API |
| Speed of the Live tab | Edit `MINUTES_PER_SECOND` in `cognistream/live.py` (whole numbers from 1 to 5), restart the API |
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

1. **Problem (1 min).** "Commits show output, not what blocks developers." Explain the example from the README.
2. **Real data (1 min).** Name the two sources: KaVE coding logs and the Stack Overflow survey from Kaggle. Open the **Real-data report** and read the headline.
3. **Findings (1 min).** Show "How long focus lasts", then one real day. Then show the survey: 53% feel interrupted, and more searching goes with more interruption.
4. **Data cleaning (1 min).** Show "How the data was cleaned". Explain the machine events: 22,000 commands in one minute cannot be a person. This is the strongest part of the analysis.
5. **Live simulation (1 min).** Say that it is a simulation. Press **Send build alert to Team A** and watch the focus break.
6. **Method (1 min).** Open `cognistream/flow.py`, explain a flow block, and run the tests.

Say this clearly: *"The report uses real data from a small sample. The Live tab is a simulation that shows how the system would work in a company."*

**Questions you may get**

- *Is the data real?* The report is. The Live tab is not, and the screen says so.
- *Why only 12 developers?* The full KaVE archive is 3 GB. We took a random sample of about 100 MB, and the code can fetch more.
- *Why is there no Slack analysis?* No public dataset has real coding times and Slack messages together. We did not invent it.
- *Did a failed build cause the pause?* We cannot say. We only know what happened in the 2 minutes before.
- *What if the 5 minute rule is wrong?* The dashboard shows 10 and 15 minutes too. Flow blocks become more common, but are still the minority.
- *Is this spying on developers?* No. The data is anonymous, and we keep only event times and types.
- *Why DuckDB?* It is columnar like ClickHouse but needs no server. The ClickHouse tables are included too.

## Optional: Airflow and ClickHouse for the review

**Do not run this on an 8 GB laptop.** Use an online machine such as [GitHub Codespaces](https://github.com/features/codespaces) with at least 8 GB of memory, preferably 16 GB. Check its current free limits first. These files **have not been tested yet**, so try them several days before the review.

1. Put the project on GitHub, open the repository, and choose **Code > Codespaces**.
2. In its terminal, start both services. The first start takes several minutes.

```bash
docker compose up -d
```

3. Open port **8080** from the **Ports** tab (keep it private). In Airflow, turn on `cognistream_daily` and press **Trigger**. All five tasks should turn green. The first run fetches about 120 MB.
4. Run the review queries in ClickHouse:

```bash
docker compose exec -T clickhouse clickhouse-client --user cognistream --password local-demo-only --multiquery < clickhouse/demo_queries.sql
```

5. Stop everything, so that you do not use up free hours:

```bash
docker compose down
```

If a task fails, click it in Airflow and read **Logs**. If the services do not start, run `docker compose logs`.

## Problems and fixes

| Problem | Fix |
|---|---|
| "No data yet" | Run the pipeline |
| The report shows an error after an update | Stop the API with Ctrl + C, run the pipeline, start the API again |
| "Kaggle could not be reached" | Check the internet and run the pipeline again |
| The page says "Not Found" | Build the dashboard (step 4), then restart the API |
| "Connection lost" on the Live tab | The API stopped. Start it again; the page reconnects by itself |
| "The backend is not running" | Start the API and refresh the page |
| Port 8000 is already in use | CogniStream is probably running in another terminal. Stop it there with Ctrl + C |
| `npm` "running scripts is disabled" | Type `npm.cmd` instead of `npm` |
| "No module named cognistream" | Open the terminal in the main `CogniStream` folder |
