"use client";

import React from "react";

export interface NIRNAYLogoProps {
  variant?: "full" | "header";
  className?: string;
}

/**
 * NIRNAYLogo — Official NIRNAY lockup (`public/brand/nirnay-logo.png`),
 * preserving proportions, wordmark, arrow-A, and "From Confusion to Clarity." tagline.
 */
export const NIRNAYLogo: React.FC<NIRNAYLogoProps> = ({
  variant = "header",
  className = "",
}) => {
  const sizeClass =
    variant === "full"
      ? "h-20 sm:h-24 w-auto"
      : "h-10 sm:h-12 md:h-14 w-auto";

  return (
    <div
      className={`inline-flex items-center select-none shrink-0 py-0.5 ${className}`}
    >
      <img
        src="/brand/nirnay-logo.png"
        alt="NIRNAY — From Confusion to Clarity."
        className={`${sizeClass} max-w-[160px] sm:max-w-none object-contain object-left`}
        draggable={false}
      />
    </div>
  );
};
