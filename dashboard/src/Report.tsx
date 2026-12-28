import { BarChart, Card, Metric, Text, Title } from "@tremor/react";
import { useApi, type Day, type Focus, type Survey } from "./api";
import DayTimeline from "./DayTimeline";

const number = (v: number) => v.toLocaleString("en-IN");
const percent = (v: number) => `${Math.round(v)}%`;
const month = (day: string) =>
  new Date(`${day}T00:00:00`).toLocaleDateString("en-GB", { month: "short", year: "numeric" });

const KAVE = "https://www.kave.cc/datasets";
const KAGGLE = "https://www.kaggle.com/datasets/berkayalan/stack-overflow-annual-developer-survey-2024";

function Stat({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <Card className="p-5">
      <Text>{label}</Text>
      <Metric className="mt-1">{value}</Metric>
      <Text className="mt-1">{note}</Text>
    </Card>
  );
}

function Table({ head, rows }: { head: string[]; rows: (string | number)[][] }) {
  return (
    <div className="overflow-x-auto">
      <table className="mt-4 w-full text-left text-tremor-default">
        <thead className="text-tremor-content">
          <tr>
            {head.map((h, i) => (
              <th key={h} className={`py-2 font-medium ${i ? "pl-4 text-right" : ""}`}>{h}</th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-tremor-border">
          {rows.map((row) => (
            <tr key={row[0]}>
              {row.map((cell, i) => (
                <td key={head[i]} className={`py-2.5 ${i ? "pl-4 text-right tabular-nums" : ""}`}>{cell}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Source({ href, children }: { href: string; children: string }) {
  return <a className="font-medium text-tremor-brand hover:underline" href={href} target="_blank" rel="noreferrer">{children}</a>;
}

export default function Report() {
  const focus = useApi<Focus>("/api/focus");
  const survey = useApi<Survey>("/api/survey");
  const days = useApi<Day[]>("/api/days");

  const error = focus.error ?? survey.error ?? days.error;
  if (error) {
    return (
      <Card className="mx-auto max-w-xl">
        <Title>The report has no data to show</Title>
        <Text className="mt-2">{error}</Text>
        <Text className="mt-2">Then refresh this page.</Text>
      </Card>
    );
  }
  if (!focus.data || !survey.data || !days.data) return <Text>Loading…</Text>;

  const f = focus.data.summary;
  const s = survey.data.summary;
  const searching = survey.data.searching;

  return (
    <div className="space-y-6">
      <Card className="p-6 sm:p-8">
        <h2 className="max-w-3xl text-2xl font-semibold leading-snug sm:text-3xl">
          Only {f.flow_blocks} of {number(f.blocks)} focus blocks reached 90 minutes. Half ended within {Math.round(f.median_minutes)}.
        </h2>
        <p className="mt-3 max-w-3xl text-tremor-content">
          {f.long_periods} work periods were long enough for deep flow, but only {f.periods_with_flow} had it.
          In the others, pauses of 5 to 45 minutes cut the work into pieces.
        </p>
        <p className="mt-3 max-w-3xl text-tremor-default text-tremor-content">
          Real activity of {f.developers} anonymous Visual Studio users, {month(f.first_day)} to {month(f.last_day)}.
          Source: <Source href={KAVE}>KaVE, TU Darmstadt</Source>. A small sample, so it does not describe all developers.
        </p>
      </Card>

      <section className="grid grid-cols-2 gap-4 lg:grid-cols-4" aria-label="Key numbers">
        <Stat label="Focus time recorded" value={`${Math.round(f.hours)} h`} note={`${f.days} developer days`} />
        <Stat label="Typical focus block" value={`${Math.round(f.median_minutes)} min`} note={`Longest: ${f.longest_minutes} min`} />
        <Stat label="Pauses" value={number(f.pauses)} note="5 to 45 min, then back to work" />
        <Stat label="Switches to other apps" value={number(f.switches)} note={`Typically ${f.switch_seconds} sec, ${f.switch_developers} developers`} />
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <Card>
          <Title>How long focus lasts</Title>
          <Text>Number of focus blocks by length in minutes</Text>
          <BarChart
            className="mt-4 h-60" data={focus.data.lengths.map((l) => ({ label: l.label, "Focus blocks": l.blocks }))}
            index="label" categories={["Focus blocks"]} colors={["focus"]} showLegend={false} yAxisWidth={36}
            barCategoryGap="28%" valueFormatter={number}
          />
        </Card>
        <Card>
          <Title>What happened just before a pause</Title>
          <Text>In the last 2 minutes. This shows what came first, not what caused it.</Text>
          <BarChart
            className="mt-4 h-60" data={focus.data.reasons.map((r) => ({ label: r.label, Pauses: r.pauses }))}
            index="label" categories={["Pauses"]} colors={["focus"]} layout="vertical" showLegend={false} yAxisWidth={150}
            barCategoryGap="28%" valueFormatter={number}
          />
        </Card>
      </section>

      <DayTimeline days={days.data} />

      <Card className="p-6 sm:p-8">
        <h2 className="max-w-3xl text-2xl font-semibold leading-snug">
          {percent(s.disrupted_percent)} of developers say waiting for answers interrupts their work.
        </h2>
        <p className="mt-3 max-w-3xl text-tremor-default text-tremor-content">
          {number(s.developers)} professional developers who answered this question. Source:{" "}
          <Source href={KAGGLE}>Stack Overflow Developer Survey 2024, on Kaggle</Source>. These are different people from the ones above.
        </p>
      </Card>

      <section className="grid gap-6 lg:grid-cols-2">
        <Card>
          <Title>More searching, more interruption</Title>
          <Text>Share who feel interrupted, by minutes per day spent searching for answers</Text>
          <BarChart
            className="mt-4 h-60"
            data={searching.map((r) => ({
              label: r.answer.replace(" minutes a day", "").replace("Less than", "Under"),
              "Feel interrupted": r.disrupted_percent,
            }))}
            index="label" categories={["Feel interrupted"]} colors={["focus"]} showLegend={false} yAxisWidth={44}
            barCategoryGap="28%" minValue={0} maxValue={100} valueFormatter={percent}
          />
        </Card>
        <Card>
          <Title>What frustrates developers at work</Title>
          <Text>Share who chose each problem. Several answers were allowed.</Text>
          <BarChart
            className="mt-4 h-60" data={survey.data.frustrations.map((r) => ({ label: r.item, "Chose this": r.percent }))}
            index="label" categories={["Chose this"]} colors={["focus"]} layout="vertical" showLegend={false} yAxisWidth={190}
            barCategoryGap="28%" valueFormatter={percent}
          />
        </Card>
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <Card>
          <Title>Does the rule change the answer?</Title>
          <Text>A focus block ends after a 5 minute pause. Longer limits give more flow, but it stays uncommon.</Text>
          <Table
            head={["Pause limit", "Blocks", "Typical", "60+ min", "90+ min"]}
            rows={focus.data.rules.map((r) => [
              `${r.pause_minutes} min`, number(r.blocks), `${Math.round(r.median_minutes)} min`, r.over_60, r.over_90,
            ])}
          />
        </Card>
        <Card>
          <Title>How the data was cleaned</Title>
          <Text>Visual Studio fires many commands by itself. Counting them would invent focus time.</Text>
          <Table head={["Step", "Events"]} rows={focus.data.quality.map((q) => [q.step, number(q.events)])} />
        </Card>
      </section>
    </div>
  );
}
