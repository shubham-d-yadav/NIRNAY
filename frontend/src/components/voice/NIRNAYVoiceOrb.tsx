"use client";

import React from "react";
import { AlertCircle, Check, Mic, Square, Volume2 } from "lucide-react";
import { NIRNAYMark } from "@/components/brand/NIRNAYMark";

export type VoiceOrbState =
  | "idle"
  | "listening"
  | "processing"
  | "speaking"
  | "clarification"
  | "error"
  | "completed";

export interface NIRNAYVoiceOrbProps {
  state: VoiceOrbState;
  /** Real-time normalized microphone or speech amplitude (0..1) */
  audioLevel?: number;
  /** 5-band levels (0..1) animating the 5 white waveform bars inside NIRNAY's N symbol */
  bandLevels?: [number, number, number, number, number];
  isListening?: boolean;
  isSpeaking?: boolean;
  disabled?: boolean;
  size?: "sm" | "md" | "lg";
  ariaLabel?: string;
  onClick?: () => void;
}

/**
 * NIRNAYVoiceOrb — Tactile, crisp NIRNAY circle mic instrument without busy AI glows.
 */
export const NIRNAYVoiceOrb: React.FC<NIRNAYVoiceOrbProps> = ({
  state,
  audioLevel = 0,
  bandLevels,
  isListening = false,
  isSpeaking = false,
  disabled = false,
  size = "lg",
  ariaLabel,
  onClick,
}) => {
  const clampedLevel = Math.max(0, Math.min(1, audioLevel));
  const orbPx = size === "lg" ? 132 : size === "md" ? 84 : 60;
  const markPx = size === "lg" ? 96 : size === "md" ? 62 : 44;

  // Drive the N symbol's 5 central waveform bars strictly from real mic/speech state
  const activeBands: [number, number, number, number, number] | undefined =
    state === "listening" && isListening
      ? bandLevels || [
          clampedLevel * 0.62,
          clampedLevel * 0.85,
          clampedLevel,
          clampedLevel * 0.85,
          clampedLevel * 0.62,
        ]
      : state === "speaking" && isSpeaking
      ? bandLevels || [
          clampedLevel * 0.58,
          clampedLevel * 0.88,
          clampedLevel,
          clampedLevel * 0.86,
          clampedLevel * 0.58,
        ]
      : undefined;

  // Subtle physical scale variation only when audio is actively flowing
  const dynamicScale =
    state === "listening" && isListening
      ? 1 + clampedLevel * 0.045
      : state === "speaking" && isSpeaking
      ? 1 + clampedLevel * 0.03
      : 1;

  const surfaceClass =
    state === "error"
      ? "bg-[#FEF2F2] border-[#B91C1C]"
      : state === "completed"
      ? "bg-[#ECF6F1] border-[#1E744D]"
      : state === "speaking"
      ? "bg-white border-[#C85A2B] ring-4 ring-[#C85A2B]/15"
      : state === "listening"
      ? "bg-white border-[#0F4C4A] ring-4 ring-[#0F4C4A]/15"
      : state === "processing"
      ? "bg-[#EAF1F0] border-[#0F4C4A]"
      : "bg-white border-[#D6D3C9] hover:border-[#0F4C4A]";

  const defaultAriaLabel =
    ariaLabel ||
    (state === "listening"
      ? "Suniye ja raha hai. Stop listening."
      : state === "speaking"
      ? "NIRNAY jawab de raha hai. Tap to interrupt."
      : state === "processing"
      ? "Aapki baat samajh rahe hain."
      : "Bolne ke liye tap karein");

  const badgeSize = size === "sm" ? "w-5 h-5" : "w-7 h-7";
  const iconSize = size === "sm" ? "w-3 h-3" : "w-3.5 h-3.5";

  return (
    <div className="relative inline-flex items-center justify-center">
      {/* Subtle listening pulse ring only while active */}
      {state === "listening" && isListening && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border border-[#0F4C4A]/35 nirnay-ring-listening pointer-events-none"
          style={{ width: orbPx + 14, height: orbPx + 14 }}
        />
      )}

      {/* Clickable NIRNAY Circle Mic Button */}
      <button
        type="button"
        onClick={onClick}
        disabled={disabled || state === "processing"}
        aria-label={defaultAriaLabel}
        aria-pressed={state === "listening" || state === "speaking"}
        className={`relative z-10 rounded-full border-2 flex items-center justify-center transition-all duration-150 cursor-pointer disabled:cursor-wait shadow-xs ${surfaceClass}`}
        style={{
          width: orbPx,
          height: orbPx,
          transform:
            state === "listening" || state === "speaking"
              ? `scale(${dynamicScale.toFixed(3)})`
              : undefined,
        }}
      >
        <NIRNAYMark
          size={markPx}
          barLevels={activeBands}
          accentIntensity={
            state === "listening" || state === "speaking"
              ? Math.max(0.4, clampedLevel)
              : 0
          }
          processingPulse={state === "processing"}
        />

        {/* Crisp corner indicator */}
        {state === "error" ? (
          <span
            aria-hidden="true"
            className={`absolute -bottom-0.5 -right-0.5 ${badgeSize} rounded-full bg-[#B91C1C] text-white flex items-center justify-center border-2 border-[#F6F5F1]`}
          >
            <AlertCircle className={iconSize} />
          </span>
        ) : state === "completed" ? (
          <span
            aria-hidden="true"
            className={`absolute -bottom-0.5 -right-0.5 ${badgeSize} rounded-full bg-[#1E744D] text-white flex items-center justify-center border-2 border-[#F6F5F1]`}
          >
            <Check className={iconSize} />
          </span>
        ) : state === "listening" ? (
          <span
            aria-hidden="true"
            className={`absolute -bottom-0.5 -right-0.5 ${badgeSize} rounded-full bg-[#C85A2B] text-white flex items-center justify-center border-2 border-[#F6F5F1]`}
          >
            <Square className={size === "sm" ? "w-2.5 h-2.5 fill-current" : "w-3 h-3 fill-current"} />
          </span>
        ) : state === "speaking" ? (
          <span
            aria-hidden="true"
            className={`absolute -bottom-0.5 -right-0.5 ${badgeSize} rounded-full bg-[#C85A2B] text-white flex items-center justify-center border-2 border-[#F6F5F1]`}
          >
            <Volume2 className={iconSize} />
          </span>
        ) : (
          <span
            aria-hidden="true"
            className={`absolute -bottom-0.5 -right-0.5 ${badgeSize} rounded-full bg-[#0F4C4A] text-white flex items-center justify-center border-2 border-[#F6F5F1]`}
          >
            <Mic className={iconSize} />
          </span>
        )}
      </button>
    </div>
  );
};
