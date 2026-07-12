"use client";

import Image from "next/image";
import {
  ExternalLink, Globe, Instagram, Linkedin, Mail, MessageCircle, X,
} from "lucide-react";
import { Lead } from "@/types/lead";
import { cn, formatNumber, formatRelativeDate, scoreColor } from "@/lib/utils";

interface LeadDetailDrawerProps {
  lead: Lead | null;
  onClose: () => void;
}

function ContactLink({
  icon: Icon,
  label,
  value,
}: {
  icon: React.ElementType;
  label: string;
  value?: string | null;
}) {
  if (!value) return null;
  const href = value.startsWith("http") || value.includes("@") && label === "Email"
    ? (label === "Email" ? `mailto:${value}` : value)
    : `https://${value}`;
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="flex items-center gap-2 rounded-lg border border-border bg-panel px-3 py-2 text-sm text-primaryText hover:bg-hover"
    >
      <Icon className="h-4 w-4 text-accent" />
      <span className="truncate">{value}</span>
    </a>
  );
}

function StatBlock({ label, value }: { label: string; value: string }) {
  return (
    <div className="panel p-3">
      <div className="text-xs text-secondaryText">{label}</div>
      <div className="text-base font-semibold text-primaryText">{value}</div>
    </div>
  );
}

export default function LeadDetailDrawer({ lead, onClose }: LeadDetailDrawerProps) {
  if (!lead) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/50" onClick={onClose}>
      <div
        className="h-full w-full max-w-lg overflow-y-auto bg-card border-l border-border"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Banner */}
        <div className="relative h-32 w-full bg-panel">
          {lead.banner_image && (
            <Image src={lead.banner_image} alt="" fill className="object-cover" />
          )}
          <button
            onClick={onClose}
            className="absolute right-3 top-3 rounded-full bg-black/50 p-1.5 text-white hover:bg-black/70"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="-mt-8 flex items-end gap-3 px-5">
          {lead.profile_image ? (
            <Image
              src={lead.profile_image}
              alt={lead.channel_name}
              width={64}
              height={64}
              className="rounded-full border-4 border-card"
            />
          ) : (
            <div className="h-16 w-16 rounded-full border-4 border-card bg-panel" />
          )}
        </div>

        <div className="px-5 pt-3">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-primaryText">{lead.channel_name}</h2>
            <a
              href={lead.channel_url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-sm text-accent hover:underline"
            >
              Open Channel <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>
          <p className="mt-1 text-sm text-secondaryText">
            {lead.niche} {lead.country ? `· ${lead.country}` : ""}
          </p>

          {lead.description && (
            <p className="mt-3 line-clamp-4 text-sm text-secondaryText">{lead.description}</p>
          )}

          {/* Opportunity Score */}
          <div className="mt-4 panel p-4">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium text-primaryText">Opportunity Score</span>
              <span className={cn("text-2xl font-bold", scoreColor(lead.score))}>
                {lead.score.toFixed(0)}
              </span>
            </div>
            {lead.score_reasons && lead.score_reasons.length > 0 && (
              <ul className="mt-2 space-y-1 text-xs text-secondaryText">
                {lead.score_reasons.map((reason, i) => (
                  <li key={i}>• {reason}</li>
                ))}
              </ul>
            )}
          </div>

          {/* Statistics */}
          <div className="mt-4">
            <h3 className="mb-2 text-sm font-semibold text-primaryText">Statistics</h3>
            <div className="grid grid-cols-2 gap-2">
              <StatBlock label="Subscribers" value={formatNumber(lead.subscriber_count)} />
              <StatBlock label="Total Views" value={formatNumber(lead.total_views)} />
              <StatBlock label="Video Count" value={String(lead.video_count)} />
              <StatBlock label="Avg Views" value={formatNumber(lead.average_views)} />
              <StatBlock label="Avg Likes" value={formatNumber(lead.average_likes)} />
              <StatBlock label="Avg Comments" value={formatNumber(lead.average_comments)} />
            </div>
          </div>

          {/* Growth Summary */}
          <div className="mt-4">
            <h3 className="mb-2 text-sm font-semibold text-primaryText">Growth Summary</h3>
            <div className="grid grid-cols-2 gap-2">
              <StatBlock label="Upload Frequency" value={`${lead.upload_frequency_per_week.toFixed(1)}/wk`} />
              <StatBlock label="Consistency" value={`${lead.consistency_score.toFixed(0)}%`} />
              <StatBlock label="Videos / Month" value={lead.videos_per_month.toFixed(1)} />
              <StatBlock label="Last Upload" value={formatRelativeDate(lead.last_upload)} />
            </div>
          </div>

          {/* Contact Information */}
          <div className="mt-4 mb-8">
            <h3 className="mb-2 text-sm font-semibold text-primaryText">Contact Information</h3>
            <div className="flex flex-col gap-2">
              <ContactLink icon={Mail} label="Email" value={lead.business_email} />
              <ContactLink icon={Instagram} label="Instagram" value={lead.instagram} />
              <ContactLink icon={Globe} label="Website" value={lead.website} />
              <ContactLink icon={Linkedin} label="LinkedIn" value={lead.linkedin} />
              <ContactLink icon={MessageCircle} label="Discord" value={lead.discord} />
              {!lead.business_email && !lead.instagram && !lead.website && !lead.linkedin && !lead.discord && (
                <p className="text-sm text-secondaryText">No public contact info found.</p>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
