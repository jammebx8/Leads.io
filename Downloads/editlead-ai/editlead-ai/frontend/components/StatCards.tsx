"use client";

import { Users, TrendingUp, Eye, Target, ListChecks } from "lucide-react";
import { Lead } from "@/types/lead";
import { formatNumber } from "@/lib/utils";

interface StatCardsProps {
  leads: Lead[];
  total: number;
}

function StatCard({
  icon: Icon,
  label,
  value,
}: {
  icon: React.ElementType;
  label: string;
  value: string;
}) {
  return (
    <div className="card flex items-center gap-3 p-4">
      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-accent/15">
        <Icon className="h-5 w-5 text-accent" />
      </div>
      <div>
        <div className="text-xs text-secondaryText">{label}</div>
        <div className="text-lg font-semibold text-primaryText">{value}</div>
      </div>
    </div>
  );
}

export default function StatCards({ leads, total }: StatCardsProps) {
  const avgScore = leads.length
    ? leads.reduce((sum, l) => sum + l.score, 0) / leads.length
    : 0;
  const avgSubs = leads.length
    ? leads.reduce((sum, l) => sum + l.subscriber_count, 0) / leads.length
    : 0;
  const avgViews = leads.length
    ? leads.reduce((sum, l) => sum + l.average_views, 0) / leads.length
    : 0;

  return (
    <div className="grid grid-cols-2 gap-3 md:grid-cols-5">
      <StatCard icon={ListChecks} label="Total Leads" value={String(total)} />
      <StatCard icon={Target} label="Average Score" value={avgScore.toFixed(0)} />
      <StatCard icon={TrendingUp} label="Channels Found" value={String(leads.length)} />
      <StatCard icon={Users} label="Average Subscribers" value={formatNumber(avgSubs)} />
      <StatCard icon={Eye} label="Average Views" value={formatNumber(avgViews)} />
    </div>
  );
}
