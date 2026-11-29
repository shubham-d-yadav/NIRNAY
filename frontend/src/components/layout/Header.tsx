"use client";

import React, { useState } from "react";
import { Globe, Check, Settings, Clock, ArrowLeft } from "lucide-react";
import { NIRNAYLogo } from "@/components/brand/NIRNAYLogo";
import { NIRNAYAppIcon } from "@/components/brand/NIRNAYAppIcon";

export interface LangOption {
  key: string;
  name: string;
  badge: string;
}

export interface HeaderProps {
  uiLang: string;
  langOptions: LangOption[];
  onChangeUiLang: (langKey: string) => void;
  onOpenSettings: () => void;
  onOpenHistory: () => void;
  showBack?: boolean;
  onBack?: () => void;
  backLabel?: string;
  title?: string;
  historyLabel?: string;
  settingsLabel?: string;
}

/**
 * Header — Clean, visually restrained top navigation preserving official
 * NIRNAY logo presence on all viewports without overlapping controls.
 */
export const Header: React.FC<HeaderProps> = ({
  uiLang,
  langOptions,
  onChangeUiLang,
  onOpenSettings,
  onOpenHistory,
  showBack = false,
  onBack,
  backLabel = "Home",
  title,
  historyLabel = "History",
  settingsLabel = "Settings",
}) => {
  const [showLangMenu, setShowLangMenu] = useState(false);
  const currentBadge = langOptions.find((l) => l.key === uiLang)?.badge || "Hinglish";

  return (
    <header className="w-full bg-white border-b border-[#E4DED3] sticky top-0 z-30">
      <div className="max-w-4xl mx-auto px-3 sm:px-6 py-2.5 sm:py-3 flex items-center justify-between gap-2">
        {/* Left: Official NIRNAY Logo or Sub-Screen Back Bar */}
        {showBack && onBack ? (
          <div className="flex items-center gap-2 sm:gap-3 min-w-0">
            <button
              type="button"
              onClick={onBack}
              className="min-h-[44px] px-3 py-1.5 rounded-xl border border-[#E4DED3] bg-[#F7F5F0] hover:bg-[#E6F0ED] text-[#202522] text-sm font-semibold inline-flex items-center gap-1.5 transition-colors shrink-0"
              aria-label={backLabel}
            >
              <ArrowLeft className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
              <span>{backLabel}</span>
            </button>
            <NIRNAYAppIcon size={36} className="hidden sm:inline-flex" />
            {title && (
              <span className="text-sm sm:text-base font-semibold text-[#202522] truncate">
                {title}
              </span>
            )}
          </div>
        ) : (
          <a
            href="#main-content"
            className="inline-flex items-center focus:outline-none rounded-lg"
            aria-label="NIRNAY — From Confusion to Clarity."
          >
            <NIRNAYLogo variant="header" />
          </a>
        )}

        {/* Right: Language Selector, Incident History, Settings */}
        <nav aria-label="Primary utility navigation" className="flex items-center gap-1.5 sm:gap-2 shrink-0">
          {/* Language Dropdown */}
          <div className="relative">
            <button
              type="button"
              onClick={() => setShowLangMenu((v) => !v)}
              aria-haspopup="listbox"
              aria-expanded={showLangMenu}
              aria-label="Interface language"
              title="Interface language"
              className="min-h-[44px] px-2.5 sm:px-3 py-1.5 rounded-xl border border-[#E4DED3] bg-[#F7F5F0] hover:bg-[#E6F0ED] text-xs sm:text-sm font-semibold text-[#202522] inline-flex items-center gap-1.5 transition-colors"
            >
              <Globe className="w-4 h-4 text-[#145B57] shrink-0" aria-hidden="true" />
              <span>{currentBadge}</span>
            </button>

            {showLangMenu && (
              <div
                role="listbox"
                aria-label="Select interface language"
                className="absolute right-0 top-12 bg-white border border-[#E4DED3] rounded-2xl shadow-lg p-1.5 z-50 w-48 space-y-0.5"
              >
                {langOptions.map((opt) => (
                  <button
                    key={opt.key}
                    type="button"
                    role="option"
                    aria-selected={uiLang === opt.key}
                    onClick={() => {
                      onChangeUiLang(opt.key);
                      setShowLangMenu(false);
                    }}
                    className={`w-full text-left px-3 py-2.5 text-sm rounded-xl transition-colors flex items-center justify-between ${
                      uiLang === opt.key
                        ? "bg-[#E6F0ED] text-[#145B57] font-semibold"
                        : "text-[#202522] hover:bg-[#F7F5F0]"
                    }`}
                  >
                    <span>{opt.name}</span>
                    {uiLang === opt.key && (
                      <Check className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
                    )}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Incident History (clear label on >= sm, explicit aria-label & title on mobile) */}
          <button
            type="button"
            onClick={onOpenHistory}
            aria-label={historyLabel}
            title={historyLabel}
            className="min-h-[44px] min-w-[44px] px-2.5 sm:px-3 py-1.5 rounded-xl border border-[#E4DED3] bg-white hover:bg-[#E6F0ED] text-xs sm:text-sm font-semibold text-[#202522] inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            <Clock className="w-4 h-4 text-[#145B57] shrink-0" aria-hidden="true" />
            <span className="hidden md:inline">{historyLabel}</span>
          </button>

          {/* Settings */}
          <button
            type="button"
            onClick={onOpenSettings}
            aria-label={settingsLabel}
            title={settingsLabel}
            className="min-h-[44px] min-w-[44px] px-2.5 sm:px-3 py-1.5 rounded-xl border border-[#E4DED3] bg-white hover:bg-[#E6F0ED] text-xs sm:text-sm font-semibold text-[#202522] inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            <Settings className="w-4 h-4 text-[#145B57] shrink-0" aria-hidden="true" />
            <span className="hidden md:inline">{settingsLabel}</span>
          </button>
        </nav>
      </div>
    </header>
  );
};
