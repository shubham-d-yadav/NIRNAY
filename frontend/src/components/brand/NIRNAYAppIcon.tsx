"use client";

import React from "react";
import { NIRNAYMark } from "./NIRNAYMark";

export interface NIRNAYAppIconProps {
  size?: number;
  className?: string;
}

/**
 * NIRNAYAppIcon — Compact square emblem using the central NIRNAY symbol
 * for tight mobile headers, badges, and compact navigation bars.
 */
export const NIRNAYAppIcon: React.FC<NIRNAYAppIconProps> = ({
  size = 40,
  className = "",
}) => {
  return (
    <div
      className={`inline-flex items-center justify-center rounded-xl bg-[#E6F0ED] border border-[#145B57]/20 shadow-xs shrink-0 ${className}`}
      style={{ width: size, height: size }}
      aria-label="NIRNAY"
    >
      <NIRNAYMark size={Math.round(size * 0.8)} />
    </div>
  );
};
