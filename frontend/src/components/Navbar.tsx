"use client";

import React from "react";
import { Shield, Clock, Settings as SettingsIcon, Globe } from "lucide-react";

interface NavbarProps {
  selectedLang: string;
  onSelectLang: (lang: string) => void;
  onOpenHistory: () => void;
  onOpenSettings: () => void;
  onReset: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  selectedLang,
  onSelectLang,
  onOpenHistory,
  onOpenSettings,
  onReset,
}) => {
  const languages = [
    { code: "hi-IN", label: "हिन्दी (Hindi)" },
    { code: "en-IN", label: "English" },
    { code: "mr-IN", label: "मराठी (Marathi)" },
    { code: "bn-IN", label: "বাংলা (Bengali)" },
    { code: "ta-IN", label: "தமிழ் (Tamil)" },
  ];

  return (
    <header className="w-full border-b border-[#E6E4DF] bg-[#FAF9F6]/90 backdrop-blur sticky top-0 z-30">
      <div className="max-w-4xl mx-auto px-4 h-16 flex items-center justify-between">
        {/* Logo & Tagline */}
        <button
          onClick={onReset}
          className="flex items-center gap-2.5 text-left group transition-transform active:scale-95"
        >
          <div className="w-9 h-9 rounded-xl bg-charcoal-900 text-ivory-50 flex items-center justify-center font-bold text-base shadow-sm">
            नि
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <span className="font-extrabold text-lg text-charcoal-950 tracking-tight">
                NIRNAY
              </span>
              <span className="text-[10px] font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded bg-burnt-500/10 text-burnt-600 border border-burnt-500/20">
                Labs
              </span>
            </div>
            <p className="text-[11px] text-gray-500 font-medium -mt-0.5">
              From Confusion to Clarity
            </p>
          </div>
        </button>

        {/* Action Controls */}
        <div className="flex items-center gap-2">
          {/* Language Selector */}
          <div className="relative flex items-center">
            <Globe className="w-3.5 h-3.5 text-gray-500 absolute left-2.5 pointer-events-none" />
            <select
              value={selectedLang}
              onChange={(e) => onSelectLang(e.target.value)}
              className="text-xs pl-7 pr-3 py-1.5 rounded-lg border border-[#DCDAD4] bg-white text-charcoal-800 font-medium focus:outline-none focus:ring-1 focus:ring-burnt-500 cursor-pointer shadow-2xs hover:bg-[#FAF9F6]"
            >
              {languages.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>

          {/* History */}
          <button
            onClick={onOpenHistory}
            className="p-2 rounded-lg border border-[#DCDAD4] bg-white text-charcoal-800 hover:bg-[#FAF9F6] transition-colors"
            title="Incident History"
          >
            <Clock className="w-4 h-4 text-gray-600" />
          </button>

          {/* Settings */}
          <button
            onClick={onOpenSettings}
            className="p-2 rounded-lg border border-[#DCDAD4] bg-white text-charcoal-800 hover:bg-[#FAF9F6] transition-colors"
            title="Settings & Privacy"
          >
            <SettingsIcon className="w-4 h-4 text-gray-600" />
          </button>
        </div>
      </div>
    </header>
  );
};
