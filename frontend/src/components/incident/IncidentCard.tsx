"use client";

import React, { useState } from "react";
import {
  Car,
  Smartphone,
  CreditCard,
  MessageSquareMore,
  CheckCircle2,
  HelpCircle,
  Clock,
  ShieldAlert,
  ChevronRight,
  Edit3,
} from "lucide-react";
import type { GuidanceResponse } from "@/types/incident";

export interface QuickCardLabels {
  cardsTitle: string;
  accidentTitle: string;
  accidentDesc: string;
  phoneTitle: string;
  phoneDesc: string;
  upiTitle: string;
  upiDesc: string;
  otherTitle: string;
  otherDesc: string;
}

export interface QuickIncidentGridProps {
  labels: QuickCardLabels;
  disabled?: boolean;
  onSelect: (type: "accident" | "phone" | "fraud" | "other") => void;
}

/**
 * QuickIncidentGrid — Uniform white cards with consistent borders, padding,
 * neutral-teal icon framing, and subordinate hierarchy below the hero voice orb.
 * Single-column on narrow mobile (<640px) and 2x2 grid on tablet/desktop.
 */
export const QuickIncidentGrid: React.FC<QuickIncidentGridProps> = ({
  labels,
  disabled = false,
  onSelect,
}) => {
  const cards: Array<{
    key: "accident" | "phone" | "fraud" | "other";
    title: string;
    desc: string;
    Icon: React.ComponentType<{ className?: string }>;
  }> = [
    {
      key: "accident",
      title: labels.accidentTitle,
      desc: labels.accidentDesc,
      Icon: Car,
    },
    {
      key: "phone",
      title: labels.phoneTitle,
      desc: labels.phoneDesc,
      Icon: Smartphone,
    },
    {
      key: "fraud",
      title: labels.upiTitle,
      desc: labels.upiDesc,
      Icon: CreditCard,
    },
    {
      key: "other",
      title: labels.otherTitle,
      desc: labels.otherDesc,
      Icon: MessageSquareMore,
    },
  ];

  return (
    <section aria-label={labels.cardsTitle} className="w-full space-y-2.5 pt-1">
      <p className="text-xs font-semibold uppercase tracking-wider text-[#5A625F] text-center">
        {labels.cardsTitle}
      </p>

      <div className="rounded-xl border border-[#E2DFD7] bg-white overflow-hidden divide-y divide-[#E2DFD7] sm:divide-y-0 sm:grid sm:grid-cols-2">
        {cards.map(({ key, title, desc, Icon }, idx) => (
          <button
            key={key}
            type="button"
            onClick={() => onSelect(key)}
            disabled={disabled}
            className={`w-full px-3.5 py-3 hover:bg-[#F6F5F1] text-left transition-colors flex items-center gap-3 group disabled:opacity-60 ${
              idx % 2 === 0 ? "sm:border-r sm:border-[#E2DFD7]" : ""
            } ${idx < 2 ? "sm:border-b sm:border-[#E2DFD7]" : ""}`}
          >
            <Icon className="w-4 h-4 text-[#0F4C4A] shrink-0" aria-hidden="true" />
            <div className="flex-1 min-w-0">
              <h3 className="text-sm font-semibold text-[#161A19] leading-snug truncate">
                {title}
              </h3>
              <p className="text-xs text-[#5A625F] leading-snug line-clamp-1">
                {desc}
              </p>
            </div>
            <ChevronRight
              className="w-4 h-4 text-[#8E9592] group-hover:text-[#0F4C4A] shrink-0 transition-colors"
              aria-hidden="true"
            />
          </button>
        ))}
      </div>
    </section>
  );
};

export interface IncidentAssessmentCardProps {
  incident: GuidanceResponse;
  categoryLabel: string;
  onEditStatement?: (edited: string) => void;
  editLabel?: string;
  labels: {
    understoodLabel: string;
    confirmedLabel: string;
    uncertainLabel: string;
    urgencyEmergency: string;
    urgencyUrgent: string;
    urgencyNormal: string;
  };
}

/**
 * IncidentAssessmentCard — Displays Incident category, non-color-only Urgency level,
 * What NIRNAY understood (with inline Edit), Confirmed details, and Details requiring confirmation.
 */
