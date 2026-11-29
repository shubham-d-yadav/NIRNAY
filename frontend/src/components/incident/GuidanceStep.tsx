"use client";

import React, { useState } from "react";
import {
  Phone,
  Volume2,
  VolumeX,
  HelpCircle,
  AlertTriangle,
  ChevronRight,
  AlertOctagon,
  Mic,
} from "lucide-react";
import type { GuidanceResponse } from "@/types/incident";
import { IncidentAssessmentCard } from "./IncidentCard";
import { SourceReferences } from "./SourceReferences";

export interface GuidanceStepProps {
  incident: GuidanceResponse;
  categoryLabel: string;
  stepTitle: string;
  stepText: string;
  stepWarning: string | null | undefined;
  followUpQuestion: string | null;
  topCallAction: { label: string; tel: string } | null;
  isSpeaking: boolean;
  isLoading: boolean;
  voiceFallbackUsed: boolean;
  onSpeakStep: () => void;
  onStopSpeaking: () => void;
  onNextStep: () => void;
  onOpenStuckModal: () => void;
  onAddDetail: (detail: string) => Promise<void>;
  onOpenRecord: () => void;
  onOpenBriefing?: () => void;
  labels: {
    stepWord: string;
    ofWord: string;
    doneNext: string;
    repeat: string;
    speakingLabel: string;
    cantDoThis: string;
    askDetails: string;
    viewRecord: string;
    voiceFallbackNote: string;
    emergencyHeading: string;
    emergencyPrompt: string;
    emergencyDisclaimer: string;
    dial112: string;
    callBriefing: string;
    followUpLabel: string;
    understoodLabel: string;
    confirmedLabel: string;
    uncertainLabel: string;
    urgencyEmergency: string;
    urgencyUrgent: string;
    urgencyNormal: string;
    sourcesHeading: string;
  };
}

/**
 * GuidanceStep — One important next action at a time, calm progress indicator,
 * emergency red callout reserved strictly for genuine emergency urgency, and
 * user-controlled progression.
 */
