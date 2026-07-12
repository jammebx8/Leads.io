"use client";

import { SlidersHorizontal } from "lucide-react";
import { SearchFilters } from "@/types/lead";

const NICHES = [
  "Finance", "Business", "Gaming", "Education", "Coding", "Fitness",
  "Travel", "Cooking", "Podcast", "Lifestyle", "Technology",
  "Automotive", "Entertainment",
];

interface FilterSidebarProps {
  filters: SearchFilters;
  onChange: (filters: SearchFilters) => void;
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="space-y-1.5">
      <label className="text-xs font-medium uppercase tracking-wide text-secondaryText">
        {label}
      </label>
      {children}
    </div>
  );
}

const inputClasses =
  "w-full rounded-lg border border-border bg-panel px-3 py-2 text-sm text-primaryText focus:border-accent focus:outline-none";

export default function FilterSidebar({ filters, onChange }: FilterSidebarProps) {
  const update = (patch: Partial<SearchFilters>) => onChange({ ...filters, ...patch });

  return (
    <aside className="flex w-72 shrink-0 flex-col gap-5 overflow-y-auto border-r border-border bg-card p-5">
      <div className="flex items-center gap-2 text-sm font-semibold text-primaryText">
        <SlidersHorizontal className="h-4 w-4 text-accent" />
        Filters
      </div>

      <Field label="Niche">
        <select
          className={inputClasses}
          value={filters.niche}
          onChange={(e) => update({ niche: e.target.value })}
        >
          {NICHES.map((n) => (
            <option key={n} value={n}>{n}</option>
          ))}
        </select>
      </Field>

      <Field label="Subscribers">
        <div className="flex items-center gap-2">
          <input
            type="number"
            className={inputClasses}
            value={filters.min_subscribers}
            onChange={(e) => update({ min_subscribers: Number(e.target.value) })}
            placeholder="Min"
          />
          <span className="text-secondaryText">–</span>
          <input
            type="number"
            className={inputClasses}
            value={filters.max_subscribers}
            onChange={(e) => update({ max_subscribers: Number(e.target.value) })}
            placeholder="Max"
          />
        </div>
      </Field>

      <Field label="Minimum Average Views">
        <input
          type="number"
          className={inputClasses}
          value={filters.min_average_views}
          onChange={(e) => update({ min_average_views: Number(e.target.value) })}
        />
      </Field>

      <Field label="Upload Frequency (per week)">
        <input
          type="number"
          step="0.5"
          className={inputClasses}
          value={filters.min_uploads_per_week}
          onChange={(e) => update({ min_uploads_per_week: Number(e.target.value) })}
        />
      </Field>

      <Field label="Country">
        <input
          type="text"
          className={inputClasses}
          placeholder="e.g. US, IN, GB"
          value={filters.country || ""}
          onChange={(e) => update({ country: e.target.value })}
        />
      </Field>

      <Field label="Language">
        <input
          type="text"
          className={inputClasses}
          placeholder="e.g. English"
          value={filters.language || ""}
          onChange={(e) => update({ language: e.target.value })}
        />
      </Field>

      <Field label="Maximum Leads">
        <input
          type="number"
          className={inputClasses}
          value={filters.max_leads}
          onChange={(e) => update({ max_leads: Number(e.target.value) })}
        />
      </Field>
    </aside>
  );
}
