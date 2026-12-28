"""Step 5: a small read-only API, which also serves the finished dashboard.

Start it with:  python -m cognistream.api
"""
import asyncio
import json
from contextlib import contextmanager
from datetime import date, datetime, time
from typing import Literal

import duckdb
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from . import config, warehouse
from .live import LiveSession

app = FastAPI(title="CogniStream API", description="Focus and interruption analytics")
live = LiveSession()

# Shortest to longest, as the survey words them
TIME_ORDER = ["Less than 15 minutes a day", "15-30 minutes a day", "30-60 minutes a day",
              "60-120 minutes a day", "Over 120 minutes a day"]


@contextmanager
def database():
    """Open the database only for one request, so the pipeline can replace it any time."""
    if not warehouse.db_path().exists():
        raise HTTPException(503, "No data yet. Run: python -m cognistream.pipeline")
    db = duckdb.connect(str(warehouse.db_path()), read_only=True, config={"memory_limit": "512MB", "threads": 2})
    try:
        yield db
    finally:
        db.close()


def rows(db, sql: str, params=None) -> list[dict]:
    result = db.execute(sql, params or [])
    names = [c[0] for c in result.description]
    return [dict(zip(names, row)) for row in result.fetchall()]


@app.get("/api/focus")
def focus():
    """Findings from the real coding logs (KaVE)."""
    with database() as db:
        summary = rows(db, """
            SELECT count(*)::INT AS blocks, count(DISTINCT developer)::INT AS developers,
                   count(DISTINCT (developer, block_date))::INT AS days,
                   round(sum(minutes) / 60, 1) AS hours, round(median(minutes), 1) AS median_minutes,
                   round(max(minutes))::INT AS longest_minutes,
                   count(*) FILTER (is_flow)::INT AS flow_blocks,
                   count(*) FILTER (ended_by <> 'break')::INT AS pauses,
                   min(block_date) AS first_day, max(block_date) AS last_day
            FROM focus_blocks""")[0]
        summary |= rows(db, """
            SELECT count(*) FILTER (possible_flow > 0)::INT AS long_periods,
                   count(*) FILTER (actual_flow > 0)::INT AS periods_with_flow FROM stretches""")[0]
        summary |= rows(db, """
            SELECT count(*)::INT AS switches, count(DISTINCT developer)::INT AS switch_developers,
                   round(median(away_minutes) * 60)::INT AS switch_seconds FROM switches""")[0]
        lengths = rows(db, """
            SELECT label, count(minutes)::INT AS blocks
            FROM (VALUES (1, 'Under 5', 0, 5), (2, '5 to 10', 5, 10), (3, '10 to 25', 10, 25),
                         (4, '25 to 60', 25, 60), (5, '60 to 90', 60, 90), (6, '90 or more', 90, 1e9))
                 AS bin(position, label, low, high)
            LEFT JOIN focus_blocks ON minutes >= low AND minutes < high
            GROUP BY position, label ORDER BY position""")
        reasons = rows(db, """
            SELECT ended_by AS reason, count(*)::INT AS pauses, round(median(lost_minutes), 1) AS median_minutes
            FROM focus_blocks WHERE ended_by <> 'break' GROUP BY 1 ORDER BY 2 DESC""")
        found = {r["hour"]: r["n"] for r in rows(db, """
            SELECT hour(end_time)::INT AS hour, count(*)::INT AS n
            FROM focus_blocks WHERE ended_by <> 'break' GROUP BY 1""")}
        rules = rows(db, "SELECT * FROM rules ORDER BY pause_minutes")
        quality = rows(db, "SELECT * FROM quality")
    for r in reasons:
        r["label"] = config.PAUSE_LABELS[r["reason"]]
    return {"summary": summary, "lengths": lengths, "reasons": reasons, "rules": rules, "quality": quality,
            "hours": [{"hour": h, "pauses": found.get(h, 0)} for h in range(24)]}


