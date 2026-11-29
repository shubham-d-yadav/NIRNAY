"use client";

import React, { useId } from "react";
import { AlertCircle, Check } from "lucide-react";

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
  /** Optional 5-band levels (0..1) mapped directly to the subtle 5 bars inside the indirect N */
  bandLevels?: [number, number, number, number, number];
  isListening?: boolean;
  isSpeaking?: boolean;
  disabled?: boolean;
  size?: "md" | "lg";
  ariaLabel?: string;
  onClick?: () => void;
}

/**
 * NIRNAYVoiceOrb — Sculptural 3D luminous fluid orb in NIRNAY's Deep Teal & Burnt Orange palette,
 * embedding the NIRNAY 'N' silhouette and 5-bar waveform indirectly within flowing glass light folds.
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
  const uid = useId().replace(/:/g, "");
  const clampedLevel = Math.max(0, Math.min(1, audioLevel));

  const orbPx = size === "lg" ? 176 : 124;

  // Dynamic waveform bar heights driven strictly by real audio when listening/speaking
  const baseHeights = [10, 17, 25, 17, 10];
  const barXPositions = [95, 102.5, 110, 117.5, 125];
  const centerY = 110;

  const activeBands: [number, number, number, number, number] | null =
    state === "listening" && isListening
      ? bandLevels || [
          clampedLevel * 0.6,
          clampedLevel * 0.85,
          clampedLevel,
          clampedLevel * 0.85,
          clampedLevel * 0.6,
        ]
      : state === "speaking" && isSpeaking
      ? bandLevels || [
          clampedLevel * 0.58,
          clampedLevel * 0.88,
          clampedLevel,
          clampedLevel * 0.86,
          clampedLevel * 0.58,
        ]
      : null;

  const barHeights = baseHeights.map((base, idx) => {
    if (!activeBands) return base;
    const lvl = Math.max(0, Math.min(1, activeBands[idx] ?? 0));
    return Math.round(7 + lvl * (idx === 2 ? 30 : idx === 1 || idx === 3 ? 23 : 16));
  });

  // Subtle physical scale reaction to real audio energy
  const dynamicScale =
    state === "listening" && isListening
      ? 1 + clampedLevel * 0.05
      : state === "speaking" && isSpeaking
      ? 1 + clampedLevel * 0.032
      : 1;

  // Volumetric glow boost on real activity
  const energyGlow =
    state === "listening" && isListening
      ? 0.25 + clampedLevel * 0.75
      : state === "speaking" && isSpeaking
      ? 0.35 + clampedLevel * 0.65
      : state === "processing"
      ? 0.45
      : 0.15;

  const defaultAriaLabel =
    ariaLabel ||
    (state === "listening"
      ? "Listening. Tap to stop speaking."
      : state === "speaking"
      ? "NIRNAY is speaking. Tap to interrupt."
      : state === "processing"
      ? "Understanding your situation."
      : "Tap to speak to NIRNAY");

  // Unique SVG gradient & filter IDs
  const clipSphere = `orb-clip-${uid}`;
  const bgGrad = `orb-bg-${uid}`;
  const tealFoldGrad = `orb-teal-${uid}`;
  const orangeGlowGrad = `orb-orange-${uid}`;
  const rimGrad = `orb-rim-${uid}`;
  const pillarGrad = `orb-pillar-${uid}`;
  const blurSoft = `orb-blur-soft-${uid}`;
  const blurMed = `orb-blur-med-${uid}`;
  const blurFine = `orb-blur-fine-${uid}`;

  // Rim tint adapts respectfully to error / completed / active states
  const rimStartColor =
    state === "error"
      ? "#F87171"
      : state === "completed"
      ? "#34D399"
      : state === "speaking"
      ? "#FFB37B"
      : "#7FF7EA";

  const rimEndColor =
    state === "error"
      ? "#C83E3E"
      : state === "completed"
      ? "#27845A"
      : "#FF7426";

  return (
    <div className="relative inline-flex items-center justify-center">
      {/* Subtle grounded ambient halo under the sphere */}
      <div
        aria-hidden="true"
        className="absolute rounded-full pointer-events-none transition-opacity duration-300"
        style={{
          width: orbPx * 0.88,
          height: orbPx * 0.88,
          background:
            state === "error"
              ? "radial-gradient(circle, rgba(200,62,62,0.22) 0%, transparent 72%)"
              : state === "speaking"
              ? "radial-gradient(circle, rgba(255,116,38,0.28) 0%, rgba(15,118,110,0.14) 58%, transparent 76%)"
              : "radial-gradient(circle, rgba(15,118,110,0.24) 0%, rgba(255,116,38,0.16) 58%, transparent 78%)",
          filter: "blur(14px)",
          transform: `translateY(8px) scale(${1 + energyGlow * 0.14})`,
          opacity: 0.72 + energyGlow * 0.28,
        }}
      />

      {/* Expanding outer ring — active listening */}
      {state === "listening" && isListening && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border border-[#0F766E]/50 nirnay-ring-listening pointer-events-none"
          style={{ width: orbPx + 14, height: orbPx + 14 }}
        />
      )}

      {/* Amplitude-reactive Burnt Orange aura when speech is heard */}
      {state === "listening" && isListening && clampedLevel > 0.03 && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border border-[#FF7426]/70 pointer-events-none transition-transform duration-100"
          style={{
            width: orbPx + 4,
            height: orbPx + 4,
            transform: `scale(${1 + clampedLevel * 0.15})`,
            opacity: 0.3 + clampedLevel * 0.65,
          }}
        />
      )}

      {/* Inward ring — processing */}
      {state === "processing" && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border border-[#0F766E]/50 nirnay-ring-processing pointer-events-none"
          style={{ width: orbPx + 14, height: orbPx + 14 }}
        />
      )}

      {/* Single subtle ring — clarification */}
      {state === "clarification" && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border border-[#FF7426]/60 nirnay-ring-clarify pointer-events-none"
          style={{ width: orbPx + 12, height: orbPx + 12 }}
        />
      )}

      {/* Interactive Luminous 3D Sphere */}
      <button
        type="button"
        onClick={onClick}
        disabled={disabled || state === "processing"}
        aria-label={defaultAriaLabel}
        aria-pressed={state === "listening" || state === "speaking"}
        className={`relative z-10 rounded-full p-0 border-0 bg-transparent cursor-pointer focus-visible:ring-4 focus-visible:ring-[#145B57]/40 disabled:cursor-wait ${
          state === "idle" ? "nirnay-orb-idle" : ""
        }`}
        style={{
          width: orbPx,
          height: orbPx,
          transform:
            state === "listening" || state === "speaking"
              ? `scale(${dynamicScale.toFixed(3)})`
              : undefined,
          transition: "transform 90ms ease-out",
        }}
      >
        <svg
          width={orbPx}
          height={orbPx}
          viewBox="0 0 220 220"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
          aria-hidden="true"
          className="block w-full h-full drop-shadow-[0_14px_26px_rgba(6,22,22,0.24)]"
        >
          <defs>
            <clipPath id={clipSphere}>
              <circle cx="110" cy="110" r="98" />
            </clipPath>

            {/* Clean dark obsidian core so glowing folds never look muddy */}
            <radialGradient id={bgGrad} cx="52%" cy="28%" r="72%">
              <stop offset="0%" stopColor="#091C1D" />
              <stop offset="52%" stopColor="#040D0E" />
              <stop offset="100%" stopColor="#020506" />
            </radialGradient>

            {/* Pure Jewel Aqua-Teal upper-left fold (matching NIRNAY's crisp teal + bright core highlight) */}
            <linearGradient id={tealFoldGrad} x1="18" y1="86" x2="128" y2="128" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#E6FFFC" stopOpacity="0.98" />
              <stop offset="28%" stopColor="#5FF2E1" stopOpacity="0.95" />
              <stop offset="68%" stopColor="#0D9488" stopOpacity="0.72" />
              <stop offset="100%" stopColor="#041E1E" stopOpacity="0" />
            </linearGradient>

            {/* Pure Vibrant Saffron / Burnt-Orange lower-right fold (cleanly separated from teal) */}
            <linearGradient id={orangeGlowGrad} x1="88" y1="114" x2="188" y2="186" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#FF914D" stopOpacity="0.95" />
              <stop offset="42%" stopColor="#FF5E1A" stopOpacity="0.92" />
              <stop offset="78%" stopColor="#B8320B" stopOpacity="0.55" />
              <stop offset="100%" stopColor="#140604" stopOpacity="0" />
            </linearGradient>

            {/* Indirect 'N' sculptural light silhouette (pure cool teal -> crisp dark gap -> pure warm orange) */}
            <linearGradient id={pillarGrad} x1="48" y1="34" x2="174" y2="178" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#2DD4BF" stopOpacity="0.44" />
              <stop offset="44%" stopColor="#0D9488" stopOpacity="0.28" />
              <stop offset="58%" stopColor="#091E20" stopOpacity="0.06" />
              <stop offset="100%" stopColor="#FF7426" stopOpacity="0.42" />
            </linearGradient>

            {/* Fresnel luminous outer rim */}
            <linearGradient id={rimGrad} x1="26" y1="26" x2="194" y2="194" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor={rimStartColor} stopOpacity="0.96" />
              <stop offset="45%" stopColor="#0D9488" stopOpacity="0.32" />
              <stop offset="58%" stopColor="#0A181A" stopOpacity="0.22" />
              <stop offset="100%" stopColor={rimEndColor} stopOpacity="0.98" />
            </linearGradient>

            <filter id={blurSoft} x="-35%" y="-35%" width="170%" height="170%">
              <feGaussianBlur stdDeviation="12" />
            </filter>
            <filter id={blurMed} x="-30%" y="-30%" width="160%" height="160%">
              <feGaussianBlur stdDeviation="5.5" />
            </filter>
            <filter id={blurFine} x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="1.8" />
            </filter>
          </defs>

          {/* Clipped 3D Luminous Sphere Interior */}
          <g clipPath={`url(#${clipSphere})`}>
            {/* 1. Pure dark obsidian sphere base */}
            <circle cx="110" cy="110" r="98" fill={`url(#${bgGrad})`} />

            {/* 2. Indirect 'N' Continuous Light Ribbon Sculpt (left stem -> diagonal -> right stem) */}
            <path
              d="M54 166 C50 112, 52 54, 66 44 C82 34, 134 128, 152 162 C164 180, 168 106, 164 46"
              stroke={`url(#${pillarGrad})`}
              strokeWidth="24"
              strokeLinecap="round"
              strokeLinejoin="round"
              filter={`url(#${blurMed})`}
              opacity={0.78 + energyGlow * 0.22}
            />

            {/* 3. Pure Burnt-Orange / Saffron Wave sweeping cleanly BELOW the diagonal crease */}
            <path
              d="M72 118 C110 132, 148 134, 198 118 C206 164, 166 204, 118 202 C92 200, 76 164, 72 118 Z"
              fill={`url(#${orangeGlowGrad})`}
              filter={`url(#${blurSoft})`}
              opacity={0.85 + energyGlow * 0.15}
            />

            {/* 4. Pure Jewel Aqua-Teal Light Crest sweeping cleanly ABOVE-LEFT of the diagonal crease */}
            <path
              d="M12 88 C36 68, 74 96, 116 122 C86 144, 42 146, 16 118 Z"
              fill={`url(#${tealFoldGrad})`}
              filter={`url(#${blurMed})`}
              opacity={0.86 + energyGlow * 0.14}
            />

            {/* 5. Crisp Dark Fold Shadow & Bright Specular Crest separating teal & orange cleanly */}
            <path
              d="M32 76 C74 108, 124 134, 186 138"
              stroke="#03090A"
              strokeWidth="4.5"
              strokeLinecap="round"
              filter={`url(#${blurFine})`}
              opacity="0.88"
            />
            <path
              d="M28 72 C72 104, 124 130, 184 134"
              stroke={state === "speaking" ? "#FFD8BE" : "#D6FFF9"}
              strokeWidth="2.8"
              strokeLinecap="round"
              filter={`url(#${blurFine})`}
              opacity={0.75 + energyGlow * 0.25}
            />

            {/* 6. Luminous Glass Edge Rim Glow */}
            <circle
              cx="110"
              cy="110"
              r="95"
              stroke={`url(#${rimGrad})`}
              strokeWidth="5.5"
              filter={`url(#${blurMed})`}
              opacity={0.72 + energyGlow * 0.28}
            />

            {/* 7. Crisp Glass Specular Arcs */}
            <path
              d="M34 72 C46 38, 84 18, 126 22"
              stroke="#D6FFF9"
              strokeWidth="3.5"
              strokeLinecap="round"
              filter={`url(#${blurFine})`}
              opacity="0.45"
            />
            <path
              d="M180 156 C164 186, 126 200, 88 194"
              stroke="#FFA366"
              strokeWidth="3.2"
              strokeLinecap="round"
              filter={`url(#${blurFine})`}
              opacity="0.45"
            />

            {/* 8. Subtle Indirect 5-Bar Waveform nestled inside the diagonal N-fold */}
            <g opacity={state === "idle" ? 0.58 : 0.92}>
              {barXPositions.map((x, idx) => {
                const h = barHeights[idx];
                const y = centerY - h / 2;
                const delayMs =
                  state === "processing" ? `${Math.abs(idx - 2) * 140}ms` : undefined;
                return (
                  <rect
                    key={x}
                    x={x - 2}
                    y={y}
                    width={4}
                    height={h}
                    rx={2}
                    fill="#FFFFFF"
                    className={state === "processing" ? "nirnay-bar-processing" : undefined}
                    style={
                      state === "processing"
                        ? { animationDelay: delayMs }
                        : { transition: "y 85ms ease-out, height 85ms ease-out" }
                    }
                  />
                );
              })}
            </g>
          </g>

          {/* Crisp Outer Fresnel Sphere Rim */}
          <circle
            cx="110"
            cy="110"
            r="98"
            stroke={`url(#${rimGrad})`}
            strokeWidth="2.2"
          />
        </svg>

        {/* Non-color status indicator badges for error & completed */}
        {state === "error" && (
          <span
            aria-hidden="true"
            className="absolute bottom-1 right-1 w-7 h-7 rounded-full bg-[#C83E3E] text-white flex items-center justify-center border-2 border-[#F7F5F0] shadow-xs"
          >
            <AlertCircle className="w-4 h-4" />
          </span>
        )}
        {state === "completed" && (
          <span
            aria-hidden="true"
            className="absolute bottom-1 right-1 w-7 h-7 rounded-full bg-[#27845A] text-white flex items-center justify-center border-2 border-[#F7F5F0] shadow-xs"
          >
            <Check className="w-4 h-4" />
          </span>
        )}
      </button>
    </div>
  );
};
