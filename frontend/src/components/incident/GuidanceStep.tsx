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
  Edit3,
} from "lucide-react";
import type { GuidanceResponse } from "@/types/incident";
import { IncidentAssessmentCard } from "./IncidentCard";
import { SourceReferences } from "./SourceReferences";
import { NIRNAYVoiceOrb, VoiceOrbState } from "@/components/voice/NIRNAYVoiceOrb";

export interface GuidanceStepProps {
  incident: GuidanceResponse;
  categoryLabel: string;
  stepTitle: string;
  stepText: string;
  stepWarning: string | null | undefined;
  followUpQuestion: string | null;
  topCallAction: { label: string; tel: string } | null;
  orbState: VoiceOrbState;
  orbAudioLevel: number;
  orbBandLevels: [number, number, number, number, number];
  isListening: boolean;
  isSpeaking: boolean;
  isLoading: boolean;
  voiceFallbackUsed: boolean;
  transcript: string;
  onOrbClick: () => void;
  onSpeakStep: () => void;
  onStopSpeaking: () => void;
  onNextStep: () => void;
  onOpenStuckModal: () => void;
  onAddDetail: (detail: string) => Promise<void>;
  onEditStatement?: (edited: string) => void;
  onOpenRecord: () => void;
  onOpenBriefing?: () => void;
  labels: {
    stepWord: string;
    ofWord: string;
    doneNext: string;
    repeat: string;
    speakingLabel: string;
    listeningLabel: string;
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
    voiceDetailHint: string;
  };
}

/**
 * GuidanceStep — Focused one-step-at-a-time guidance view preserving
 * the NIRNAYVoiceOrb as the active voice control alongside verified sources,
 * immediate 112 escalation when dangerous, and user-controlled progress.
 */
