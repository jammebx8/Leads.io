"use client";

import { Clapperboard, Download, Search, Settings, Sparkles } from "lucide-react";

interface NavbarProps {
  searchValue: string;
  onSearchChange: (value: string) => void;
  onGenerateLeads: () => void;
  onExport: () => void;
  generating: boolean;
}

export default function Navbar({
  searchValue,
  onSearchChange,
  onGenerateLeads,
  onExport,
  generating,
}: NavbarProps) {
  return (
    <header className="flex items-center gap-4 border-b border-border bg-card px-6 py-3">
      <div className="flex items-center gap-2 shrink-0">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-accent/15">
          <Clapperboard className="h-5 w-5 text-accent" />
        </div>
        <span className="text-lg font-semibold tracking-tight">EditLead AI</span>
      </div>

      <div className="relative flex-1 max-w-md">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-secondaryText" />
        <input
          value={searchValue}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="Search leads by channel name..."
          className="w-full rounded-lg border border-border bg-panel py-2 pl-9 pr-3 text-sm text-primaryText placeholder:text-secondaryText focus:border-accent focus:outline-none"
        />
      </div>

      <div className="ml-auto flex items-center gap-2">
        <button
          onClick={onGenerateLeads}
          disabled={generating}
          className="flex items-center gap-2 rounded-lg bg-accent px-4 py-2 text-sm font-medium text-[#0A0A0A] transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
        >
          <Sparkles className="h-4 w-4" />
          {generating ? "Generating..." : "Generate Leads"}
        </button>

        <button
          onClick={onExport}
          className="flex items-center gap-2 rounded-lg border border-border bg-panel px-4 py-2 text-sm font-medium text-primaryText transition hover:bg-hover"
        >
          <Download className="h-4 w-4" />
          Export
        </button>

        <button className="rounded-lg border border-border bg-panel p-2 text-secondaryText transition hover:bg-hover hover:text-primaryText">
          <Settings className="h-4 w-4" />
        </button>
      </div>
    </header>
  );
}
