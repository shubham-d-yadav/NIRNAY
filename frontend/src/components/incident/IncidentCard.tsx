"use client";

import React from "react";
import {
  AlertTriangle,
  Smartphone,
  CreditCard,
  LifeBuoy,
  CheckCircle2,
  HelpCircle,
  Clock,
  ShieldAlert,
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

export const QuickIncidentGrid: React.FC<QuickIncidentGridProps> = ({
  labels,
  disabled = false,
  onSelect,
}) => {
  return (
    <section aria-label={labels.cardsTitle} className="w-full pt-2">
      <p className="text-xs font-medium text-[#737B78] mb-2.5 text-center">
        {labels.cardsTitle}
      </p>

      <div className="grid grid-cols-2 gap-2.5">
        <button
          type="button"
          onClick={() => onSelect("accident")}
          disabled={disabled}
          className="p-3.5 rounded-2xl border border-[#DDD8CE] bg-[#F7F5F0]/70 hover:border-[#C83E3E]/60 hover:bg-[#FDF0F0]/50 text-left transition-colors flex flex-col justify-between min-h-[104px]"
        >
          <div>
            <div className="w-8 h-8 rounded-xl bg-[#FDF0F0] border border-[#C83E3E]/25 text-[#C83E3E] flex items-center justify-center mb-2">
              <AlertTriangle className="w-4 h-4" aria-hidden="true" />
            </div>
            <span className="font-semibold text-sm text-[#202522] block leading-snug">
              {labels.accidentTitle}
            </span>
          </div>
          <span className="text-xs text-[#737B78] mt-1 line-clamp-2 leading-snug">
            {labels.accidentDesc}
          </span>
        </button>

        <button
          type="button"
          onClick={() => onSelect("phone")}
          disabled={disabled}
          className="p-3.5 rounded-2xl border border-[#DDD8CE] bg-[#F7F5F0]/70 hover:border-[#145B57] hover:bg-[#E6F0ED]/60 text-left transition-colors flex flex-col justify-between min-h-[104px]"
        >
          <div>
            <div className="w-8 h-8 rounded-xl bg-[#E6F0ED] border border-[#145B57]/20 text-[#145B57] flex items-center justify-center mb-2">
              <Smartphone className="w-4 h-4" aria-hidden="true" />
            </div>
            <span className="font-semibold text-sm text-[#202522] block leading-snug">
              {labels.phoneTitle}
            </span>
          </div>
          <span className="text-xs text-[#737B78] mt-1 line-clamp-2 leading-snug">
            {labels.phoneDesc}
          </span>
        </button>

        <button
          type="button"
          onClick={() => onSelect("fraud")}
          disabled={disabled}
          className="p-3.5 rounded-2xl border border-[#DDD8CE] bg-[#F7F5F0]/70 hover:border-[#145B57] hover:bg-[#E6F0ED]/60 text-left transition-colors flex flex-col justify-between min-h-[104px]"
        >
          <div>
            <div className="w-8 h-8 rounded-xl bg-[#E6F0ED] border border-[#145B57]/20 text-[#145B57] flex items-center justify-center mb-2">
              <CreditCard className="w-4 h-4" aria-hidden="true" />
            </div>
            <span className="font-semibold text-sm text-[#202522] block leading-snug">
              {labels.upiTitle}
            </span>
          </div>
          <span className="text-xs text-[#737B78] mt-1 line-clamp-2 leading-snug">
            {labels.upiDesc}
          </span>
        </button>

        <button
          type="button"
          onClick={() => onSelect("other")}
          disabled={disabled}
          className="p-3.5 rounded-2xl border border-[#DDD8CE] bg-[#F7F5F0]/70 hover:border-[#D97745] hover:bg-[#FDF6F0]/60 text-left transition-colors flex flex-col justify-between min-h-[104px]"
        >
          <div>
            <div className="w-8 h-8 rounded-xl bg-[#FDF6F0] border border-[#D97745]/25 text-[#D97745] flex items-center justify-center mb-2">
              <LifeBuoy className="w-4 h-4" aria-hidden="true" />
            </div>
            <span className="font-semibold text-sm text-[#202522] block leading-snug">
              {labels.otherTitle}
            </span>
          </div>
          <span className="text-xs text-[#737B78] mt-1 line-clamp-2 leading-snug">
            {labels.otherDesc}
          </span>
        </button>
      </div>
    </section>
  );
};

export interface IncidentAssessmentCardProps {
  incident: GuidanceResponse;
  categoryLabel: string;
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
 * What NIRNAY understood, Confirmed facts, and Uncertain info requiring confirmation.
 */
export const IncidentAssessmentCard: React.FC<IncidentAssessmentCardProps> = ({
  incident,
  categoryLabel,
  labels,
}) => {
  const initialStatement = incident.confirmed_facts?.initial_statement;
  const confirmedEntries = Object.entries(incident.confirmed_facts || {}).filter(
    ([k]) => k !== "initial_statement"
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
    <div className="p-3.5 rounded-2xl bg-[#F7F5F0] border border-[#DDD8CE] space-y-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="text-xs font-semibold text-[#145B57]">{categoryLabel}</span>
        <span
          className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold border ${urgencyDisplay.cls}`}
        >
          <UrgencyIcon className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
          <span>{urgencyDisplay.text}</span>
        </span>
      </div>

      {initialStatement && (
        <div className="text-xs text-[#202522] bg-white px-3 py-2 rounded-xl border border-[#DDD8CE]">
          <span className="text-[11px] font-medium text-[#737B78] block">
            {labels.understoodLabel}
          </span>
          <p className="font-medium mt-0.5">&ldquo;{String(initialStatement)}&rdquo;</p>
        </div>
      )}

      {confirmedEntries.length > 0 && (
        <div className="text-xs space-y-1">
          <span className="text-[11px] font-medium text-[#27845A] flex items-center gap-1">
            <CheckCircle2 className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{labels.confirmedLabel}</span>
          </span>
          <div className="flex flex-wrap gap-1.5">
            {confirmedEntries.map(([key, val]) => (
              <span
                key={key}
                className="px-2.5 py-1 rounded-lg bg-[#EBF6F0] border border-[#27845A]/25 text-[#202522] text-[11px] font-medium"
              >
                {String(val)}
              </span>
            ))}
          </div>
        </div>
      )}

      {uncertainEntries.length > 0 && (
        <div className="text-xs space-y-1">
          <span className="text-[11px] font-medium text-[#9A6914] flex items-center gap-1">
            <HelpCircle className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{labels.uncertainLabel}</span>
          </span>
          <div className="flex flex-wrap gap-1.5">
            {uncertainEntries.map(([key, val]) => (
              <span
                key={key}
                className="px-2.5 py-1 rounded-lg bg-[#FDF6E7] border border-[#D99A2B]/35 text-[#202522] text-[11px]"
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
