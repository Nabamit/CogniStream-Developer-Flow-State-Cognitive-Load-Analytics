import { Card, Select, SelectItem, Text, Title } from "@tremor/react";
import { useState } from "react";
import { useApi, type Day, type Timeline } from "./api";
import { clock, ending, HourAxis, kind, Lane, LaneLegend, type Range } from "./Lane";

const longDate = (day: string) =>
  new Date(`${day}T00:00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" });

export default function DayTimeline({ days }: { days: Day[] }) {
  // The first entry is the day with the longest focus block
  const [developer, setDeveloper] = useState(days[0].developer);
  const [day, setDay] = useState(days[0].day);
  const { data, error } = useApi<Timeline>(
    `/api/timeline?developer=${encodeURIComponent(developer)}&day=${encodeURIComponent(day)}`,
  );

  const developers = [...new Set(days.map((d) => d.developer))].sort();
  const own = days.filter((d) => d.developer === developer).sort((a, b) => a.day.localeCompare(b.day));
  const choose = (name: string) => {
    setDeveloper(name);
    setDay(days.find((d) => d.developer === name)!.day);
  };

  // People worked at any hour, so fit the axis to the day
  let range: Range = [540, 1140];
  if (data) {
    const start = Math.floor(data.blocks[0].start_minute / 60) * 60;
    const end = Math.ceil(Math.max(...data.blocks.map((b) => b.end_minute + b.lost_minutes)) / 60) * 60;
    range = [start, Math.max(end, start + 240)];
  }

  return (
    <Card>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <Title>One real day</Title>
          <Text>Anonymous developer, times on their own clock. Days with 30 or more minutes of work.</Text>
        </div>
        <div className="flex flex-wrap gap-3">
          <Select className="w-44" value={developer} onValueChange={choose} enableClear={false} aria-label="Developer">
            {developers.map((d) => <SelectItem key={d} value={d}>{d}</SelectItem>)}
          </Select>
          <Select className="w-44" value={day} onValueChange={setDay} enableClear={false} aria-label="Day">
            {own.map((d) => <SelectItem key={d.day} value={d.day}>{longDate(d.day)}</SelectItem>)}
          </Select>
        </div>
      </div>

      {error && <Text className="mt-6">{error}</Text>}
      {data && (
        <>
          <LaneLegend className="mt-6" lost="Pause of 5 to 45 min" />
          <div className="mt-3 overflow-x-auto pb-1">
            <div className="min-w-[640px] px-5">
              <Lane blocks={data.blocks} className="h-14" range={range} />
              <HourAxis range={range} />
            </div>
          </div>
          <details className="mt-4">
            <summary className="cursor-pointer text-tremor-default font-medium text-tremor-brand">Show as a table</summary>
            <div className="overflow-x-auto">
              <table className="mt-3 w-full text-left text-tremor-default">
                <thead className="text-tremor-content">
                  <tr>
                    {["Time", "Length", "Type", "Just before it stopped"].map((h) => (
                      <th key={h} className="whitespace-nowrap py-2 pr-4 font-medium">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-tremor-border">
                  {data.blocks.map((b) => (
                    <tr key={b.start_minute}>
                      <td className="whitespace-nowrap py-2 pr-4 tabular-nums">{clock(b.start_minute)} to {clock(b.end_minute)}</td>
                      <td className="whitespace-nowrap py-2 pr-4 tabular-nums">{Math.round(b.minutes)} min</td>
                      <td className="whitespace-nowrap py-2 pr-4">{kind(b)}</td>
                      <td className="py-2 pr-4">{ending(b)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        </>
      )}
    </Card>
  );
}
