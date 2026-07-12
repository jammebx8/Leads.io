"use client";

import { Loader2 } from "lucide-react";
import { ProgressEvent } from "@/types/lead";

interface SearchProgressProps {
  events: ProgressEvent[];
  percent: number;
  active: boolean;
}

export default function SearchProgress({ events, percent, active }: SearchProgressProps) {
  if (!active && events.length === 0) return null;

  return (
    <div className="card space-y-3 p-4">
      <div className="flex items-center justify-between text-sm">
        <div className="flex items-center gap-2 text-primaryText">
          {active && <Loader2 className="h-4 w-4 animate-spin text-accent" />}
          <span className="font-medium">
            {active ? "Generating leads..." : "Last search"}
          </span>
        </div>
        <span className="text-secondaryText">{percent}%</span>
      </div>

      <div className="h-2 w-full overflow-hidden rounded-full bg-panel">
        <div
          className="h-full rounded-full bg-accent transition-all duration-300"
          style={{ width: `${percent}%` }}
        />
      </div>

      <div className="max-h-32 overflow-y-auto rounded-lg bg-panel p-3 font-mono text-xs text-secondaryText">
        {events.slice(-30).map((e, i) => (
          <div key={i} className="py-0.5">
            <span className="text-accent">[{e.stage}]</span> {e.message}
          </div>
        ))}
      </div>
    </div>
  );
}
