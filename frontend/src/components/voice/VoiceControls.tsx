"use client";

import React, { useState } from "react";
import { Keyboard, ShieldCheck } from "lucide-react";
import type { VoiceOrbState } from "./NIRNAYVoiceOrb";

export interface VoiceControlsProps {
  orbState: VoiceOrbState;
  onPrimaryAction: () => void;
  onToggleTypeInstead: () => void;
  onInterruptSpeaking?: () => void;
  isTypeOpen: boolean;
  labels: {
    tapToSpeak: string;
    tapToStop: string;
    tapToInterrupt: string;
    typeInstead: string;
    privacyShort: string;
    privacyDetailsLabel: string;
    privacySummary: string;
  };
}

/**
 * VoiceControls — Keeps the large centre logo circle as the sole primary mic button,
 * places typing as a small secondary link, and shows a one-line privacy note with Details.
 */
export const VoiceControls: React.FC<VoiceControlsProps> = ({
  orbState,
  onPrimaryAction,
  onToggleTypeInstead,
  onInterruptSpeaking,
  isTypeOpen,
  labels,
}) => {
  const [showPrivacyDetails, setShowPrivacyDetails] = useState(false);

  const isListening = orbState === "listening";
  const isSpeaking = orbState === "speaking";

  return (
    <div className="w-full max-w-md mx-auto flex flex-col items-center space-y-2">
      {/* Compact Mic Cue + Small Secondary Typing Link */}
      <div className="flex flex-wrap items-center justify-center gap-x-3 gap-y-1 text-center">
        {isSpeaking && onInterruptSpeaking ? (
          <button
            type="button"
            onClick={onInterruptSpeaking}
            className="text-xs sm:text-sm font-semibold text-[#D97745] hover:underline"
          >
            {labels.tapToInterrupt}
          </button>
        ) : (
          <button
            type="button"
            onClick={onPrimaryAction}
            disabled={orbState === "processing"}
            className="text-sm font-semibold text-[#145B57] hover:underline disabled:opacity-60"
          >
            {isListening ? labels.tapToStop : labels.tapToSpeak}
          </button>
        )}

        <span className="text-[#E4DED3]" aria-hidden="true">·</span>

        <button
          type="button"
          onClick={onToggleTypeInstead}
          aria-expanded={isTypeOpen}
          className="text-xs sm:text-sm font-medium text-[#737B78] hover:text-[#145B57] underline underline-offset-4 inline-flex items-center gap-1 transition-colors"
        >
          <Keyboard className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
          <span>{labels.typeInstead}</span>
        </button>
      </div>

      {/* One-line privacy note with Details */}
      <div className="w-full flex flex-col items-center">
        <p className="inline-flex items-center justify-center flex-wrap gap-x-1.5 text-xs text-[#737B78] text-center leading-tight">
          <ShieldCheck className="w-3.5 h-3.5 text-[#145B57] shrink-0" aria-hidden="true" />
          <span>{labels.privacyShort}</span>
          <button
            type="button"
            onClick={() => setShowPrivacyDetails((v) => !v)}
            aria-expanded={showPrivacyDetails}
            className="font-semibold text-[#145B57] underline underline-offset-2 hover:text-[#0F4744]"
          >
            {labels.privacyDetailsLabel}
          </button>
        </p>

        {showPrivacyDetails && (
          <p className="mt-1.5 p-2.5 rounded-xl bg-white border border-[#E4DED3] text-xs text-[#737B78] text-left leading-snug max-w-sm">
            {labels.privacySummary}
          </p>
        )}
      </div>
    </div>
  );
};
