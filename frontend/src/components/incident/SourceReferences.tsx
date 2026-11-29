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
  heading = "Verified Official Sources",
}) => {
  if (!sources || sources.length === 0) return null;

  return (
    <section
      aria-label={heading}
      className="p-3.5 rounded-2xl bg-[#E6F0ED]/65 border border-[#145B57]/15 space-y-2"
    >
      <div className="flex items-center gap-1.5 text-xs font-semibold text-[#145B57]">
        <ShieldCheck className="w-4 h-4 shrink-0" aria-hidden="true" />
        <span>{heading}</span>
      </div>
      <ul className="space-y-1.5">
        {sources.map((src, idx) => (
          <li
            key={idx}
            className="text-xs text-[#202522] flex items-start justify-between gap-2 bg-white/85 px-3 py-2 rounded-xl border border-[#DDD8CE]"
          >
            <div className="min-w-0">
              <span className="font-semibold block leading-snug">{src.name}</span>
              <span className="text-[11px] text-[#737B78] block mt-0.5">
                {src.description} · Checked {src.last_verified}
              </span>
            </div>
            <a
              href={src.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-[#145B57] hover:text-[#D97745] p-1 shrink-0"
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
