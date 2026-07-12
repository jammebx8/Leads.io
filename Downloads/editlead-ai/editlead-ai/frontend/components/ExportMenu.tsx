"use client";

import { FileSpreadsheet, FileText, Table } from "lucide-react";
import { exportUrl } from "@/lib/api";

export default function ExportMenu({ open, onClose }: { open: boolean; onClose: () => void }) {
  if (!open) return null;

  const options = [
    { label: "Download CSV", href: exportUrl("csv"), icon: FileText },
    { label: "Download Excel", href: exportUrl("excel"), icon: FileSpreadsheet },
    { label: "Google Sheets Compatible CSV", href: exportUrl("google-sheets-csv"), icon: Table },
  ];

  return (
    <div className="absolute right-6 top-16 z-40 w-64 card p-2 shadow-card" onMouseLeave={onClose}>
      {options.map(({ label, href, icon: Icon }) => (
        <a
          key={label}
          href={href}
          className="flex items-center gap-2 rounded-lg px-3 py-2 text-sm text-primaryText hover:bg-hover"
        >
          <Icon className="h-4 w-4 text-accent" />
          {label}
        </a>
      ))}
    </div>
  );
}
