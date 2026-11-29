"use client";

import React from "react";

export interface MainLayoutProps {
  header: React.ReactNode;
  children: React.ReactNode;
  scriptAttr?: "latin" | "devanagari" | "bengali" | "tamil";
  htmlLang?: string;
}

/**
 * MainLayout — Responsive mobile-first container on Warm Ivory (#F7F5F0),
 * scaling cleanly to tablet and desktop without unnecessary decoration.
 */
export const MainLayout: React.FC<MainLayoutProps> = ({
  header,
  children,
  scriptAttr = "latin",
  htmlLang = "en",
}) => {
  return (
    <div
      lang={htmlLang}
      data-script={scriptAttr}
      className="min-h-screen bg-[#F7F5F0] text-[#202522] md:py-6 md:px-4 flex justify-center items-start"
    >
      <div className="w-full max-w-[540px] min-h-screen md:min-h-[780px] bg-white md:rounded-2xl border border-[#DDD8CE] shadow-sm flex flex-col overflow-hidden relative">
        {header}
        <main className="flex-1 flex flex-col justify-between">{children}</main>
      </div>
    </div>
  );
};