export const IncidentAssessmentCard: React.FC<IncidentAssessmentCardProps> = ({
  incident,
  categoryLabel,
  onEditStatement,
  editLabel = "Edit",
  labels,
}) => {
  const initialStatement = String(incident.confirmed_facts?.initial_statement || "").trim();
  const [editing, setEditing] = useState(false);
  const [draftStatement, setDraftStatement] = useState(initialStatement);
  const confirmedEntries = Object.entries(incident.confirmed_facts || {}).filter(
    ([k, v]) =>
      k !== "initial_statement" &&
      k !== "phone_os" &&
      k !== "redacted_input" &&
      !k.startsWith("_") &&
      String(v || "").trim().length > 0 &&
      String(v || "").trim() !== initialStatement
  );
  const uncertainEntries = Object.entries(incident.uncertain_facts || {});

  const urgencyDisplay = (() => {
    if (incident.urgency === "emergency") {
      return {
        text: labels.urgencyEmergency,
        cls: "bg-[#FDF0F0] text-[#C83E3E] border-[#C83E3E]/30",
        Icon: ShieldAlert,
      };
    }
    if (incident.urgency === "urgent") {
      return {
        text: labels.urgencyUrgent,
        cls: "bg-[#FDF6E7] text-[#9A6914] border-[#D99A2B]/40",
        Icon: Clock,
      };
    }
    return {
      text: labels.urgencyNormal,
      cls: "bg-[#E6F0ED] text-[#145B57] border-[#145B57]/25",
      Icon: CheckCircle2,
    };
  })();

  const UrgencyIcon = urgencyDisplay.Icon;

  return (
    <div className="px-3.5 py-2.5 rounded-xl bg-white border border-[#E2DFD7] space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-xs font-semibold text-[#0F4C4A] uppercase tracking-wide">{categoryLabel}</span>
        <span
          className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${urgencyDisplay.cls}`}
        >
          <UrgencyIcon className="w-3 h-3 shrink-0" aria-hidden="true" />
          <span>{urgencyDisplay.text}</span>
        </span>
      </div>

      {initialStatement && (
        <div className="text-sm text-[#161A19] pt-1 border-t border-[#ECEAE3] space-y-1">
          <div className="flex items-center justify-between gap-2">
            <span className="text-[11px] font-medium text-[#5A625F]">
              {labels.understoodLabel}
            </span>
            {onEditStatement && !editing && (
              <button
                type="button"
                onClick={() => {
                  setDraftStatement(initialStatement);
                  setEditing(true);
                }}
                className="text-xs font-semibold text-[#0F4C4A] hover:underline inline-flex items-center gap-1"
              >
                <Edit3 className="w-3 h-3" aria-hidden="true" />
                <span>{editLabel}</span>
              </button>
            )}
          </div>
          {editing && onEditStatement ? (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (!draftStatement.trim()) return;
                onEditStatement(draftStatement.trim());
                setEditing(false);
              }}
              className="flex items-center gap-2 pt-0.5"
            >
              <input
                type="text"
                value={draftStatement}
                onChange={(e) => setDraftStatement(e.target.value)}
                aria-label={labels.understoodLabel}
                className="flex-1 min-w-0 text-sm px-2.5 py-1.5 rounded-lg border border-[#E2DFD7] bg-[#F6F5F1] text-[#161A19]"
                autoFocus
              />
              <button
                type="submit"
                className="min-h-[34px] px-3 py-1 rounded-lg bg-[#0F4C4A] text-white text-xs font-semibold shrink-0"
              >
                Update
              </button>
              <button
                type="button"
                onClick={() => setEditing(false)}
                className="text-xs text-[#5A625F] hover:text-[#161A19]"
              >
                Cancel
              </button>
            </form>
          ) : (
            <p className="font-medium break-words text-sm">&ldquo;{String(initialStatement)}&rdquo;</p>
          )}
        </div>
      )}

      {(confirmedEntries.length > 0 || uncertainEntries.length > 0) && (
        <div className="flex flex-wrap gap-1.5 pt-1">
          {confirmedEntries.map(([key, val]) => (
            <span
              key={key}
              className="px-2 py-0.5 rounded-md bg-[#ECF6F1] border border-[#1E744D]/25 text-[#161A19] text-xs font-medium"
            >
              {String(val)}
            </span>
          ))}
          {uncertainEntries.map(([key, val]) => (
            <span
              key={key}
              className="px-2 py-0.5 rounded-md bg-[#FEF7EC] border border-[#B45309]/30 text-[#161A19] text-xs"
            >
              {String(val)}
            </span>
          ))}
        </div>
      )}
    </div>
  );
};
