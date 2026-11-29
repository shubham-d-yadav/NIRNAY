"use client";

import React, { useId } from "react";

export interface NIRNAYMarkProps {
  size?: number;
  className?: string;
  /** Optional normalized heights (0..1) for the 5 central waveform bars */
  barLevels?: [number, number, number, number, number];
  /** Highlight intensity for the burnt-orange orbital swooshes (0..1) */
  accentIntensity?: number;
  /** Whether the bars are in processing inward pulse mode */
  processingPulse?: boolean;
  /** Decorative or accessible title */
  title?: string;
}

/**
 * NIRNAYMark — Exact vector reproduction of the official central NIRNAY symbol:
 * Deep Teal 3D ribbon 'N', five centered white audio waveform bars, and two
 * Burnt Orange orbital arcs. Supports dynamic waveform bar heights for VoiceOrb.
 */
export const NIRNAYMark: React.FC<NIRNAYMarkProps> = ({
  size = 64,
  className = "",
  barLevels,
  accentIntensity = 0,
  processingPulse = false,
  title,
}) => {
  const uid = useId().replace(/:/g, "");
  const gradPillar = `nirnay-pillar-${uid}`;
  const gradRibbon = `nirnay-ribbon-${uid}`;
  const gradOrbit = `nirnay-orbit-${uid}`;

  // Idle canonical waveform heights (matching supplied logo proportions)
  const baseHeights = [18, 30, 44, 30, 18];
  const barXPositions = [92, 102, 112, 122, 132];
  const centerY = 92;

  const computedHeights = baseHeights.map((base, idx) => {
    if (!barLevels) return base;
    const lvl = Math.max(0, Math.min(1, barLevels[idx] ?? 0));
    // Scale smoothly between subtle resting minimum and expressive peak
    return Math.round(10 + lvl * (idx === 2 ? 48 : idx === 1 || idx === 3 ? 38 : 28));
  });

  const orangeOpacity = 0.94 + accentIntensity * 0.06;

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 224 200"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      role={title ? "img" : undefined}
      aria-label={title}
      aria-hidden={title ? undefined : true}
    >
      {title && <title>{title}</title>}
      <defs>
        <linearGradient id={gradPillar} x1="48" y1="24" x2="176" y2="172" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#1B736E" />
          <stop offset="52%" stopColor="#145B57" />
          <stop offset="100%" stopColor="#093634" />
        </linearGradient>

        <linearGradient id={gradRibbon} x1="56" y1="22" x2="168" y2="166" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#1E7D78" />
          <stop offset="48%" stopColor="#145B57" />
          <stop offset="100%" stopColor="#0B3F3C" />
        </linearGradient>

        <linearGradient id={gradOrbit} x1="30" y1="168" x2="196" y2="26" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#D97745" />
          <stop offset="55%" stopColor="#E67E3C" />
          <stop offset="100%" stopColor="#D97745" />
        </linearGradient>
      </defs>

      {/* Left vertical pillar with curved ribbon fold base */}
      <path
        d="M52 46 C52 28, 66 22, 82 32 L82 148 C82 153, 74 157, 65 157 C57 157, 52 152, 52 144 Z"
        fill={`url(#${gradPillar})`}
      />

      {/* Right vertical pillar */}
      <path
        d="M144 36 C144 30, 150 26, 159 26 C168 26, 174 32, 174 42 L174 142 C174 162, 158 172, 144 165 Z"
        fill={`url(#${gradPillar})`}
      />

      {/* Main 3D diagonal ribbon connecting top-left arch to bottom-right bend */}
      <path
        d="M52 50 C52 26, 74 18, 96 34 L168 124 C178 136, 174 158, 156 167 C142 173, 128 167, 118 154 L64 82 C57 72, 52 62, 52 50 Z"
        fill={`url(#${gradRibbon})`}
      />

      {/* Subtle inner fold shadow for dimensional depth */}
      <path
        d="M54 52 C56 42, 66 40, 74 50 L82 61 L82 98 L58 66 C54 61, 53 56, 54 52 Z"
        fill="#082E2C"
        fillOpacity="0.34"
      />
      <path
        d="M144 114 L168 142 C164 156, 154 163, 144 162 Z"
        fill="#082E2C"
        fillOpacity="0.28"
      />

      {/* Lower-left Burnt Orange orbital swoosh */}
      <path
        d="M46 112 C28 136, 26 164, 52 173 C74 180, 102 168, 124 147 C100 162, 72 168, 54 160 C39 153, 39 132, 49 112 Z"
        fill={`url(#${gradOrbit})`}
        opacity={orangeOpacity}
      />

      {/* Upper-right Burnt Orange orbital swoosh */}
      <path
        d="M126 30 C158 14, 194 14, 200 40 C205 64, 176 108, 124 142 C162 108, 187 70, 184 46 C181 26, 154 22, 126 30 Z"
        fill={`url(#${gradOrbit})`}
        opacity={orangeOpacity}
      />

      {/* 5 White Audio Waveform Bars centered inside the diagonal ribbon */}
      {barXPositions.map((x, idx) => {
        const h = computedHeights[idx];
        const y = centerY - h / 2;
        const delayMs = processingPulse ? `${Math.abs(idx - 2) * 140}ms` : undefined;
        return (
          <rect
            key={x}
            x={x}
            y={y}
            width={6}
            height={h}
            rx={3}
            fill="#FFFFFF"
            className={processingPulse ? "nirnay-bar-processing" : undefined}
            style={
              processingPulse
                ? { animationDelay: delayMs }
                : { transition: "y 90ms ease-out, height 90ms ease-out" }
            }
          />
        );
      })}
    </svg>
  );
};
