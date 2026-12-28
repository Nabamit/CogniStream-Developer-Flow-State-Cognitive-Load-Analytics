"""Step 5: a small read-only API, which also serves the finished dashboard.

Start it with:  python -m cognistream.api
"""
import asyncio
import json
from contextlib import contextmanager
from datetime import date, datetime, timezone
from typing import Annotated, Literal

import duckdb
import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from . import config, warehouse
from .live import LiveSession

app = FastAPI(title="CogniStream API", description="Focus and interruption analytics (mock data)")

Team = Annotated[Literal["all", "Team A", "Team B"], Query(description="Which team to show")]
live = LiveSession()
DEVELOPERS = {p[0]: p[1] for p in config.PEOPLE}


@contextmanager
def database():
    """Open the database only for one request, so the pipeline can replace it any time."""
    if not warehouse.db_path().exists():
        raise HTTPException(503, "No data yet. Run: python -m cognistream.pipeline")
    db = duckdb.connect(str(warehouse.db_path()), read_only=True, config={"memory_limit": "512MB", "threads": 2})
    try:
        db.execute("SET TimeZone = 'UTC'")
        yield db
    finally:
        db.close()


def rows(db, sql: str, params=None) -> list[dict]:
    result = db.execute(sql, params or {})
    names = [c[0] for c in result.description]
    return [dict(zip(names, row)) for row in result.fetchall()]


def percent(part: float, whole: float) -> float:
    return round(100 * part / whole, 1) if whole else 0.0


def team_summary(db, team: str) -> dict:
    where = "WHERE ($team = 'all' OR team = $team)"
    p = {"team": team}
    events = rows(db, f"""
        SELECT coalesce(sum(quantity) FILTER (event_type = 'commit'), 0)::INT AS commits,
               coalesce(sum(epoch(end_time - event_time)) FILTER (event_type = 'coding'), 0) / 3600 AS coding_hours,
               count(*) FILTER (source = 'slack')::INT AS messages
        FROM events {where}""", p)[0]
    blocks = rows(db, f"""
        SELECT count(*) FILTER (is_flow)::INT AS flow_blocks,
               count(*) FILTER (ended_by <> 'break')::INT AS interruptions,
               coalesce(sum(lost_minutes), 0) / 60 AS recovery_hours
        FROM focus_blocks {where}""", p)[0]
    flow = rows(db, f"""
        SELECT coalesce(sum(possible_flow), 0) / 60 AS possible_flow_hours,
               coalesce(sum(actual_flow), 0) / 60 AS actual_flow_hours
        FROM stretches {where}""", p)[0]
    result = {"team": team, **events, **blocks, **flow}
    result["tax_percent"] = percent(
        flow["possible_flow_hours"] - flow["actual_flow_hours"], flow["possible_flow_hours"])
    return {k: round(v, 1) if isinstance(v, float) else v for k, v in result.items()}


@app.get("/api/info")
def info():
    with database() as db:
        first, last = db.execute("SELECT min(event_date), max(event_date) FROM events").fetchone()
        days = [r[0] for r in db.execute("SELECT DISTINCT block_date FROM focus_blocks ORDER BY 1").fetchall()]
    return {"first_day": first, "last_day": last, "days": days, "flow_block_minutes": config.FLOW_BLOCK_MIN,
            "developers": [{"name": n, "team": t} for n, t in DEVELOPERS.items()]}


@app.get("/api/summary")
def summary(team: Team = "all"):
    with database() as db:
        return team_summary(db, team)


@app.get("/api/teams")
def teams():
    with database() as db:
        return [team_summary(db, t) for t in sorted(set(DEVELOPERS.values()))]


@app.get("/api/interruptions")
def interruptions(team: Team = "all"):
    """Why focus breaks (causes, with a 'what if') and when it breaks (hours)."""
    where = "($team = 'all' OR team = $team)"
    with database() as db:
        causes = rows(db, f"""
            SELECT ended_by AS cause, count(*)::INT AS interruptions, round(sum(lost_minutes) / 60, 1) AS lost_hours,
                   round(avg(lost_minutes), 1) AS average_minutes
            FROM focus_blocks WHERE ended_by <> 'break' AND {where}
            GROUP BY 1 ORDER BY sum(lost_minutes) DESC""", {"team": team})
        gains = ", ".join(f"coalesce(sum(flow_without_{c}), 0) / 60 AS {c}" for c in config.INTERRUPTION_LABELS)
        flow = rows(db, f"""
            SELECT coalesce(sum(possible_flow), 0) / 60 AS possible, coalesce(sum(actual_flow), 0) / 60 AS actual,
                   {gains} FROM stretches WHERE {where}""", {"team": team})[0]
        offset = "INTERVAL 330 MINUTE"  # India is UTC+5:30 all year
        found = {r["hour"]: r["n"] for r in rows(db, f"""
            SELECT hour((end_time AT TIME ZONE 'UTC') + {offset})::INT AS hour, count(*)::INT AS n
            FROM focus_blocks WHERE ended_by <> 'break' AND {where} GROUP BY 1""", {"team": team})}
    for c in causes:
        c["label"] = config.INTERRUPTION_LABELS[c["cause"]]
        c["regained_flow_hours"] = round(flow[c["cause"]] - flow["actual"], 1)
        c["tax_without_percent"] = percent(flow["possible"] - flow[c["cause"]], flow["possible"])
    return {"causes": causes, "hours": [{"hour": h, "interruptions": found.get(h, 0)} for h in range(9, 19)]}


@app.get("/api/trend")
def trend():
    """Tax per team per week."""
    with database() as db:
        return rows(db, """
            SELECT date_trunc('week', stretch_date)::DATE AS week,
                   round(100 * (1 - sum(actual_flow) FILTER (team = 'Team A')
                       / nullif(sum(possible_flow) FILTER (team = 'Team A'), 0)), 1) AS "Team A",
                   round(100 * (1 - sum(actual_flow) FILTER (team = 'Team B')
                       / nullif(sum(possible_flow) FILTER (team = 'Team B'), 0)), 1) AS "Team B"
            FROM stretches GROUP BY 1 ORDER BY 1""")


@app.get("/api/timeline")
def timeline(developer: str, day: date):
    """One developer's day. Times are minutes after midnight, office time."""
    if developer not in DEVELOPERS:
        raise HTTPException(404, "Unknown developer")

    def minute(t) -> float:
        local = t.astimezone(config.OFFICE_TZ)
        return round(local.hour * 60 + local.minute + local.second / 60, 1)

    with database() as db:
        # epoch_us avoids needing an extra time zone library
        found = db.execute("""
            SELECT epoch_us(start_time), epoch_us(end_time), minutes, is_flow, ended_by, lost_minutes
            FROM focus_blocks WHERE developer = ? AND block_date = ? ORDER BY start_time""",
                           [developer, day]).fetchall()
    return {"developer": developer, "team": DEVELOPERS[developer], "day": day, "blocks": [{
        "start_minute": minute(_from_us(s)), "end_minute": minute(_from_us(e)), "minutes": round(m, 1),
        "is_flow": flow, "ended_by": cause, "label": config.INTERRUPTION_LABELS.get(cause),
        "lost_minutes": round(lost, 1)} for s, e, m, flow, cause, lost in found]}


def _from_us(value: int):
    return datetime.fromtimestamp(value / 1_000_000, timezone.utc)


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
