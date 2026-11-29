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
  size?: "md" | "lg";
  ariaLabel?: string;
  onClick?: () => void;
}

/**
 * NIRNAYVoiceOrb — Uses the actual NIRNAY central symbol (Deep Teal 3D 'N',
 * 5 central waveform bars, Burnt Orange orbital swooshes) as the interactive
 * living voice assistant across all 7 real states.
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
  const orbPx = size === "lg" ? 136 : 96;
  const markPx = size === "lg" ? 100 : 70;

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
      ? "bg-[#FDF0F0] border-[#C83E3E]"
      : state === "completed"
      ? "bg-[#EBF6F0] border-[#27845A]"
      : state === "speaking"
      ? "bg-[#FFFFFF] border-[#D97745]"
      : state === "listening"
      ? "bg-[#FFFFFF] border-[#145B57]"
      : state === "processing"
      ? "bg-[#E6F0ED] border-[#145B57]/70"
      : "bg-white border-[#E4DED3] hover:border-[#145B57]/55 hover:bg-[#E6F0ED]/35";

  const defaultAriaLabel =
    ariaLabel ||
    (state === "listening"
      ? "Suniye ja raha hai. Stop listening."
      : state === "speaking"
      ? "NIRNAY jawab de raha hai. Tap to interrupt."
      : state === "processing"
      ? "Aapki baat samajh rahe hain."
      : "Bolne ke liye tap karein");

  return (
    <div className="relative inline-flex items-center justify-center">
      {/* Expanding calm teal ring while listening */}
      {state === "listening" && isListening && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#145B57]/40 nirnay-ring-listening pointer-events-none"
          style={{ width: orbPx + 18, height: orbPx + 18 }}
        />
      )}

      {/* Amplitude-reactive burnt-orange ring when mic picks up real voice */}
      {state === "listening" && isListening && clampedLevel > 0.03 && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#D97745]/75 pointer-events-none transition-transform duration-100"
          style={{
            width: orbPx + 6,
            height: orbPx + 6,
            transform: `scale(${1 + clampedLevel * 0.14})`,
            opacity: 0.3 + clampedLevel * 0.65,
          }}
        />
      )}

      {/* Gentle inward pulse while processing */}
      {state === "processing" && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#145B57]/50 nirnay-ring-processing pointer-events-none"
          style={{ width: orbPx + 16, height: orbPx + 16 }}
        />
      )}

      {/* Warm accent halo during actual speech playback */}
      {state === "speaking" && isSpeaking && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#D97745]/55 pointer-events-none transition-transform duration-100"
          style={{
            width: orbPx + 10,
            height: orbPx + 10,
            transform: `scale(${1 + clampedLevel * 0.1})`,
            opacity: 0.4 + clampedLevel * 0.55,
          }}
        />
      )}

      {/* Single subtle pulse on clarification */}
      {state === "clarification" && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border-2 border-[#D97745]/60 nirnay-ring-clarify pointer-events-none"
          style={{ width: orbPx + 14, height: orbPx + 14 }}
        />
      )}

      {/* Clickable NIRNAY Symbol Trigger (minimum 44x44 CSS px easily exceeded) */}
      <button
        type="button"
        onClick={onClick}
        disabled={disabled || state === "processing"}
        aria-label={defaultAriaLabel}
        aria-pressed={state === "listening" || state === "speaking"}
        className={`relative z-10 rounded-full border-2 flex items-center justify-center transition-colors duration-200 shadow-xs cursor-pointer disabled:cursor-wait ${surfaceClass} ${
          state === "idle" ? "nirnay-orb-idle" : ""
        }`}
        style={{
          width: orbPx,
          height: orbPx,
          transform:
            state === "listening" || state === "speaking"
              ? `scale(${dynamicScale.toFixed(3)})`
              : undefined,
          transition:
            "transform 90ms ease-out, background-color 200ms ease, border-color 200ms ease",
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

        {/* Non-color status & mic indicator badges */}
        {state === "error" ? (
          <span
            aria-hidden="true"
            className="absolute bottom-0.5 right-0.5 w-7 h-7 rounded-full bg-[#C83E3E] text-white flex items-center justify-center border-2 border-[#F7F5F0]"
          >
            <AlertCircle className="w-4 h-4" />
          </span>
        ) : state === "completed" ? (
          <span
            aria-hidden="true"
            className="absolute bottom-0.5 right-0.5 w-7 h-7 rounded-full bg-[#27845A] text-white flex items-center justify-center border-2 border-[#F7F5F0]"
          >
            <Check className="w-4 h-4" />
          </span>
        ) : state === "listening" ? (
          <span
            aria-hidden="true"
            className="absolute bottom-0.5 right-0.5 w-8 h-8 rounded-full bg-[#D97745] text-white flex items-center justify-center border-2 border-[#F7F5F0] shadow-xs"
          >
            <Square className="w-3.5 h-3.5 fill-current" />
          </span>
        ) : state === "speaking" ? (
          <span
            aria-hidden="true"
            className="absolute bottom-0.5 right-0.5 w-8 h-8 rounded-full bg-[#D97745] text-white flex items-center justify-center border-2 border-[#F7F5F0] shadow-xs"
          >
            <Volume2 className="w-4 h-4" />
          </span>
        ) : (
          <span
            aria-hidden="true"
            className="absolute bottom-0.5 right-0.5 w-8 h-8 rounded-full bg-[#145B57] text-white flex items-center justify-center border-2 border-[#F7F5F0] shadow-xs"
          >
            <Mic className="w-4 h-4" />
          </span>
        )}
      </button>
    </div>
  );
};
