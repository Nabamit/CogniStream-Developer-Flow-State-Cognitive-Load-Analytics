import { useEffect, useState } from "react";

export type Team = "all" | "Team A" | "Team B";

export interface Info {
  first_day: string;
  last_day: string;
  days: string[];
  flow_block_minutes: number;
  developers: { name: string; team: string }[];
}
export interface Summary {
  team: string;
  commits: number;
  coding_hours: number;
  messages: number;
  flow_blocks: number;
  interruptions: number;
  recovery_hours: number;
  possible_flow_hours: number;
  actual_flow_hours: number;
  tax_percent: number;
}
export interface Cause {
  cause: string;
  label: string;
  interruptions: number;
  lost_hours: number;
  average_minutes: number;
  regained_flow_hours: number;
  tax_without_percent: number;
}
export interface Interruptions {
  causes: Cause[];
  hours: { hour: number; interruptions: number }[];
}
export interface TrendWeek {
  week: string;
  "Team A": number | null;
  "Team B": number | null;
}
export interface Block {
  start_minute: number;
  end_minute: number;
  minutes: number;
  is_flow: boolean;
  ended_by: string;
  label: string | null;
  lost_minutes: number;
}
export interface Timeline {
  developer: string;
  team: string;
  day: string;
  blocks: Block[];
}

/** Load JSON from the backend. The old data stays visible until the new data arrives. */
export function useApi<T>(url: string | null) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!url) return;
    const request = new AbortController();
    fetch(url, { signal: request.signal })
      .then(async (response) => {
        if (response.ok) return response.json();
        const body = await response.json().catch(() => null);
        throw new Error(
          typeof body?.detail === "string" ? body.detail : "The backend is not answering. Run: python -m cognistream.api",
        );
      })
      .then((json) => {
        setData(json);
        setError(null);
      })
      .catch((e: Error) => {
        if (e.name !== "AbortError") {
          setError(e.name === "TypeError" ? "The backend is not running. Run: python -m cognistream.api" : e.message);
        }
      });
    return () => request.abort();
  }, [url]);

  return { data, error };
}

export interface LiveSnapshot {
  day: number;
  minute: number;
  paused: boolean;
  event_count: number;
  teams: {
    team: "Team A" | "Team B";
    coding_now: number;
    developers: number;
    flow_blocks: number;
    interruptions: number;
    tax_percent: number | null;
  }[];
  developers: {
    name: string;
    team: string;
    state: "coding" | "interrupted" | "break";
    detail: string;
    blocks: Block[];
  }[];
  feed: { id: number; minute: number; source: string; developer: string; team: string; text: string; broke_focus: boolean }[];
  history: { minute: number; "Team A": number; "Team B": number }[];
}

/** Listen to the backend, which pushes a new snapshot every second. */
export function useLiveStream() {
  const [data, setData] = useState<LiveSnapshot | null>(null);
  const [connected, setConnected] = useState(true);

  useEffect(() => {
    const stream = new EventSource("/api/live/stream");
    stream.onmessage = (message) => {
      setData(JSON.parse(message.data));
      setConnected(true);
    };
    stream.onerror = () => setConnected(false); // the browser reconnects by itself
    return () => stream.close();
  }, []);

  return { data, connected };
}
