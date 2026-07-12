"use client";

import { useEffect, useState, useCallback } from "react";
import Navbar from "@/components/Navbar";
import FilterSidebar from "@/components/FilterSidebar";
import StatCards from "@/components/StatCards";
import SearchProgress from "@/components/SearchProgress";
import LeadsTable from "@/components/LeadsTable";
import LeadDetailDrawer from "@/components/LeadDetailDrawer";
import Pagination from "@/components/Pagination";
import ExportMenu from "@/components/ExportMenu";
import { deleteLead, fetchLeads, runSearch, toggleBookmark } from "@/lib/api";
import { Lead, ProgressEvent, SearchFilters } from "@/types/lead";

const DEFAULT_FILTERS: SearchFilters = {
  niche: "Finance",
  min_subscribers: 10_000,
  max_subscribers: 500_000,
  min_average_views: 5_000,
  min_uploads_per_week: 1,
  country: "",
  language: "",
  max_leads: 25,
};

export default function DashboardPage() {
  const [filters, setFilters] = useState<SearchFilters>(DEFAULT_FILTERS);
  const [leads, setLeads] = useState<Lead[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(25);
  const [loading, setLoading] = useState(false);
  const [searchValue, setSearchValue] = useState("");
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null);
  const [exportOpen, setExportOpen] = useState(false);

  const [generating, setGenerating] = useState(false);
  const [progressEvents, setProgressEvents] = useState<ProgressEvent[]>([]);
  const [progressPercent, setProgressPercent] = useState(0);

  const loadLeads = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetchLeads({
        search: searchValue || undefined,
        page,
        page_size: pageSize,
      });
      setLeads(res.items);
      setTotal(res.total);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [searchValue, page, pageSize]);

  useEffect(() => {
    loadLeads();
  }, [loadLeads]);

  const handleGenerateLeads = async () => {
    setGenerating(true);
    setProgressEvents([]);
    setProgressPercent(0);
    try {
      await runSearch(filters, (event) => {
        setProgressEvents((prev) => [...prev, event]);
        setProgressPercent(event.percent);
        if (event.stage === "completed" || event.leads_found > 0) {
          loadLeads();
        }
      });
    } catch (err) {
      console.error(err);
    } finally {
      setGenerating(false);
      loadLeads();
    }
  };

  const handleBookmark = async (lead: Lead) => {
    const updated = await toggleBookmark(lead.id);
    setLeads((prev) => prev.map((l) => (l.id === updated.id ? updated : l)));
  };

  const handleDelete = async (lead: Lead) => {
    await deleteLead(lead.id);
    setLeads((prev) => prev.filter((l) => l.id !== lead.id));
    setTotal((prev) => prev - 1);
  };

  return (
    <div className="flex h-screen flex-col">
      <div className="relative">
        <Navbar
          searchValue={searchValue}
          onSearchChange={(v) => {
            setSearchValue(v);
            setPage(1);
          }}
          onGenerateLeads={handleGenerateLeads}
          onExport={() => setExportOpen((o) => !o)}
          generating={generating}
        />
        <ExportMenu open={exportOpen} onClose={() => setExportOpen(false)} />
      </div>

      <div className="flex flex-1 overflow-hidden">
        <FilterSidebar filters={filters} onChange={setFilters} />

        <main className="flex-1 overflow-y-auto p-6 space-y-5">
          <StatCards leads={leads} total={total} />

          <SearchProgress
            events={progressEvents}
            percent={progressPercent}
            active={generating}
          />

          <LeadsTable
            leads={leads}
            loading={loading}
            onRowClick={setSelectedLead}
            onBookmark={handleBookmark}
            onDelete={handleDelete}
          />

          <Pagination page={page} pageSize={pageSize} total={total} onPageChange={setPage} />
        </main>
      </div>

      <LeadDetailDrawer lead={selectedLead} onClose={() => setSelectedLead(null)} />
    </div>
  );
}
