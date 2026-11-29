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
}

/**
 * Header — Clean brand header using the official NIRNAY logo lockup on Home
 * and compact NIRNAYAppIcon + navigation on sub-screens.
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
}) => {
  const [showLangMenu, setShowLangMenu] = useState(false);
  const currentBadge = langOptions.find((l) => l.key === uiLang)?.badge || "EN";

  return (
    <header className="w-full px-4 sm:px-6 py-3 border-b border-[#DDD8CE] bg-white flex items-center justify-between gap-2 relative z-30">
      {/* Left: Brand Lockup or Back Navigation */}
      {showBack && onBack ? (
        <div className="flex items-center gap-2.5 min-w-0">
          <button
            type="button"
            onClick={onBack}
            className="min-h-[40px] px-2.5 py-1.5 rounded-xl border border-[#DDD8CE] bg-[#F7F5F0] hover:bg-[#E6F0ED] text-[#202522] text-xs font-semibold inline-flex items-center gap-1.5 transition-colors shrink-0"
            aria-label={backLabel}
          >
            <ArrowLeft className="w-4 h-4 text-[#145B57]" />
            <span>{backLabel}</span>
          </button>
          <NIRNAYAppIcon size={34} className="hidden xs:inline-flex" />
          {title && (
            <span className="text-sm font-semibold text-[#202522] truncate">
              {title}
            </span>
          )}
        </div>
      ) : (
        <div className="flex items-center min-w-0">
          <NIRNAYLogo variant="compact" className="hidden sm:inline-flex" />
          <div className="flex sm:hidden items-center gap-2">
            <NIRNAYAppIcon size={36} />
            <div>
              <span className="font-bold text-sm tracking-tight text-[#145B57] block leading-none">
                NIRNAY
              </span>
              <span className="text-[11px] text-[#737B78] block mt-0.5 leading-none">
                From Confusion to Clarity.
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Right: Language Selector + History + Settings */}
      <div className="flex items-center gap-1.5 shrink-0">
        <div className="relative">
          <button
            type="button"
            onClick={() => setShowLangMenu((v) => !v)}
            aria-haspopup="listbox"
            aria-expanded={showLangMenu}
            aria-label="Select interface language"
            className="min-h-[40px] px-2.5 py-1.5 rounded-xl border border-[#DDD8CE] bg-[#F7F5F0] hover:bg-[#E6F0ED] text-xs font-semibold text-[#202522] inline-flex items-center gap-1.5 transition-colors"
          >
            <Globe className="w-3.5 h-3.5 text-[#145B57]" aria-hidden="true" />
            <span>{currentBadge}</span>
          </button>

          {showLangMenu && (
            <div
              role="listbox"
              aria-label="Interface languages"
              className="absolute right-0 top-11 bg-white border border-[#DDD8CE] rounded-2xl shadow-lg p-1.5 z-50 w-44 space-y-0.5"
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
                  className={`w-full text-left px-3 py-2 text-xs rounded-xl transition-colors flex items-center justify-between ${
                    uiLang === opt.key
                      ? "bg-[#E6F0ED] text-[#145B57] font-semibold"
                      : "text-[#202522] hover:bg-[#F7F5F0]"
                  }`}
                >
                  <span>{opt.name}</span>
                  {uiLang === opt.key && (
                    <Check className="w-3.5 h-3.5 text-[#145B57]" aria-hidden="true" />
                  )}
                </button>
              ))}
            </div>
          )}
        </div>

        <button
          type="button"
          onClick={onOpenHistory}
          aria-label="Incident History"
          title="Incident History"
          className="min-h-[40px] min-w-[40px] p-2 rounded-xl border border-[#DDD8CE] bg-white hover:bg-[#E6F0ED] text-[#202522] inline-flex items-center justify-center transition-colors"
        >
          <Clock className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
        </button>

        <button
          type="button"
          onClick={onOpenSettings}
          aria-label="Language & Audio Settings"
          title="Settings"
          className="min-h-[40px] min-w-[40px] p-2 rounded-xl border border-[#DDD8CE] bg-white hover:bg-[#E6F0ED] text-[#202522] inline-flex items-center justify-center transition-colors"
        >
          <Settings className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
        </button>
      </div>
    </header>
  );
};
