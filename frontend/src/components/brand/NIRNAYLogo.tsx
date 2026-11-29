"use client";

import React from "react";

export interface NIRNAYLogoProps {
  /** 'full' renders the full supplied lockup with tagline; 'compact' renders smaller header lockup */
  variant?: "full" | "compact";
  className?: string;
}

/**
 * NIRNAYLogo — Renders the official NIRNAY lockup (`public/brand/nirnay-logo.png`),
 * preserving proportions, custom lettering, arrow-A, and "From Confusion to Clarity." tagline.
 */
export const NIRNAYLogo: React.FC<NIRNAYLogoProps> = ({
  variant = "compact",
  className = "",
}) => {
  const heightClass =
    variant === "full"
      ? "h-20 sm:h-24 w-auto"
      : "h-10 sm:h-11 w-auto";

  return (
    <div
      className={`inline-flex items-center select-none p-1 ${className}`}
      aria-label="NIRNAY — From Confusion to Clarity."
    >
      <img
        src="/brand/nirnay-logo.png"
        alt="NIRNAY — From Confusion to Clarity."
        className={`${heightClass} object-contain`}
        draggable={false}
      />
    </div>
  );
};
