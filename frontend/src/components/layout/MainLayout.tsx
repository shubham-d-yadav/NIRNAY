"use client";

import React from "react";

export interface MainLayoutProps {
  header: React.ReactNode;
  children: React.ReactNode;
  scriptAttr?: "latin" | "devanagari" | "bengali" | "tamil" | "gujarati";
  htmlLang?: string;
}

/**
 * MainLayout — Full-canvas Warm Ivory (#F7F5F0) layout with clean responsive spacing
 * across 360px, 390px, 430px, 662px, 768px, 1024px, and 1440px viewports.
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
      className="min-h-screen bg-[#F6F5F1] text-[#161A19] flex flex-col overflow-x-hidden"
    >
      {header}
      <main
        id="main-content"
        className="flex-1 w-full max-w-2xl mx-auto px-3.5 sm:px-6 py-3.5 sm:py-6 flex flex-col"
      >
        {children}
      </main>
    </div>
  );
};
