"use client";

import React from "react";
import { Keyboard, VolumeX, Mic, ShieldCheck } from "lucide-react";
import type { VoiceOrbState } from "./NIRNAYVoiceOrb";

export interface VoiceControlsProps {
  orbState: VoiceOrbState;
  onPrimaryAction: () => void;
  onToggleTypeInstead: () => void;
  onInterruptSpeaking?: () => void;
  isTypeOpen: boolean;
  selectedUiLangName: string;
  speechLangLabel: string;
  micSupported: boolean;
  labels: {
    tapToSpeak: string;
    tapToStop: string;
    tapToInterrupt: string;
    typeInstead: string;
    privacyNote: string;
    langSummaryPrefix: string;
    speechSummaryPrefix: string;
    micReadyLabel: string;
    micUnavailableLabel: string;
  };
}

/**
 * VoiceControls — Clear primary & secondary actions plus transparent
 * language, microphone, and privacy reassurance indicators.
 */
export const VoiceControls: React.FC<VoiceControlsProps> = ({
  orbState,
  onPrimaryAction,
  onToggleTypeInstead,
  onInterruptSpeaking,
  isTypeOpen,
  selectedUiLangName,
  speechLangLabel,
  micSupported,
  labels,
}) => {
  const isListening = orbState === "listening";
  const isSpeaking = orbState === "speaking";

  return (
    <div className="w-full flex flex-col items-center space-y-3">
      {/* Primary & Secondary Action Buttons */}
      <div className="flex flex-wrap items-center justify-center gap-2.5 w-full">
        {isSpeaking && onInterruptSpeaking ? (
          <button
            type="button"
            onClick={onInterruptSpeaking}
            className="min-h-[44px] px-5 py-2.5 rounded-xl bg-[#D97745] hover:bg-[#C26334] text-white text-sm font-semibold inline-flex items-center gap-2 transition-colors shadow-xs"
          >
            <VolumeX className="w-4 h-4" />
            <span>{labels.tapToInterrupt}</span>
          </button>
        ) : (
          <button
            type="button"
            onClick={onPrimaryAction}
            disabled={orbState === "processing"}
            className={`min-h-[44px] px-5 py-2.5 rounded-xl text-sm font-semibold inline-flex items-center gap-2 transition-colors shadow-xs disabled:opacity-60 ${
              isListening
                ? "bg-[#D97745] hover:bg-[#C26334] text-white"
                : "bg-[#145B57] hover:bg-[#0F4744] text-white"
            }`}
          >
            <Mic className="w-4 h-4" />
            <span>{isListening ? labels.tapToStop : labels.tapToSpeak}</span>
          </button>
        )}

        <button
          type="button"
          onClick={onToggleTypeInstead}
          aria-expanded={isTypeOpen}
          className="min-h-[44px] px-4 py-2.5 rounded-xl border border-[#DDD8CE] bg-white hover:bg-[#E6F0ED]/50 text-[#202522] text-sm font-semibold inline-flex items-center gap-2 transition-colors"
        >
          <Keyboard className="w-4 h-4 text-[#145B57]" />
          <span>{labels.typeInstead}</span>
        </button>
      </div>

      {/* Supporting Status Metadata (Language, Mic Status, Privacy) */}
      <div className="w-full pt-1 flex flex-wrap items-center justify-center gap-x-4 gap-y-1.5 text-xs text-[#737B78]">
        <span>
          {labels.langSummaryPrefix}:{" "}
          <strong className="font-semibold text-[#202522]">{selectedUiLangName}</strong>
        </span>
        <span>
          {labels.speechSummaryPrefix}:{" "}
          <strong className="font-semibold text-[#202522]">{speechLangLabel}</strong>
        </span>
        <span className="inline-flex items-center gap-1">
          <span
            aria-hidden="true"
            className={`w-2 h-2 rounded-full ${
              micSupported ? "bg-[#27845A]" : "bg-[#D99A2B]"
            }`}
          />
          <span>
            {micSupported ? labels.micReadyLabel : labels.micUnavailableLabel}
          </span>
        </span>
      </div>

      <p className="inline-flex items-center gap-1.5 text-xs text-[#737B78] text-center">
        <ShieldCheck className="w-3.5 h-3.5 text-[#145B57] shrink-0" aria-hidden="true" />
        <span>{labels.privacyNote}</span>
      </p>
    </div>
  );
};
