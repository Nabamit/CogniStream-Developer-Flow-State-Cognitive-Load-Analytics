import { Button, Card, LineChart, Text, Title } from "@tremor/react";
import { useState } from "react";
import { useLiveStream, type LiveSnapshot } from "./api";
import { clock, HourAxis, Lane, LaneLegend } from "./Lane";

const STATE_DOT = { coding: "bg-focus", interrupted: "bg-lost", break: "bg-tremor-content-subtle" };

function TeamCard({ team }: { team: LiveSnapshot["teams"][number] }) {
  const facts: [string, string][] = [
    ["Coding now", `${team.coding_now} of ${team.developers}`],
    ["Interruptions", String(team.interruptions)],
    ["Flow blocks", String(team.flow_blocks)],
  ];
  return (
    <Card>
      <div className="flex items-center gap-2">
        <span className={`h-3 w-3 rounded-sm ${team.team === "Team A" ? "bg-team-a" : "bg-team-b"}`} />
        <Title>{team.team}</Title>
      </div>
      <p className="mt-3 text-4xl font-semibold tabular-nums">
        {team.tax_percent === null ? "–" : `${Math.round(team.tax_percent)}%`}
      </p>
      <Text>{team.tax_percent === null ? "Tax appears after 90 min of work" : "of possible flow time lost so far today"}</Text>
      <dl className="mt-4 grid grid-cols-3 gap-3 border-t border-tremor-border pt-4">
        {facts.map(([label, value]) => (
          <div key={label}>
            <dt className="text-tremor-default text-tremor-content">{label}</dt>
            <dd className="text-lg font-semibold tabular-nums">{value}</dd>
          </div>
        ))}
      </dl>
    </Card>
  );
}

export default function Live() {
  const { data, connected } = useLiveStream();
  const [failed, setFailed] = useState(false);

  const send = (path: string) =>
    fetch(`/api/live/${path}`, { method: "POST" })
      .then((r) => setFailed(!r.ok))
      .catch(() => setFailed(true));

  if (!data) {
    return <Text>{connected ? "Connecting to the live stream…" : "The backend is not running. Run: python -m cognistream.api"}</Text>;
  }

  const running = connected && !data.paused;
  const state = !connected ? "Connection lost, trying again" : data.paused ? "Paused" : "Live simulation";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="flex items-center gap-2.5 text-lg font-semibold">
            <span className={`h-2.5 w-2.5 rounded-full ${running ? "bg-lost motion-safe:animate-pulse" : "bg-tremor-content-subtle"}`} />
            <span role="status">{state}</span>
            <span className="tabular-nums">{clock(data.minute)}</span>
          </p>
          <Text>
            Day {data.day}, {data.event_count} events. Simulated people and data. 1 second = 1 minute.
          </Text>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button onClick={() => send("alert?team=Team%20A")} disabled={!running}>Send build alert to Team A</Button>
          <Button variant="secondary" onClick={() => send("alert?team=Team%20B")} disabled={!running}>To Team B</Button>
          <Button variant="secondary" onClick={() => send(`pause?paused=${!data.paused}`)} disabled={!connected}>
            {data.paused ? "Resume" : "Pause"}
          </Button>
          <Button variant="secondary" onClick={() => send("restart")} disabled={!connected}>Restart</Button>
        </div>
      </div>
      {failed && <Text>That button did not work. Check that the backend is running.</Text>}

      <section className="grid gap-6 md:grid-cols-2" aria-label="Teams">
        {data.teams.map((t) => <TeamCard key={t.team} team={t} />)}
      </section>

      <Card>
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <Title>Everyone's day so far</Title>
            <Text>Watch a bar turn dark when it reaches 90 minutes, or stop when a message arrives</Text>
          </div>
          <LaneLegend lost="Time lost after a message" />
        </div>
        <div className="mt-5 overflow-x-auto pb-1">
          <div className="min-w-[820px]">
            {data.developers.map((d, i) => (
              <div
                key={d.name}
                className={`grid grid-cols-[4.5rem_1fr_11rem] items-center gap-4 py-1.5 ${i > 0 && data.developers[i - 1].team !== d.team ? "mt-3 border-t border-tremor-border pt-4" : ""}`}
              >
                <div className="leading-tight">
                  <p className="text-tremor-default font-medium">{d.name}</p>
                  <p className="text-tremor-label text-tremor-content">{d.team}</p>
                </div>
                <Lane
                  blocks={d.blocks} className="h-7" now={data.minute}
                  lostSince={d.state === "interrupted" ? d.blocks[d.blocks.length - 1]?.end_minute : undefined}
                />
                <p className="flex items-center gap-2 text-tremor-default tabular-nums">
                  <span className={`h-2 w-2 shrink-0 rounded-full ${STATE_DOT[d.state]}`} />
                  {d.detail}
                </p>
              </div>
            ))}
            <div className="grid grid-cols-[4.5rem_1fr_11rem] gap-4">
              <span />
              <HourAxis />
            </div>
          </div>
        </div>
      </Card>

      <section className="grid gap-6 lg:grid-cols-2">
        <Card>
          <Title>Developers coding right now</Title>
          <Text>Out of 5 in each team. Drops are interruptions and lunch.</Text>
          <LineChart
            className="mt-4 h-72" data={data.history.map((h) => ({ ...h, time: clock(h.minute) }))} index="time"
            categories={["Team A", "Team B"]} colors={["team-a", "team-b"]} minValue={0} maxValue={5}
            allowDecimals={false} yAxisWidth={28} curveType="step" startEndOnly showAnimation={false}
          />
        </Card>
        <Card>
          <Title>Event stream</Title>
          <Text>Newest first, from all sources</Text>
          <ul className="mt-4 h-72 divide-y divide-tremor-border overflow-y-auto" tabIndex={0} aria-label="Event stream">
            {data.feed.map((e) => (
              <li key={e.id} className="flex gap-3 py-2 text-tremor-default">
                <span className="tabular-nums text-tremor-content">{clock(e.minute)}</span>
                <span className="w-16 shrink-0 text-tremor-content">{e.source}</span>
                <span className={e.broke_focus ? "font-medium" : ""}>
                  {e.broke_focus && <span className="mr-2 inline-block h-2 w-2 rounded-full bg-lost" />}
                  {e.developer}: {e.text}
                </span>
              </li>
            ))}
          </ul>
        </Card>
      </section>
    </div>
  );
}
