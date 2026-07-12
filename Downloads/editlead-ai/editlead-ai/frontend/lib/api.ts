import { Lead, LeadListResponse, ProgressEvent, SearchFilters } from "@/types/lead";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function fetchLeads(params: {
  niche?: string;
  min_score?: number;
  search?: string;
  sort_by?: string;
  sort_desc?: boolean;
  page?: number;
  page_size?: number;
}): Promise<LeadListResponse> {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      query.set(key, String(value));
    }
  });

  const res = await fetch(`${API_BASE}/api/leads?${query.toString()}`, {
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`Failed to fetch leads: ${res.status}`);
  return res.json();
}

export async function fetchLeadDetail(id: string): Promise<Lead> {
  const res = await fetch(`${API_BASE}/api/leads/${id}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`Failed to fetch lead: ${res.status}`);
  return res.json();
}

export async function deleteLead(id: string): Promise<void> {
  const res = await fetch(`${API_BASE}/api/leads/${id}`, { method: "DELETE" });
  if (!res.ok) throw new Error(`Failed to delete lead: ${res.status}`);
}

export async function toggleBookmark(id: string): Promise<Lead> {
  const res = await fetch(`${API_BASE}/api/leads/${id}/bookmark`, { method: "POST" });
  if (!res.ok) throw new Error(`Failed to bookmark lead: ${res.status}`);
  return res.json();
}

export function exportUrl(kind: "csv" | "excel" | "google-sheets-csv"): string {
  return `${API_BASE}/api/export/${kind}`;
}

/**
 * Streams live progress events from POST /api/search (text/event-stream).
 * Calls `onEvent` for every progress update as it arrives.
 */
export async function runSearch(
  filters: SearchFilters,
  onEvent: (event: ProgressEvent) => void,
  signal?: AbortSignal
): Promise<void> {
  const res = await fetch(`${API_BASE}/api/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(filters),
    signal,
  });

  if (!res.ok || !res.body) {
    throw new Error(`Search request failed: ${res.status}`);
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";

    for (const part of parts) {
      const line = part.trim();
      if (line.startsWith("data:")) {
        const jsonStr = line.slice(5).trim();
        try {
          const event: ProgressEvent = JSON.parse(jsonStr);
          onEvent(event);
        } catch {
          // ignore malformed chunk
        }
      }
    }
  }
}
