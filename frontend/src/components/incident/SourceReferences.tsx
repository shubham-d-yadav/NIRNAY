"use client";

import React from "react";
import { ExternalLink, ShieldCheck } from "lucide-react";
import type { SourceReference } from "@/types/incident";

export interface SourceReferencesProps {
  sources: SourceReference[];
  heading?: string;
}

/**
 * SourceReferences — Verified Indian government and regulatory sources.
 */
export const SourceReferences: React.FC<SourceReferencesProps> = ({
  sources,
  heading = "Official Sources",
}) => {
  if (!sources || sources.length === 0) return null;

  return (
    <section
      aria-label={heading}
      className="px-3.5 py-2.5 rounded-xl bg-[#EAF1F0]/60 border border-[#0F4C4A]/15 space-y-1.5"
    >
      <div className="flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wide text-[#0F4C4A]">
        <ShieldCheck className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
        <span>{heading}</span>
      </div>
      <ul className="divide-y divide-[#E2DFD7]/80">
        {sources.map((src, idx) => (
          <li
            key={idx}
            className="text-xs text-[#161A19] flex items-center justify-between gap-2 py-1.5"
          >
            <div className="min-w-0">
              <span className="font-semibold block leading-snug">{src.name}</span>
              <span className="text-[11px] text-[#5A625F] block">
                {src.description} · Checked {src.last_verified}
              </span>
            </div>
            <a
              href={src.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-[#0F4C4A] hover:text-[#C85A2B] p-1.5 shrink-0"
              aria-label={`Open ${src.name} in new tab`}
            >
              <ExternalLink className="w-3.5 h-3.5" aria-hidden="true" />
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
};
