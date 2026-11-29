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
      : "h-8 sm:h-11 w-auto";

  return (
    <div
      className={`inline-flex items-center select-none shrink-0 py-0.5 ${className}`}
    >
      <img
        src="/brand/nirnay-logo.png"
        alt="NIRNAY — From Confusion to Clarity."
        className={`${sizeClass} max-w-[100px] sm:max-w-[180px] object-contain object-left`}
        draggable={false}
      />
    </div>
  );
};