export const GuidanceStep: React.FC<GuidanceStepProps> = ({
  incident,
  categoryLabel,
  stepTitle,
  stepText,
  stepWarning,
  followUpQuestion,
  topCallAction,
  orbState,
  orbAudioLevel,
  orbBandLevels,
  isListening,
  isSpeaking,
  isLoading,
  voiceFallbackUsed,
  transcript,
  onOrbClick,
  onSpeakStep,
  onStopSpeaking,
  onNextStep,
  onOpenStuckModal,
  onAddDetail,
  onEditStatement,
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
    <div className="w-full space-y-3">
      {/* Immediate Danger Banner — Prioritized ONLY on true physical/life emergency */}
      {isCriticalEmergency && (
        <div
          role="alert"
          className="px-3.5 py-3 rounded-xl bg-[#FEF2F2] border border-[#B91C1C]/35 flex flex-wrap items-center justify-between gap-2.5"
        >
          <div className="flex items-start gap-2 min-w-0 flex-1">
            <AlertOctagon
              className="w-4 h-4 text-[#B91C1C] shrink-0 mt-0.5"
              aria-hidden="true"
            />
            <div className="min-w-0">
              <p className="text-xs font-bold text-[#B91C1C] leading-snug">
                {labels.emergencyPrompt}
              </p>
              <p className="text-[11px] text-[#5A625F] leading-snug">
                {labels.emergencyDisclaimer}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <a
              href="tel:112"
              className="min-h-[38px] inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-[#B91C1C] hover:bg-[#991B1B] text-white text-xs font-bold transition-colors"
            >
              <Phone className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{labels.dial112}</span>
            </a>
            {onOpenBriefing && (
              <button
                type="button"
                onClick={onOpenBriefing}
                className="min-h-[38px] inline-flex items-center px-3 py-1.5 rounded-lg border border-[#B91C1C]/30 bg-white hover:bg-[#FEF2F2] text-[#B91C1C] text-xs font-semibold transition-colors"
              >
                {labels.callBriefing}
              </button>
            )}
          </div>
        </div>
      )}

      {/* Compact Context Strip */}
      <IncidentAssessmentCard
        incident={incident}
        categoryLabel={categoryLabel}
        onEditStatement={onEditStatement}
        labels={{
          understoodLabel: labels.understoodLabel,
          confirmedLabel: labels.confirmedLabel,
          uncertainLabel: labels.uncertainLabel,
          urgencyEmergency: labels.urgencyEmergency,
          urgencyUrgent: labels.urgencyUrgent,
          urgencyNormal: labels.urgencyNormal,
        }}
      />

      {/* Unified Primary Action Card */}
      <section
        aria-label={stepTitle}
        className="p-4 sm:p-5 rounded-xl bg-white border border-[#E2DFD7] space-y-3.5"
      >
        {/* Integrated Progress & Direct Call Action */}
        <div className="space-y-1.5">
          <div className="flex items-center justify-between gap-2 text-xs">
            <div className="flex items-center gap-2">
              {incident.total_steps > 1 && (
                <span className="font-semibold text-[#0F4C4A]">
                  {labels.stepWord} {incident.current_step} {labels.ofWord} {incident.total_steps}
                </span>
              )}
              {!incident.reviewed_by && (
                <span className="text-[11px] text-[#5A625F]">
                  · {incident.guidance_status_label || "Unreviewed guidance"}
                </span>
              )}
            </div>
            {topCallAction && topCallAction.tel && (
              <a
                href={`tel:${topCallAction.tel}`}
                className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md text-xs font-semibold border ${
                  isCriticalEmergency
                    ? "bg-[#FEF2F2] text-[#B91C1C] border-[#B91C1C]/30"
                    : "bg-[#EAF1F0] text-[#0F4C4A] border-[#0F4C4A]/20"
                }`}
              >
                <Phone className="w-3 h-3" aria-hidden="true" />
                <span>{topCallAction.label}</span>
              </a>
            )}
          </div>
          {incident.total_steps > 1 && (
            <div
              className="w-full h-1.5 rounded-full bg-[#EAF1F0] overflow-hidden"
              role="progressbar"
              aria-valuenow={progressPct}
              aria-valuemin={0}
              aria-valuemax={100}
            >
              <div
                className="h-full bg-[#0F4C4A] rounded-full transition-all duration-300"
                style={{ width: `${progressPct}%` }}
              />
            </div>
          )}
        </div>

        <div className="flex items-start justify-between gap-3">
          <h2 className="text-lg sm:text-xl font-semibold text-[#161A19] leading-snug">
            {stepTitle}
          </h2>
          {isSpeaking ? (
            <button
              type="button"
              onClick={onStopSpeaking}
              className="min-h-[38px] px-2.5 py-1 rounded-lg bg-[#FEF7EC] border border-[#C85A2B]/35 text-[#C85A2B] text-xs font-semibold inline-flex items-center gap-1 shrink-0"
              aria-label="Stop speaking"
            >
              <VolumeX className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{labels.speakingLabel}</span>
            </button>
          ) : (
            <button
              type="button"
              onClick={onSpeakStep}
              className="min-h-[40px] min-w-[40px] p-2 rounded-lg bg-[#EAF1F0] text-[#0F4C4A] hover:bg-[#0F4C4A] hover:text-white transition-colors shrink-0 inline-flex items-center justify-center"
              aria-label={labels.repeat}
              title={labels.repeat}
            >
              <Volume2 className="w-4 h-4" aria-hidden="true" />
            </button>
          )}
        </div>

        <p className="text-[15px] sm:text-base text-[#161A19] leading-relaxed">{stepText}</p>

        {voiceFallbackUsed && (
          <p className="text-[11px] text-[#5A625F]">{labels.voiceFallbackNote}</p>
        )}

        {stepWarning && (
          <div className="px-3 py-2.5 rounded-lg bg-[#FEF7EC] border-l-2 border-[#B45309] flex items-start gap-2">
            <AlertTriangle
              className="w-4 h-4 text-[#B45309] shrink-0 mt-0.5"
              aria-hidden="true"
            />
            <p className="text-xs sm:text-sm text-[#161A19] leading-snug">{stepWarning}</p>
          </div>
        )}

        {followUpQuestion && (
          <div className="px-3 py-2.5 rounded-lg bg-[#F6F5F1] border border-[#E2DFD7] space-y-0.5">
            <span className="text-[11px] font-semibold text-[#0F4C4A] uppercase tracking-wide block">
              {labels.followUpLabel}
            </span>
            <p className="text-sm font-medium text-[#161A19]">
              {followUpQuestion}
            </p>
          </div>
        )}
      </section>

      {/* Primary Progression & Clean Secondary Row */}
      <div className="space-y-2">
        <button
          type="button"
          onClick={onNextStep}
          disabled={isLoading}
          className="w-full min-h-[48px] py-2.5 px-4 rounded-xl bg-[#0F4C4A] hover:bg-[#0B3A38] text-white font-semibold text-base inline-flex items-center justify-center gap-2 transition-colors disabled:opacity-50"
        >
          <span>{labels.doneNext}</span>
          <ChevronRight className="w-4 h-4" aria-hidden="true" />
        </button>

        <div className="grid grid-cols-2 gap-2">
          <button
            type="button"
            onClick={isSpeaking ? onStopSpeaking : onSpeakStep}
            className="min-h-[42px] py-2 px-3 rounded-xl border border-[#E2DFD7] bg-white hover:bg-[#F6F5F1] text-[#161A19] text-xs sm:text-sm font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            {isSpeaking ? (
              <VolumeX className="w-4 h-4 text-[#C85A2B]" aria-hidden="true" />
            ) : (
              <Volume2 className="w-4 h-4 text-[#0F4C4A]" aria-hidden="true" />
            )}
            <span>{isSpeaking ? labels.speakingLabel : labels.repeat}</span>
          </button>

          <button
            type="button"
            onClick={onOpenStuckModal}
            className="min-h-[42px] py-2 px-3 rounded-xl border border-[#E2DFD7] bg-white hover:bg-[#F6F5F1] text-[#161A19] text-xs sm:text-sm font-semibold inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            <HelpCircle className="w-4 h-4 text-[#C85A2B]" aria-hidden="true" />
            <span>{labels.cantDoThis}</span>
          </button>
        </div>
      </div>

      {/* Compact Voice / Text Follow-Up Strip */}
      <div className="px-3.5 py-2.5 rounded-xl bg-white border border-[#E2DFD7] space-y-2">
        <div className="flex items-center gap-3">
          <NIRNAYVoiceOrb
            state={orbState}
            audioLevel={orbAudioLevel}
            bandLevels={orbBandLevels}
            isListening={isListening}
            isSpeaking={isSpeaking}
            disabled={isLoading}
            size="sm"
            onClick={onOrbClick}
          />
          <div className="flex-1 min-w-0">
            <p className="text-xs font-semibold text-[#161A19] leading-snug">
              {isListening ? labels.listeningLabel : labels.voiceDetailHint}
            </p>
            {transcript && (
              <p className="text-xs text-[#0F4C4A] font-medium truncate">
                &ldquo;{transcript}&rdquo;
              </p>
            )}
          </div>
          <button
            type="button"
            onClick={() => setShowDetailInput((v) => !v)}
            className="min-h-[36px] px-2.5 py-1 rounded-lg border border-[#E2DFD7] bg-[#F6F5F1] hover:bg-[#EAF1F0] text-[#161A19] text-xs font-semibold inline-flex items-center gap-1 shrink-0"
          >
            <Edit3 className="w-3.5 h-3.5 text-[#0F4C4A]" aria-hidden="true" />
            <span>{labels.askDetails}</span>
          </button>
        </div>

        {showDetailInput && (
          <form
            onSubmit={handleDetailSubmit}
            className="pt-1 flex items-center gap-2 border-t border-[#ECEAE3]"
          >
            <input
              type="text"
              value={detailText}
              onChange={(e) => setDetailText(e.target.value)}
              placeholder="Location, bank name, vehicle no..."
              aria-label="Additional incident detail"
              className="flex-1 min-w-0 text-sm px-2.5 py-1.5 rounded-lg border border-[#E2DFD7] bg-[#F6F5F1] text-[#161A19]"
              autoFocus
            />
            <button
              type="submit"
              disabled={!detailText.trim() || isLoading}
              className="min-h-[36px] px-3.5 py-1.5 rounded-lg bg-[#C85A2B] hover:bg-[#AD4B21] text-white text-xs font-semibold disabled:opacity-45 shrink-0"
            >
              Save
            </button>
          </form>
        )}
      </div>

      {/* Footer Actions & Official Sources */}
      <div className="flex items-center justify-center pt-0.5">
        <button
          type="button"
          onClick={onOpenRecord}
          className="min-h-[36px] px-3 text-xs font-semibold text-[#0F4C4A] hover:text-[#C85A2B] underline underline-offset-4"
        >
          {labels.viewRecord}
        </button>
      </div>

      <SourceReferences
        sources={incident.source_references}
        heading={labels.sourcesHeading}
      />
    </div>
  );
};
