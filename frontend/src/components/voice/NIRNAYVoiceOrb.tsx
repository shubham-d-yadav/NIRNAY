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
      ? "#E86B6B"
      : state === "completed"
      ? "#4CC38A"
      : state === "speaking"
      ? "#F39A63"
      : "#6AE3D6";

  const rimEndColor =
    state === "error"
      ? "#C83E3E"
      : state === "completed"
      ? "#27845A"
      : "#E6783E";

  return (
    <div className="relative inline-flex items-center justify-center">
      {/* Subtle grounded ambient halo under the sphere */}
      <div
        aria-hidden="true"
        className="absolute rounded-full pointer-events-none transition-opacity duration-300"
        style={{
          width: orbPx * 0.9,
          height: orbPx * 0.9,
          background:
            state === "error"
              ? "radial-gradient(circle, rgba(200,62,62,0.22) 0%, transparent 72%)"
              : state === "speaking"
              ? "radial-gradient(circle, rgba(217,119,69,0.28) 0%, rgba(20,91,87,0.16) 55%, transparent 76%)"
              : "radial-gradient(circle, rgba(20,91,87,0.26) 0%, rgba(217,119,69,0.16) 58%, transparent 78%)",
          filter: "blur(14px)",
          transform: `translateY(8px) scale(${1 + energyGlow * 0.14})`,
          opacity: 0.75 + energyGlow * 0.25,
        }}
      />

      {/* Expanding outer ring — active listening */}
      {state === "listening" && isListening && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border border-[#145B57]/45 nirnay-ring-listening pointer-events-none"
          style={{ width: orbPx + 14, height: orbPx + 14 }}
        />
      )}

      {/* Amplitude-reactive Burnt Orange aura when speech is heard */}
      {state === "listening" && isListening && clampedLevel > 0.03 && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border border-[#D97745]/65 pointer-events-none transition-transform duration-100"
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
          className="absolute rounded-full border border-[#145B57]/50 nirnay-ring-processing pointer-events-none"
          style={{ width: orbPx + 14, height: orbPx + 14 }}
        />
      )}

      {/* Single subtle ring — clarification */}
      {state === "clarification" && (
        <span
          aria-hidden="true"
          className="absolute rounded-full border border-[#D97745]/55 nirnay-ring-clarify pointer-events-none"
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
          className="block w-full h-full drop-shadow-[0_12px_24px_rgba(12,48,45,0.22)]"
        >
          <defs>
            <clipPath id={clipSphere}>
              <circle cx="110" cy="110" r="98" />
            </clipPath>

            {/* Deep obsidian-teal interior core */}
            <radialGradient id={bgGrad} cx="35%" cy="28%" r="74%">
              <stop offset="0%" stopColor="#0E3835" />
              <stop offset="48%" stopColor="#051817" />
              <stop offset="100%" stopColor="#020707" />
            </radialGradient>

            {/* Luminous aqua-teal crest sweep (upper-left of diagonal N-fold) */}
            <linearGradient id={tealFoldGrad} x1="18" y1="66" x2="150" y2="146" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#D7FFF9" stopOpacity="0.98" />
              <stop offset="35%" stopColor="#45D9CA" stopOpacity="0.9" />
              <stop offset="75%" stopColor="#145B57" stopOpacity="0.45" />
              <stop offset="100%" stopColor="#082422" stopOpacity="0.05" />
            </linearGradient>

            {/* Warm burnt-orange volumetric wave (lower-right of diagonal N-fold) */}
            <linearGradient id={orangeGlowGrad} x1="56" y1="92" x2="196" y2="182" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#FF9757" stopOpacity="0.96" />
              <stop offset="45%" stopColor="#D97745" stopOpacity="0.9" />
              <stop offset="100%" stopColor="#4A1708" stopOpacity="0.2" />
            </linearGradient>

            {/* Indirect 'N' sculptural light ribbon gradient */}
            <linearGradient id={pillarGrad} x1="48" y1="30" x2="174" y2="184" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor="#5BE8D9" stopOpacity="0.46" />
              <stop offset="50%" stopColor="#1D7D77" stopOpacity="0.34" />
              <stop offset="100%" stopColor="#F58642" stopOpacity="0.44" />
            </linearGradient>

            {/* Fresnel luminous outer rim */}
            <linearGradient id={rimGrad} x1="28" y1="28" x2="192" y2="192" gradientUnits="userSpaceOnUse">
              <stop offset="0%" stopColor={rimStartColor} stopOpacity="0.96" />
              <stop offset="46%" stopColor="#26918A" stopOpacity="0.42" />
              <stop offset="100%" stopColor={rimEndColor} stopOpacity="0.96" />
            </linearGradient>

            <filter id={blurSoft} x="-35%" y="-35%" width="170%" height="170%">
              <feGaussianBlur stdDeviation="14" />
            </filter>
            <filter id={blurMed} x="-30%" y="-30%" width="160%" height="160%">
              <feGaussianBlur stdDeviation="6.5" />
            </filter>
            <filter id={blurFine} x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur stdDeviation="2" />
            </filter>
          </defs>

          {/* Clipped 3D Luminous Sphere Interior */}
          <g clipPath={`url(#${clipSphere})`}>
            {/* 1. Deep obsidian-teal sphere base */}
            <circle cx="110" cy="110" r="98" fill={`url(#${bgGrad})`} />

            {/* 2. Indirect 'N' Continuous Light Ribbon Sculpt (left stem -> diagonal -> right stem) */}
            <path
              d="M54 166 C50 112, 52 54, 66 44 C82 34, 134 128, 152 162 C164 180, 168 106, 164 46"
              stroke={`url(#${pillarGrad})`}
              strokeWidth="26"
              strokeLinecap="round"
              strokeLinejoin="round"
              filter={`url(#${blurMed})`}
              opacity={0.72 + energyGlow * 0.28}
            />

            {/* 3. Volumetric Burnt-Orange Wave Pool beneath diagonal crest */}
            <path
              d="M32 94 C78 122, 130 142, 200 124 C208 168, 166 206, 112 206 C64 206, 38 168, 32 94 Z"
              fill={`url(#${orangeGlowGrad})`}
              filter={`url(#${blurSoft})`}
              opacity={0.78 + energyGlow * 0.22}
            />

            {/* 4. Luminous Aqua-Teal Fluid Light Crest sweeping along upper-left of diagonal N-fold */}
            <path
              d="M12 94 C44 68, 92 102, 152 135 C118 152, 64 134, 22 114 Z"
              fill={`url(#${tealFoldGrad})`}
              filter={`url(#${blurMed})`}
              opacity={0.82 + energyGlow * 0.18}
            />

            {/* 5. Sculpted Diagonal Ribbon Crease + Specular Ridge (forms the crisp 3D fold) */}
            <path
              d="M34 75 C74 107, 122 135, 186 141"
              stroke="#020B0A"
              strokeWidth="5.5"
              strokeLinecap="round"
              filter={`url(#${blurFine})`}
              opacity="0.78"
            />
            <path
              d="M28 71 C72 103, 122 131, 184 137"
              stroke={state === "speaking" ? "#FFE0CA" : "#D6FFF9"}
              strokeWidth="3.2"
              strokeLinecap="round"
              filter={`url(#${blurFine})`}
              opacity={0.68 + energyGlow * 0.32}
            />

            {/* 6. Sweeping Inner Edge Rim Glow (glass curvature highlight) */}
            <circle
              cx="110"
              cy="110"
              r="95"
              stroke={`url(#${rimGrad})`}
              strokeWidth="6.5"
              filter={`url(#${blurMed})`}
              opacity={0.68 + energyGlow * 0.3}
            />

            {/* 7. Delicate Upper-Left & Lower-Right Glass Specular Arcs */}
            <path
              d="M40 62 C56 32, 96 18, 136 25"
              stroke="#FFFFFF"
              strokeWidth="4"
              strokeLinecap="round"
              filter={`url(#${blurMed})`}
              opacity="0.38"
            />
            <path
              d="M178 158 C162 186, 124 200, 86 194"
              stroke="#FFB68A"
              strokeWidth="3.5"
              strokeLinecap="round"
              filter={`url(#${blurMed})`}
              opacity="0.34"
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