export const GuidanceStep: React.FC<GuidanceStepProps> = ({
  incident,
  categoryLabel,
  stepTitle,
  stepText,
  stepWarning,
  followUpQuestion,
  topCallAction,
  isSpeaking,
  isLoading,
  voiceFallbackUsed,
  onSpeakStep,
  onStopSpeaking,
  onNextStep,
  onOpenStuckModal,
  onAddDetail,
  onOpenRecord,
  onOpenBriefing,
  labels,
}) => {
  const [showDetailInput, setShowDetailInput] = useState(false);
  const [detailText, setDetailText] = useState("");

  const isCriticalEmergency =
    incident.urgency === "emergency" || incident.requires_emergency_escalation;

  const progressPct =
    incident.total_steps > 0
      ? Math.min(100, Math.round((incident.current_step / incident.total_steps) * 100))
      : 100;

  const handleDetailSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!detailText.trim()) return;
    await onAddDetail(detailText.trim());
    setDetailText("");
    setShowDetailInput(false);
  };

  return (
    <div className="p-5 sm:p-6 flex-1 flex flex-col justify-between gap-5">
      <div className="space-y-4">
        {/* Controlled Emergency Banner — ONLY shown for genuine emergencies */}
        {isCriticalEmergency && (
          <div
            role="alert"
            className="p-3.5 rounded-2xl bg-[#FDF0F0] border border-[#C83E3E]/40 space-y-2.5"
          >
            <div className="flex items-start gap-2.5">
              <AlertOctagon
                className="w-5 h-5 text-[#C83E3E] shrink-0 mt-0.5"
                aria-hidden="true"
              />
              <div className="space-y-1">
                <p className="text-xs font-bold text-[#C83E3E] uppercase tracking-wide">
                  {labels.emergencyHeading}
                </p>
                <p className="text-sm font-semibold text-[#202522] leading-snug">
                  {labels.emergencyPrompt}
                </p>
                <p className="text-xs text-[#737B78] leading-snug">
                  {labels.emergencyDisclaimer}
                </p>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <a
                href="tel:112"
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#C83E3E] hover:bg-[#AA3232] text-white text-xs font-semibold transition-colors"
              >
                <Phone className="w-3.5 h-3.5" aria-hidden="true" />
                <span>{labels.dial112}</span>
              </a>
              {onOpenBriefing && (
                <button
                  type="button"
                  onClick={onOpenBriefing}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-[#C83E3E]/30 bg-white hover:bg-[#FDF0F0] text-[#C83E3E] text-xs font-semibold transition-colors"
                >
                  <span>{labels.callBriefing}</span>
                </button>
              )}
            </div>
          </div>
        )}

        {/* Incident Summary: Category, Urgency, Understood, Confirmed & Uncertain Facts */}
        <IncidentAssessmentCard
          incident={incident}
          categoryLabel={categoryLabel}
          labels={{
            understoodLabel: labels.understoodLabel,
            confirmedLabel: labels.confirmedLabel,
            uncertainLabel: labels.uncertainLabel,
            urgencyEmergency: labels.urgencyEmergency,
            urgencyUrgent: labels.urgencyUrgent,
            urgencyNormal: labels.urgencyNormal,
          }}
        />

        {/* Progress Bar */}
        {incident.total_steps > 1 && (
          <div className="space-y-1.5">
            <div className="flex items-center justify-between text-xs">
              <span className="font-semibold text-[#145B57]">
                {labels.stepWord} {incident.current_step} {labels.ofWord} {incident.total_steps}
              </span>
              {topCallAction && topCallAction.tel && (
                <a
                  href={`tel:${topCallAction.tel}`}
                  className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-semibold border ${
                    isCriticalEmergency
                      ? "bg-[#FDF0F0] text-[#C83E3E] border-[#C83E3E]/30"
                      : "bg-[#E6F0ED] text-[#145B57] border-[#145B57]/25"
                  }`}
                >
                  <Phone className="w-3 h-3" aria-hidden="true" />
                  <span>{topCallAction.label}</span>
                </a>
              )}
            </div>
            <div
              className="w-full h-2 rounded-full bg-[#E6F0ED] overflow-hidden"
              role="progressbar"
              aria-valuenow={progressPct}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <div
                className="h-full bg-[#145B57] rounded-full transition-all duration-300"
                style={{ width: `${progressPct}%` }}
              />
            </div>
          </div>
        )}

        {/* Single Clear Current Action Card */}
        <section
          aria-label={stepTitle}
          className="p-4 sm:p-5 rounded-2xl bg-white border-2 border-[#145B57]/25 shadow-xs space-y-3"
        >
          <div className="flex items-start justify-between gap-3">
            <h2 className="text-lg sm:text-xl font-bold text-[#202522] leading-snug">
              {stepTitle}
            </h2>
            {isSpeaking ? (
              <button
                type="button"
                onClick={onStopSpeaking}
                className="px-2.5 py-1 rounded-full bg-[#FDF6F0] border border-[#D97745]/40 text-[#D97745] text-xs font-semibold inline-flex items-center gap-1 shrink-0"
                aria-label="Stop audio playback"
              >
                <VolumeX className="w-3.5 h-3.5" aria-hidden="true" />
                <span>{labels.speakingLabel}</span>
              </button>
            ) : (
              <button
                type="button"
                onClick={onSpeakStep}
                className="p-2 rounded-full bg-[#E6F0ED] text-[#145B57] hover:bg-[#145B57] hover:text-white transition-colors shrink-0"
                aria-label={labels.repeat}
                title={labels.repeat}
              >
                <Volume2 className="w-4 h-4" aria-hidden="true" />
              </button>
            )}
          </div>

          <p className="text-base text-[#202522] leading-relaxed">{stepText}</p>

          {voiceFallbackUsed && (
            <p className="text-xs text-[#737B78]">{labels.voiceFallbackNote}</p>
          )}

          {stepWarning && (
            <div className="p-3 rounded-xl bg-[#FDF6E7] border border-[#D99A2B]/40 flex items-start gap-2.5">
              <AlertTriangle
                className="w-4 h-4 text-[#9A6914] shrink-0 mt-0.5"
                aria-hidden="true"
              />
              <p className="text-sm text-[#202522] leading-snug">{stepWarning}</p>
            </div>
          )}

          {followUpQuestion && (
            <div className="p-3 rounded-xl bg-[#E6F0ED]/70 border border-[#145B57]/15">
              <span className="text-xs font-semibold text-[#145B57] block">
                {labels.followUpLabel}
              </span>
              <p className="text-sm font-medium text-[#202522] mt-0.5">
                {followUpQuestion}
              </p>
            </div>
          )}
        </section>

        {/* Verified Source Citations */}
        <SourceReferences
          sources={incident.source_references}
          heading={labels.sourcesHeading}
        />
      </div>

      {/* User-Controlled Step Progression Controls */}
      <div className="space-y-2.5 pt-2 border-t border-[#DDD8CE]">
        <button
          type="button"
          onClick={onNextStep}
          disabled={isLoading}
          className="w-full min-h-[48px] py-3 px-4 rounded-xl bg-[#145B57] hover:bg-[#0F4744] text-white font-semibold text-base inline-flex items-center justify-center gap-2 transition-colors disabled:opacity-50"
        >
          <span>{labels.doneNext}</span>
          <ChevronRight className="w-4 h-4" aria-hidden="true" />
        </button>

        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={isSpeaking ? onStopSpeaking : onSpeakStep}
            className="min-h-[42px] py-2 px-3 rounded-xl border border-[#DDD8CE] bg-white hover:bg-[#F7F5F0] text-[#202522] text-xs font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            {isSpeaking ? (
              <VolumeX className="w-4 h-4 text-[#D97745]" aria-hidden="true" />
            ) : (
              <Volume2 className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
            )}
            <span>{isSpeaking ? labels.speakingLabel : labels.repeat}</span>
          </button>

          <button
            type="button"
            onClick={onOpenStuckModal}
            className="min-h-[42px] py-2 px-3 rounded-xl border border-[#DDD8CE] bg-white hover:bg-[#F7F5F0] text-[#202522] text-xs font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            <HelpCircle className="w-4 h-4 text-[#D97745]" aria-hidden="true" />
            <span>{labels.cantDoThis}</span>
          </button>
        </div>

        <button
          type="button"
          onClick={() => setShowDetailInput((v) => !v)}
          className="w-full min-h-[42px] py-2 px-4 rounded-xl border border-[#DDD8CE] bg-white hover:bg-[#E6F0ED]/50 text-[#202522] text-xs font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
        >
          <Mic className="w-3.5 h-3.5 text-[#145B57]" aria-hidden="true" />
          <span>{labels.askDetails}</span>
        </button>

        {showDetailInput && (
          <form
            onSubmit={handleDetailSubmit}
            className="p-2.5 rounded-xl bg-[#F7F5F0] border border-[#DDD8CE] flex items-center gap-2"
          >
            <input
              type="text"
              value={detailText}
              onChange={(e) => setDetailText(e.target.value)}
              placeholder="Vehicle number, bank name, exact time, location..."
              aria-label="Additional incident detail"
              className="flex-1 text-sm px-3 py-2 rounded-lg border border-[#DDD8CE] bg-white text-[#202522]"
              autoFocus
            />
            <button
              type="submit"
              disabled={!detailText.trim() || isLoading}
              className="px-4 py-2 rounded-lg bg-[#D97745] hover:bg-[#C26334] text-white text-xs font-semibold disabled:opacity-45"
            >
              Save
            </button>
          </form>
        )}

        <div className="text-center pt-1">
          <button
            type="button"
            onClick={onOpenRecord}
            className="text-xs font-medium text-[#145B57] hover:text-[#D97745] underline underline-offset-2"
          >
            {labels.viewRecord}
          </button>
        </div>
      </div>
    </div>
  );
};
