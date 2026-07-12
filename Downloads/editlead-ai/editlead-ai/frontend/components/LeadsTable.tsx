"use client";

import Image from "next/image";
import {
  Bookmark, BookmarkCheck, Copy, ExternalLink, Instagram, Trash2,
} from "lucide-react";
import { Lead } from "@/types/lead";
import { cn, formatNumber, formatRelativeDate, scoreColor } from "@/lib/utils";

interface LeadsTableProps {
  leads: Lead[];
  loading: boolean;
  onRowClick: (lead: Lead) => void;
  onBookmark: (lead: Lead) => void;
  onDelete: (lead: Lead) => void;
}

function copyText(text: string) {
  navigator.clipboard.writeText(text).catch(() => {});
}

export default function LeadsTable({
  leads, loading, onRowClick, onBookmark, onDelete,
}: LeadsTableProps) {
  if (loading) {
    return (
      <div className="card flex items-center justify-center p-16 text-secondaryText">
        Loading leads...
      </div>
    );
  }

  if (leads.length === 0) {
    return (
      <div className="card flex flex-col items-center justify-center gap-2 p-16 text-center">
        <p className="text-primaryText">No leads yet</p>
        <p className="text-sm text-secondaryText">
          Set your filters and click &ldquo;Generate Leads&rdquo; to start discovering creators.
        </p>
      </div>
    );
  }

  return (
    <div className="card overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border text-left text-xs uppercase tracking-wide text-secondaryText">
              <th className="px-4 py-3 font-medium">Channel</th>
              <th className="px-4 py-3 font-medium">Score</th>
              <th className="px-4 py-3 font-medium">Subscribers</th>
              <th className="px-4 py-3 font-medium">Avg Views</th>
              <th className="px-4 py-3 font-medium">Upload Freq</th>
              <th className="px-4 py-3 font-medium">Latest Upload</th>
              <th className="px-4 py-3 font-medium">Contact</th>
              <th className="px-4 py-3 font-medium text-right">Actions</th>
            </tr>
          </thead>
          <tbody>
            {leads.map((lead) => (
              <tr
                key={lead.id}
                onClick={() => onRowClick(lead)}
                className="cursor-pointer border-b border-border/60 transition hover:bg-hover"
              >
                <td className="px-4 py-3">
                  <div className="flex items-center gap-3">
                    {lead.profile_image ? (
                      <Image
                        src={lead.profile_image}
                        alt={lead.channel_name}
                        width={32}
                        height={32}
                        className="rounded-full border border-border"
                      />
                    ) : (
                      <div className="h-8 w-8 rounded-full bg-panel" />
                    )}
                    <div className="min-w-0">
                      <div className="truncate font-medium text-primaryText">{lead.channel_name}</div>
                      <div className="truncate text-xs text-secondaryText">{lead.niche || "—"}</div>
                    </div>
                  </div>
                </td>
                <td className={cn("px-4 py-3 font-semibold", scoreColor(lead.score))}>
                  {lead.score.toFixed(0)}
                </td>
                <td className="px-4 py-3 text-primaryText">{formatNumber(lead.subscriber_count)}</td>
                <td className="px-4 py-3 text-primaryText">{formatNumber(lead.average_views)}</td>
                <td className="px-4 py-3 text-primaryText">{lead.upload_frequency_per_week.toFixed(1)}/wk</td>
                <td className="px-4 py-3 text-secondaryText">{formatRelativeDate(lead.last_upload)}</td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    {lead.business_email && (
                      <span className="rounded bg-success/15 px-2 py-0.5 text-xs text-success">Email</span>
                    )}
                    {lead.instagram && <Instagram className="h-3.5 w-3.5 text-secondaryText" />}
                  </div>
                </td>
                <td className="px-4 py-3">
                  <div
                    className="flex items-center justify-end gap-1"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <a
                      href={lead.channel_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="rounded p-1.5 text-secondaryText hover:bg-panel hover:text-accent"
                      title="Open Channel"
                    >
                      <ExternalLink className="h-4 w-4" />
                    </a>
                    {lead.business_email && (
                      <button
                        onClick={() => copyText(lead.business_email!)}
                        className="rounded p-1.5 text-secondaryText hover:bg-panel hover:text-accent"
                        title="Copy Email"
                      >
                        <Copy className="h-4 w-4" />
                      </button>
                    )}
                    <button
                      onClick={() => onBookmark(lead)}
                      className="rounded p-1.5 text-secondaryText hover:bg-panel hover:text-accent"
                      title="Bookmark"
                    >
                      {lead.bookmarked ? (
                        <BookmarkCheck className="h-4 w-4 text-accent" />
                      ) : (
                        <Bookmark className="h-4 w-4" />
                      )}
                    </button>
                    <button
                      onClick={() => onDelete(lead)}
                      className="rounded p-1.5 text-secondaryText hover:bg-panel hover:text-error"
                      title="Delete"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
