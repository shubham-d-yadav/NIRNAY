"use client";

import React, { useState } from "react";
import { Globe, Check, Settings, Clock, ArrowLeft, Phone } from "lucide-react";
import { NIRNAYLogo } from "@/components/brand/NIRNAYLogo";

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
  isEmergencyActive?: boolean;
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
  isEmergencyActive = false,
}) => {
  const [showLangMenu, setShowLangMenu] = useState(false);
  const currentBadge = langOptions.find((l) => l.key === uiLang)?.badge || "Hinglish";

  return (
    <header className="w-full bg-white/95 backdrop-blur-sm border-b border-[#E2DFD7] sticky top-0 z-30">
      <div className="max-w-3xl mx-auto px-3 sm:px-6 py-2 sm:py-2.5 flex items-center justify-between gap-1.5 sm:gap-2">
        {/* Left: Official NIRNAY Logo or Sub-Screen Back Bar */}
        {showBack && onBack ? (
          <div className="flex items-center gap-2 min-w-0">
            <button
              type="button"
              onClick={onBack}
              className="min-h-[38px] sm:min-h-[42px] px-2.5 sm:px-3 py-1 rounded-lg border border-[#E2DFD7] bg-[#F6F5F1] hover:bg-[#EAF1F0] text-[#161A19] text-xs sm:text-sm font-semibold inline-flex items-center gap-1 transition-colors shrink-0"
              aria-label={backLabel}
            >
              <ArrowLeft className="w-4 h-4 text-[#0F4C4A]" aria-hidden="true" />
              <span>{backLabel}</span>
            </button>
            {title && (
              <span className="hidden sm:inline text-sm font-semibold text-[#161A19] truncate">
                {title}
              </span>
            )}
          </div>
        ) : (
          <a
            href="#main-content"
            className="inline-flex items-center focus:outline-none rounded-lg shrink-0"
            aria-label="NIRNAY — From Confusion to Clarity."
          >
            <NIRNAYLogo variant="header" />
          </a>
        )}

        {/* Right: Context-aware SOS 112 shortcut, Single Language Selector, History, Settings */}
        <nav aria-label="Primary utility navigation" className="flex items-center gap-1 sm:gap-1.5 shrink-0">
          <a
            href="tel:112"
            aria-label={isEmergencyActive ? "Emergency Call 112" : "Voluntary emergency shortcut 112 (dials only if you tap)"}
            title={isEmergencyActive ? "Emergency Call 112" : "Voluntary SOS 112 shortcut — dials only if you tap"}
            className={
              isEmergencyActive
                ? "min-h-[38px] sm:min-h-[42px] px-2.5 sm:px-3.5 py-1 rounded-lg bg-[#B91C1C] hover:bg-[#991B1B] text-white text-xs sm:text-sm font-bold inline-flex items-center gap-1 whitespace-nowrap transition-colors shrink-0"
                : "min-h-[38px] sm:min-h-[42px] px-2 sm:px-3 py-1 rounded-lg border border-[#D5D1C8] bg-[#F6F5F1] hover:bg-[#EFECE4] text-[#3F4644] text-xs sm:text-sm font-medium inline-flex items-center gap-1 whitespace-nowrap transition-colors shrink-0"
            }
          >
            <Phone className={`w-3.5 h-3.5 sm:w-4 sm:h-4 shrink-0 ${isEmergencyActive ? "" : "text-[#991B1B]"}`} aria-hidden="true" />
            <span className="sm:hidden">112</span>
            <span className="hidden sm:inline">{isEmergencyActive ? "Call 112" : "SOS 112"}</span>
          </a>

          {/* Single Language Dropdown */}
          <div className="relative">
            <button
              type="button"
              onClick={() => setShowLangMenu((v) => !v)}
              aria-haspopup="listbox"
              aria-expanded={showLangMenu}
              aria-label="Language"
              title="Language"
              className="min-h-[38px] sm:min-h-[42px] px-2 sm:px-3 py-1 rounded-lg border border-[#E2DFD7] bg-white hover:bg-[#F6F5F1] text-xs sm:text-sm font-medium text-[#161A19] inline-flex items-center gap-1 transition-colors"
            >
              <Globe className="w-3.5 h-3.5 text-[#0F4C4A] shrink-0" aria-hidden="true" />
              <span className="truncate max-w-[54px] sm:max-w-none">{currentBadge}</span>
            </button>

            {showLangMenu && (
              <div
                role="listbox"
                aria-label="Select interface language"
                className="absolute right-0 top-11 bg-white border border-[#E2DFD7] rounded-xl shadow-lg p-1 z-50 w-44 space-y-0.5"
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
                    className={`w-full text-left px-3 py-2 text-sm rounded-lg transition-colors flex items-center justify-between ${
                      uiLang === opt.key
                        ? "bg-[#EAF1F0] text-[#0F4C4A] font-semibold"
                        : "text-[#161A19] hover:bg-[#F6F5F1]"
                    }`}
                  >
                    <span>{opt.name}</span>
                    {uiLang === opt.key && (
                      <Check className="w-4 h-4 text-[#0F4C4A]" aria-hidden="true" />
                    )}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Incident History */}
          <button
            type="button"
            onClick={onOpenHistory}
            aria-label={historyLabel}
            title={historyLabel}
            className="min-h-[38px] min-w-[38px] sm:min-h-[42px] px-2 sm:px-2.5 py-1 rounded-lg border border-[#E2DFD7] bg-white hover:bg-[#F6F5F1] text-xs sm:text-sm font-medium text-[#161A19] inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            <Clock className="w-4 h-4 text-[#0F4C4A] shrink-0" aria-hidden="true" />
            <span className="hidden md:inline">{historyLabel}</span>
          </button>

          {/* Settings */}
          <button
            type="button"
            onClick={onOpenSettings}
            aria-label={settingsLabel}
            title={settingsLabel}
            className="min-h-[38px] min-w-[38px] sm:min-h-[42px] px-2 sm:px-2.5 py-1 rounded-lg border border-[#E2DFD7] bg-white hover:bg-[#F6F5F1] text-xs sm:text-sm font-medium text-[#161A19] inline-flex items-center justify-center gap-1.5 transition-colors"
          >
            <Settings className="w-4 h-4 text-[#0F4C4A] shrink-0" aria-hidden="true" />
            <span className="hidden md:inline">{settingsLabel}</span>
          </button>
        </nav>
      </div>
    </header>
  );
};
