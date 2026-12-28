import { Card, Select, SelectItem, Text, Title } from "@tremor/react";
import { useState } from "react";
import { useApi, type Info, type Timeline } from "./api";
import { clock, ending, HourAxis, kind, Lane, LaneLegend } from "./Lane";

const longDate = (day: string) =>
  new Date(`${day}T00:00:00`).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" });

export default function DayTimeline({ info }: { info: Info }) {
  const [developer, setDeveloper] = useState(info.developers[0].name);
  const [day, setDay] = useState(info.days[info.days.length - 1]);
  const { data, error } = useApi<Timeline>(
    `/api/timeline?developer=${encodeURIComponent(developer)}&day=${encodeURIComponent(day)}`,
  );

  return (
    <Card>
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <Title>One developer's day</Title>
          <Text>An example of how messages cut the day into pieces. Not for judging people.</Text>
        </div>
        <div className="flex flex-wrap gap-3">
          <Select className="w-44" value={developer} onValueChange={setDeveloper} enableClear={false} aria-label="Developer">
            {info.developers.map((d) => (
              <SelectItem key={d.name} value={d.name}>{`${d.name} (${d.team})`}</SelectItem>
            ))}
          </Select>
          <Select className="w-40" value={day} onValueChange={setDay} enableClear={false} aria-label="Day">
            {[...info.days].reverse().map((d) => (
              <SelectItem key={d} value={d}>{longDate(d)}</SelectItem>
            ))}
          </Select>
        </div>
      </div>

      {error && <Text className="mt-6">{error}</Text>}
      {data && (
        <>
          <LaneLegend className="mt-6" />
          <div className="mt-3 overflow-x-auto pb-1">
            <div className="min-w-[640px] px-5">
              <Lane blocks={data.blocks} className="h-14" />
              <HourAxis />
            </div>
          </div>

          <details className="mt-4">
            <summary className="cursor-pointer text-tremor-default font-medium text-tremor-brand">Show as a table</summary>
            <div className="overflow-x-auto">
              <table className="mt-3 w-full text-left text-tremor-default">
                <thead className="text-tremor-content">
                  <tr>
                    {["Time", "Length", "Type", "What ended it"].map((h) => (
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
