"use client";

import React from "react";
import { Keyboard, VolumeX, Mic, Square, ShieldCheck } from "lucide-react";
import type { VoiceOrbState } from "./NIRNAYVoiceOrb";

export interface VoiceControlsProps {
  orbState: VoiceOrbState;
  onPrimaryAction: () => void;
  onToggleTypeInstead: () => void;
  onInterruptSpeaking?: () => void;
  onOpenLanguageSettings?: () => void;
  isTypeOpen: boolean;
  languageLine: string;
  labels: {
    tapToSpeak: string;
    tapToStop: string;
    tapToInterrupt: string;
    typeInstead: string;
    privacySummary: string;
  };
}

/**
 * VoiceControls — Single crisp primary CTA ("Bolne ke liye tap karein") in Deep Teal,
 * neutral outlined secondary CTA ("Type karke batayein"), compact human-friendly language
 * indicator, and an honest, concise privacy note.
 */
export const VoiceControls: React.FC<VoiceControlsProps> = ({
  orbState,
  onPrimaryAction,
  onToggleTypeInstead,
  onInterruptSpeaking,
  onOpenLanguageSettings,
  isTypeOpen,
  languageLine,
  labels,
}) => {
  const isListening = orbState === "listening";
  const isSpeaking = orbState === "speaking";

  return (
    <div className="w-full max-w-xl mx-auto flex flex-col items-center space-y-3.5">
      {/* Primary + Secondary CTAs */}
      <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-center gap-3 w-full">
        {isSpeaking && onInterruptSpeaking ? (
          <button
            type="button"
            onClick={onInterruptSpeaking}
            className="min-h-[48px] px-6 py-3 rounded-xl bg-[#D97745] hover:bg-[#C26334] text-white text-base font-semibold inline-flex items-center justify-center gap-2 whitespace-nowrap transition-colors"
          >
            <VolumeX className="w-4 h-4 shrink-0" aria-hidden="true" />
            <span>{labels.tapToInterrupt}</span>
          </button>
        ) : (
          <button
            type="button"
            onClick={onPrimaryAction}
            disabled={orbState === "processing"}
            className={`min-h-[48px] px-6 py-3 rounded-xl text-base font-semibold inline-flex items-center justify-center gap-2 whitespace-nowrap transition-colors disabled:opacity-60 ${
              isListening
                ? "bg-[#D97745] hover:bg-[#C26334] text-white"
                : "bg-[#145B57] hover:bg-[#0F4744] text-white"
            }`}
          >
            {isListening ? (
              <Square className="w-4 h-4 fill-current shrink-0" aria-hidden="true" />
            ) : (
              <Mic className="w-4 h-4 shrink-0" aria-hidden="true" />
            )}
            <span>{isListening ? labels.tapToStop : labels.tapToSpeak}</span>
          </button>
        )}

        <button
          type="button"
          onClick={onToggleTypeInstead}
          aria-expanded={isTypeOpen}
          className="min-h-[48px] px-6 py-3 rounded-xl border border-[#E4DED3] bg-white hover:bg-[#E6F0ED]/50 text-[#202522] text-base font-semibold inline-flex items-center justify-center gap-2 whitespace-nowrap transition-colors"
        >
          <Keyboard className="w-4 h-4 text-[#145B57] shrink-0" aria-hidden="true" />
          <span>{labels.typeInstead}</span>
        </button>
      </div>

      {/* Compact Human-Friendly Language Indicator (not developer debug fields) */}
      {onOpenLanguageSettings ? (
        <button
          type="button"
          onClick={onOpenLanguageSettings}
          className="text-sm text-[#737B78] hover:text-[#145B57] underline decoration-[#E4DED3] underline-offset-4 transition-colors"
        >
          {languageLine}
        </button>
      ) : (
        <p className="text-sm text-[#737B78] text-center">{languageLine}</p>
      )}

      {/* Honest, Concise Privacy Note */}
      <p className="inline-flex items-start sm:items-center justify-center gap-1.5 text-[13px] text-[#737B78] text-center leading-snug max-w-md px-2">
        <ShieldCheck className="w-4 h-4 text-[#145B57] shrink-0 mt-0.5 sm:mt-0" aria-hidden="true" />
        <span>{labels.privacySummary}</span>
      </p>
    </div>
  );
};
