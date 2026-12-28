import { BarChart, Card, LineChart, Metric, Select, SelectItem, Text, Title } from "@tremor/react";
import { useState } from "react";
import { useApi, type Info, type Interruptions, type Summary, type Team, type TrendWeek } from "./api";
import DayTimeline from "./DayTimeline";

const number = (v: number) => v.toLocaleString("en-IN");
const hours = (v: number) => `${Math.round(v)} h`;
const percent = (v: number) => `${Math.round(v)}%`;
const shortDate = (day: string) =>
  new Date(`${day}T00:00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short" });

/** The rows of the team comparison: output first, then focus. */
const COMPARISON: [string, (s: Summary) => string][] = [
  ["Commits", (s) => number(s.commits)],
  ["Hours in the IDE", (s) => hours(s.coding_hours)],
  ["Slack messages received", (s) => number(s.messages)],
  ["Interruptions", (s) => number(s.interruptions)],
  ["Flow blocks", (s) => number(s.flow_blocks)],
  ["Context-switching tax", (s) => percent(s.tax_percent)],
];

function Stat({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <Card className="p-5">
      <Text>{label}</Text>
      <Metric className="mt-1">{value}</Metric>
      <Text className="mt-1">{note}</Text>
    </Card>
  );
}

export default function Report() {
  const [team, setTeam] = useState<Team>("Team A");
  const query = `?team=${encodeURIComponent(team)}`;
  const info = useApi<Info>("/api/info");
  const summary = useApi<Summary>(`/api/summary${query}`);
  const teams = useApi<Summary[]>("/api/teams");
  const interruptions = useApi<Interruptions>(`/api/interruptions${query}`);
  const trend = useApi<TrendWeek[]>("/api/trend");

  const error = [info, summary, teams, interruptions, trend].find((r) => r.error)?.error;
  if (error) {
    return (
      <div className="mx-auto max-w-xl py-8">
        <Card>
          <Title>The dashboard has no data to show</Title>
          <Text className="mt-2">{error}</Text>
          <Text className="mt-2">Then refresh this page.</Text>
        </Card>
      </div>
    );
  }
  if (!info.data || !summary.data || !teams.data || !interruptions.data || !trend.data) {
    return <Text>Loading…</Text>;
  }

  const s = summary.data;
  const { causes } = interruptions.data;
  const top = [...causes].sort((a, b) => b.regained_flow_hours - a.regained_flow_hours)[0];
  const who = team === "all" ? "Both teams together" : team;
  const lose = team === "all" ? "lose" : "loses";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <Text>
          {shortDate(info.data.first_day)} to {shortDate(info.data.last_day)}, simulated data
        </Text>
        <Select className="w-44" value={team} onValueChange={(v) => setTeam(v as Team)} enableClear={false} aria-label="Team">
          <SelectItem value="Team A">Team A</SelectItem>
          <SelectItem value="Team B">Team B</SelectItem>
          <SelectItem value="all">Both teams</SelectItem>
        </Select>
      </div>

      <Card className="p-6 sm:p-8">
        <h2 className="max-w-3xl text-2xl font-semibold leading-snug sm:text-3xl">
          {who} {lose} {percent(s.tax_percent)} of possible flow time to Slack interruptions.
        </h2>
        <p className="mt-3 max-w-3xl text-tremor-content">
          Without messages, {hours(s.possible_flow_hours)} could have been deep focus. Only {hours(s.actual_flow_hours)} was.
          {top && (
            <>
              {" "}The biggest cause is <strong className="text-tremor-content-strong">{top.label.replace(/^[A-Z](?=[a-z])/, (c) => c.toLowerCase())}s</strong>.
              If they had not interrupted anyone, the loss would be about {percent(top.tax_without_percent)}.
            </>
          )}
        </p>
      </Card>

      <section className="grid grid-cols-2 gap-4 lg:grid-cols-4" aria-label="Key numbers">
        <Stat label="Flow blocks" value={number(s.flow_blocks)} note={`${info.data.flow_block_minutes}+ min without a message`} />
        <Stat label="Interruptions" value={number(s.interruptions)} note="Messages that broke focus" />
        <Stat label="Time to refocus" value={hours(s.recovery_hours)} note="Between message and coding again" />
        <Stat label="Hours in the IDE" value={hours(s.coding_hours)} note={`${number(s.commits)} commits`} />
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <Card>
          <Title>Why focus breaks</Title>
          <Text>Hours lost before coding again, by type of message</Text>
          <BarChart
            className="mt-4 h-56" data={causes.map((c) => ({ label: c.label, "Hours lost": c.lost_hours }))}
            index="label" categories={["Hours lost"]} colors={["focus"]}
            layout="vertical" yAxisWidth={130} showLegend={false} barCategoryGap={14}
            valueFormatter={(v) => `${v} h`}
          />
        </Card>
        <Card>
          <Title>When focus breaks</Title>
          <Text>Interruptions by hour of the day</Text>
          <BarChart
            className="mt-4 h-56"
            data={interruptions.data.hours.map((h) => ({ hour: `${h.hour}:00`, Interruptions: h.interruptions }))}
            index="hour" categories={["Interruptions"]} colors={["focus"]} showLegend={false} yAxisWidth={36}
            barCategoryGap={6} valueFormatter={number}
          />
        </Card>
      </section>

      <Card>
        <Title>What if one type of message stopped interrupting?</Title>
        <Text>An estimate. It joins the focus blocks that were separated only by that type of message.</Text>
        <div className="overflow-x-auto">
          <table className="mt-4 w-full text-left text-tremor-default">
            <thead className="text-tremor-content">
              <tr>
                <th className="py-2 pr-4 font-medium">Message type</th>
                {["Interruptions", "Average time to return", "Flow regained", "Tax would be"].map((h) => (
                  <th key={h} className="whitespace-nowrap py-2 pl-4 text-right font-medium">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-tremor-border">
              {causes.map((c) => (
                <tr key={c.cause}>
                  <td className="whitespace-nowrap py-2.5 pr-4 font-medium">{c.label}</td>
                  <td className="py-2.5 pl-4 text-right tabular-nums">{number(c.interruptions)}</td>
                  <td className="py-2.5 pl-4 text-right tabular-nums">{Math.round(c.average_minutes)} min</td>
                  <td className="py-2.5 pl-4 text-right tabular-nums">{hours(c.regained_flow_hours)}</td>
                  <td className="py-2.5 pl-4 text-right tabular-nums">{percent(c.tax_without_percent)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <section className="grid gap-6 lg:grid-cols-2">
        <Card>
          <Title>Similar output, different focus</Title>
          <Text>Commits alone would not show the problem</Text>
          <table className="mt-4 w-full text-left text-tremor-default">
            <thead className="text-tremor-content">
              <tr>
                <th className="py-2 font-medium">Measure</th>
                {teams.data.map((t) => (
                  <th key={t.team} className="py-2 pl-4 text-right font-medium">{t.team}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-tremor-border">
              {COMPARISON.map(([label, show]) => (
                <tr key={label}>
                  <td className="py-2.5">{label}</td>
                  {teams.data!.map((t) => (
                    <td key={t.team} className="py-2.5 pl-4 text-right font-medium tabular-nums">{show(t)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
        <Card>
          <Title>Context-switching tax by week</Title>
          <Text>Share of possible flow time that was lost. Lower is better.</Text>
          <LineChart
            className="mt-4 h-64" data={trend.data.map((w) => ({ ...w, week: shortDate(w.week) }))} index="week"
            categories={["Team A", "Team B"]} colors={["team-a", "team-b"]} minValue={0} maxValue={100}
            yAxisWidth={44} valueFormatter={percent}
          />
        </Card>
      </section>

      <DayTimeline info={info.data} />

      <Text>
        Tax = (possible flow − actual flow) ÷ possible flow. A flow block is {info.data.flow_block_minutes} or more minutes
        of coding without a Slack message.
      </Text>
    </div>
  );
}
