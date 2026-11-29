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
    <section aria-label={labels.cardsTitle} className="w-full space-y-3">
      <h2 className="text-[21px] sm:text-2xl font-semibold text-[#202522] text-center">
        {labels.cardsTitle}
      </h2>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {cards.map(({ key, title, desc, Icon }) => (
          <button
            key={key}
            type="button"
            onClick={() => onSelect(key)}
            disabled={disabled}
            className="w-full h-full p-4 rounded-2xl border border-[#E4DED3] bg-white hover:border-[#145B57] hover:bg-[#E6F0ED]/25 text-left transition-colors flex items-start gap-3.5 group disabled:opacity-60"
          >
            <div className="w-10 h-10 rounded-xl bg-[#F7F5F0] border border-[#E4DED3] text-[#145B57] flex items-center justify-center shrink-0 mt-0.5 group-hover:bg-[#E6F0ED] transition-colors">
              <Icon className="w-5 h-5" aria-hidden="true" />
            </div>
            <div className="flex-1 min-w-0">
              <div className="flex items-center justify-between gap-2">
                <h3 className="text-[17px] sm:text-[18px] font-semibold text-[#202522] leading-snug">
                  {title}
                </h3>
                <ChevronRight
                  className="w-4 h-4 text-[#737B78] group-hover:text-[#145B57] shrink-0 transition-colors"
                  aria-hidden="true"
                />
              </div>
              <p className="text-[14px] sm:text-[15px] text-[#737B78] mt-1 leading-snug">
                {desc}
              </p>
            </div>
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
    <div className="p-4 rounded-2xl bg-white border border-[#E4DED3] space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-sm font-semibold text-[#145B57]">{categoryLabel}</span>
        <span
          className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold border ${urgencyDisplay.cls}`}
        >
          <UrgencyIcon className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
          <span>{urgencyDisplay.text}</span>
        </span>
      </div>

      {initialStatement && (
        <div className="text-sm text-[#202522] bg-[#F7F5F0] px-3 py-2 rounded-xl border border-[#E4DED3] space-y-1.5">
          <div className="flex items-center justify-between gap-2">
            <span className="text-xs font-medium text-[#737B78]">
              {labels.understoodLabel}
            </span>
            {onEditStatement && !editing && (
              <button
                type="button"
                onClick={() => {
                  setDraftStatement(initialStatement);
                  setEditing(true);
                }}
                className="text-xs font-semibold text-[#145B57] hover:underline inline-flex items-center gap-1"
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
                className="flex-1 min-w-0 text-sm px-2.5 py-1.5 rounded-lg border border-[#E4DED3] bg-white text-[#202522]"
                autoFocus
              />
              <button
                type="submit"
                className="min-h-[34px] px-3 py-1 rounded-lg bg-[#145B57] text-white text-xs font-semibold shrink-0"
              >
                Update
              </button>
              <button
                type="button"
                onClick={() => setEditing(false)}
                className="text-xs text-[#737B78] hover:text-[#202522]"
              >
                Cancel
              </button>
            </form>
          ) : (
            <p className="font-medium break-words">&ldquo;{String(initialStatement)}&rdquo;</p>
          )}
        </div>
      )}

      {confirmedEntries.length > 0 && (
        <div className="text-xs space-y-1.5">
          <span className="text-xs font-semibold text-[#27845A] inline-flex items-center gap-1">
            <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{labels.confirmedLabel}</span>
          </span>
          <div className="flex flex-wrap gap-1.5">
            {confirmedEntries.map(([key, val]) => (
              <span
                key={key}
                className="px-2.5 py-1 rounded-lg bg-[#EBF6F0] border border-[#27845A]/25 text-[#202522] text-xs font-medium"
              >
                {String(val)}
              </span>
            ))}
          </div>
        </div>
      )}

      {uncertainEntries.length > 0 && (
        <div className="text-xs space-y-1.5">
          <span className="text-xs font-semibold text-[#9A6914] inline-flex items-center gap-1">
            <HelpCircle className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{labels.uncertainLabel}</span>
          </span>
          <div className="flex flex-wrap gap-1.5">
            {uncertainEntries.map(([key, val]) => (
              <span
                key={key}
                className="px-2.5 py-1 rounded-lg bg-[#FDF6E7] border border-[#D99A2B]/35 text-[#202522] text-xs"
              >
                {String(val)}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
