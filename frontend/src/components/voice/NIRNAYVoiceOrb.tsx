"use client";

import React from "react";
import { AlertCircle, Check } from "lucide-react";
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
  /** Optional 5-band levels (0..1) mapped directly to the 5 bars inside the NIRNAY N symbol */
  bandLevels?: [number, number, number, number, number];
  isListening?: boolean;
  isSpeaking?: boolean;
  disabled?: boolean;
  size?: "md" | "lg";
  ariaLabel?: string;
  onClick?: () => void;
}

/**
 * NIRNAYVoiceOrb — Turns the official central NIRNAY symbol into the
 * living, responsive voice interface across all 7 states.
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
  const orbPx = size === "lg" ? 152 : 112;
  const markPx = size === "lg" ? 114 : 84;

  // Derive real bar heights ONLY when actively listening or speaking
  const activeBands: [number, number, number, number, number] | undefined =
    state === "listening" && isListening
      ? bandLevels || [
          clampedLevel * 0.65,
          clampedLevel * 0.85,
          clampedLevel,
          clampedLevel * 0.85,
          clampedLevel * 0.65,
        ]
      : state === "speaking" && isSpeaking
      ? bandLevels || [
          clampedLevel * 0.6,
          clampedLevel * 0.9,
          clampedLevel,
          clampedLevel * 0.88,
          clampedLevel * 0.6,
        ]
      : undefined;

  // Subtle scale proportional to real microphone energy when listening (max ~1.06)
  const dynamicScale =
    state === "listening" && isListening
      ? 1 + clampedLevel * 0.055
      : state === "speaking" && isSpeaking
      ? 1 + clampedLevel * 0.03
      : 1;

  const containerBorderColor =
    state === "error"
      ? "border-[#C83E3E] bg-[#FDF0F0]"
      : state === "listening"
      ? "border-[#145B57] bg-[#E6F0ED]"
      : state === "speaking"
      ? "border-[#D97745] bg-[#FDF6F0]"
      : state === "completed"
      ? "border-[#27845A] bg-[#EBF6F0]"
      : state === "processing"
      ? "border-[#145B57]/60 bg-[#E6F0ED]"
      : "border-[#145B57]/25 bg-[#E6F0ED]/70 hover:bg-[#E6F0ED] hover:border-[#145B57]/50";

  const defaultAriaLabel =
    ariaLabel ||
    (state === "listening"
      ? "Listening. Tap to stop speaking."
      : state === "speaking"
      ? "NIRNAY is speaking. Tap to interrupt."
      : state === "processing"
      ? "Understanding your situation."
      : "Tap to speak to NIRNAY");

  return (
    <div className="relative inline-flex items-center justify-center">
      {/* Expanding outer ring — active listening */}
      {state === "listening" && isListening && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#145B57]/40 nirnay-ring-listening pointer-events-none"
          style={{
            width: orbPx + 18,
            height: orbPx + 18,
          }}
        />
      )}

      {/* Burnt-orange amplitude aura when real mic input is detected */}
      {state === "listening" && isListening && clampedLevel > 0.03 && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#D97745]/60 pointer-events-none transition-transform duration-100"
          style={{
            width: orbPx + 8,
            height: orbPx + 8,
            transform: `scale(${1 + clampedLevel * 0.16})`,
            opacity: 0.25 + clampedLevel * 0.65,
          }}
        />
      )}

      {/* Subtle inward-moving ring — processing */}
      {state === "processing" && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#145B57]/45 nirnay-ring-processing pointer-events-none"
          style={{ width: orbPx + 18, height: orbPx + 18 }}
        />
      )}

      {/* Single subtle pulse — clarification */}
      {state === "clarification" && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#D97745]/50 nirnay-ring-clarify pointer-events-none"
          style={{ width: orbPx + 14, height: orbPx + 14 }}
        />
      )}

      {/* Interactive NIRNAY Symbol Trigger */}
      <button
        type="button"
        onClick={onClick}
        disabled={disabled || state === "processing"}
        aria-label={defaultAriaLabel}
        aria-pressed={state === "listening" || state === "speaking"}
        className={`relative z-10 rounded-full border-2 flex items-center justify-center transition-colors duration-200 shadow-sm cursor-pointer disabled:opacity-75 disabled:cursor-wait ${containerBorderColor} ${
          state === "idle" ? "nirnay-orb-idle" : ""
        }`}
        style={{
          width: orbPx,
          height: orbPx,
          transform:
            state === "listening" || state === "speaking"
              ? `scale(${dynamicScale.toFixed(3)})`
              : undefined,
          transition: "transform 90ms ease-out, background-color 200ms ease, border-color 200ms ease",
        }}
      >
        <NIRNAYMark
          size={markPx}
          barLevels={activeBands}
          accentIntensity={
            state === "listening" || state === "speaking" ? Math.max(0.35, clampedLevel) : 0
          }
          processingPulse={state === "processing"}
        />

        {/* Non-color status indicator badges for error & completed */}
        {state === "error" && (
          <span
            aria-hidden="true"
            className="absolute -bottom-1 -right-1 w-7 h-7 rounded-full bg-[#C83E3E] text-white flex items-center justify-center border-2 border-[#F7F5F0] shadow-xs"
          >
            <AlertCircle className="w-4 h-4" />
          </span>
        )}
        {state === "completed" && (
          <span
            aria-hidden="true"
            className="absolute -bottom-1 -right-1 w-7 h-7 rounded-full bg-[#27845A] text-white flex items-center justify-center border-2 border-[#F7F5F0] shadow-xs"
          >
            <Check className="w-4 h-4" />
          </span>
        )}
      </button>
    </div>
  );
};