@app.get("/api/survey")
def survey():
    """Findings from the Stack Overflow Developer Survey 2024."""
    with database() as db:
        summary = rows(db, """
            SELECT count(*)::INT AS developers, round(100 * avg(disrupted::INT), 1) AS disrupted_percent
            FROM survey""")[0]
        found = {r["answer"]: r for r in rows(db, """
            SELECT time_searching AS answer, count(*)::INT AS developers,
                   round(100 * avg(disrupted::INT), 1) AS disrupted_percent
            FROM survey WHERE time_searching IS NOT NULL GROUP BY 1""")}
        frustrations = rows(db, """
            WITH answered AS (SELECT frustrations FROM survey WHERE frustrations IS NOT NULL)
            SELECT item, round(100.0 * count(*) / (SELECT count(*) FROM answered), 1) AS percent
            FROM (SELECT unnest(string_split(frustrations, ';')) AS item FROM answered)
            WHERE item <> 'None of these' GROUP BY 1 ORDER BY 2 DESC LIMIT 6""")
    return {"summary": summary, "searching": [found[t] for t in TIME_ORDER if t in found],
            "frustrations": frustrations}


@app.get("/api/days")
def days():
    """Which days can be shown for each developer. The day with the longest focus block comes first."""
    with database() as db:
        return rows(db, """
            SELECT developer, block_date AS day, count(*)::INT AS blocks, round(sum(minutes))::INT AS minutes
            FROM focus_blocks GROUP BY 1, 2 HAVING sum(minutes) >= 30 ORDER BY max(minutes) DESC""")


@app.get("/api/timeline")
def timeline(developer: str, day: date):
    """One developer's day. Times are minutes after midnight on the developer's own clock."""
    midnight = datetime.combine(day, time())
    with database() as db:
        found = rows(db, """
            SELECT start_time, end_time, minutes, is_flow, ended_by, lost_minutes
            FROM focus_blocks WHERE developer = ? AND block_date = ? ORDER BY start_time""", [developer, day])
    if not found:
        raise HTTPException(404, "No recorded work for this developer and day")

    def minute(t) -> float:
        return round((t - midnight).total_seconds() / 60, 1)

    return {"developer": developer, "day": day, "blocks": [{
        "start_minute": minute(b["start_time"]), "end_minute": minute(b["end_time"]),
        "minutes": round(b["minutes"], 1), "is_flow": b["is_flow"], "ended_by": b["ended_by"],
        "label": config.PAUSE_LABELS.get(b["ended_by"]), "lost_minutes": round(b["lost_minutes"], 1)} for b in found]}


@app.get("/api/live")
def live_snapshot():
    """The live simulation at this moment."""
    return live.snapshot()


@app.get("/api/live/stream")
async def live_stream():
    """Push a new snapshot to the browser every second (server-sent events)."""
    async def updates():
        server = getattr(app.state, "server", None)
        while not (server and server.should_exit):  # end the stream when the app stops
            yield f"data: {json.dumps(await run_in_threadpool(live.snapshot))}\n\n"
            await asyncio.sleep(1)

    return StreamingResponse(updates(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"})


@app.post("/api/live/alert", status_code=204)
def live_alert(team: Literal["Team A", "Team B"]):
    """Send a simulated build alert to everybody in one team."""
    live.send_alert(team)


@app.post("/api/live/pause", status_code=204)
def live_pause(paused: bool):
    live.set_paused(paused)


@app.post("/api/live/restart", status_code=204)
def live_restart():
    live.restart()


if config.DASHBOARD_DIR.exists():
    app.mount("/", StaticFiles(directory=config.DASHBOARD_DIR, html=True), name="dashboard")


def main() -> None:
    if not config.DASHBOARD_DIR.exists():
        print("The dashboard is not built yet. Run: npm run build  (inside the dashboard folder)")
    print("CogniStream is starting. Open http://127.0.0.1:8000 in your browser. Press Ctrl+C to stop.")
    app.state.server = uvicorn.Server(uvicorn.Config(
        app, host="127.0.0.1", port=8000, log_level="warning", timeout_graceful_shutdown=3))
    try:
        app.state.server.run()
    except KeyboardInterrupt:
        print("CogniStream stopped.")


if __name__ == "__main__":
    main()
