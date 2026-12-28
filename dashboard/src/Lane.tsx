import type { Block } from "./api";

// Shared drawing of one developer's day.
export type Range = [start: number, end: number]; // minutes after midnight
const OFFICE_DAY: Range = [9 * 60, 19 * 60];
const scale = ([start, end]: Range) => ({
  left: (minute: number) => `${((minute - start) / (end - start)) * 100}%`,
  width: (minutes: number) => `${(minutes / (end - start)) * 100}%`,
});

export const clock = (minute: number) =>
  `${String(Math.floor(minute / 60) % 24).padStart(2, "0")}:${String(Math.floor(minute % 60)).padStart(2, "0")}`;
export const kind = (b: Block) => (b.is_flow ? "Flow block" : "Short focus");
export const ending = (b: Block) =>
  b.label ? `${b.label}, ${Math.round(b.lost_minutes)} min to return` : "Break or end of work";

export function LaneLegend({ className = "", lost }: { className?: string; lost: string }) {
  const legend = [
    ["bg-focus", "Flow block (90+ min)"],
    ["bg-focus-short", "Short focus"],
    ["bg-lost", lost],
  ];
  return (
    <div className={`flex flex-wrap gap-x-5 gap-y-1 ${className}`}>
      {legend.map(([color, label]) => (
        <span key={label} className="flex items-center gap-2 text-tremor-default text-tremor-content">
          <span className={`h-3 w-3 rounded-sm ${color}`} />
          {label}
        </span>
      ))}
    </div>
  );
}

/** `now` draws the current time. `lostSince` shows a message the developer has not recovered from yet. */
export function Lane(props: { blocks: Block[]; className?: string; now?: number; lostSince?: number; range?: Range }) {
  const { blocks, className = "", now, lostSince, range = OFFICE_DAY } = props;
  const { left, width } = scale(range);
  return (
    <div className={`relative rounded-tremor-small bg-tremor-background-muted ${className}`}>
      {blocks.map((b) => (
        <div key={b.start_minute}>
          <div
            title={`${kind(b)}: ${clock(b.start_minute)} to ${clock(b.end_minute)}, ${Math.round(b.minutes)} min`}
            className={`absolute inset-y-0 rounded-sm border-r-2 border-tremor-background hover:opacity-80 ${b.is_flow ? "bg-focus" : "bg-focus-short"}`}
            style={{ left: left(b.start_minute), width: width(b.minutes) }}
          />
          {b.lost_minutes > 0 && (
            <div
              title={ending(b)}
              className="absolute inset-y-[22%] rounded-sm border-r-2 border-tremor-background bg-lost hover:opacity-80"
              style={{ left: left(b.end_minute), width: width(b.lost_minutes) }}
            />
          )}
        </div>
      ))}
      {now !== undefined && lostSince !== undefined && now > lostSince && (
        <div
          title="Has not returned to coding yet"
          className="absolute inset-y-[22%] rounded-sm bg-lost"
          style={{ left: left(lostSince), width: width(now - lostSince) }}
        />
      )}
      {now !== undefined && (
        <div className="absolute -inset-y-1 w-px bg-tremor-content-emphasis" style={{ left: left(now) }} />
      )}
    </div>
  );
}

export function HourAxis({ range = OFFICE_DAY }: { range?: Range }) {
  const { left } = scale(range);
  const hours = (range[1] - range[0]) / 60;
  const step = hours > 14 ? 2 : 1;
  return (
    <div className="relative mt-1 h-5">
      {Array.from({ length: Math.floor(hours / step) + 1 }, (_, i) => range[0] + i * step * 60).map((m) => (
        <span
          key={m}
          className="absolute -translate-x-1/2 text-tremor-label tabular-nums text-tremor-content"
          style={{ left: left(m) }}
        >
          {clock(m)}
        </span>
      ))}
    </div>
  );
}
