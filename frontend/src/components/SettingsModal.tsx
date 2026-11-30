"use client";

import React from "react";
import { X, Volume2, ShieldCheck, Globe, Trash2 } from "lucide-react";

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  interfaceLang: string;
  onSelectInterfaceLang?: (langKey: string) => void;
  speechLang?: string;
  onSelectSpeechLang?: (code: string) => void;
  responseLang?: string;
  onSelectResponseLang?: (langKey: string) => void;
  voiceGender: "female" | "male";
  onSelectVoiceGender: (gender: "female" | "male") => void;
  enableTTS: boolean;
  onToggleTTS: (enabled: boolean) => void;
  onClearHistory: () => void;
}

const LANG_BADGES: Record<string, string> = {
  hinglish: "Hinglish",
  en: "English",
  hi: "हिन्दी",
  mr: "मराठी",
  bn: "বাংলা",
  ta: "தமிழ்",
  gu: "ગુજરાતી",
};

/**
 * SettingsModal — Manages Neural Voice Persona, Spoken Audio toggle,
 * and local privacy controls (language uses the single top selector).
 */
export const SettingsModal: React.FC<SettingsModalProps> = ({
  isOpen,
  onClose,
  interfaceLang,
  voiceGender,
  onSelectVoiceGender,
  enableTTS,
  onToggleTTS,
  onClearHistory,
}) => {
  if (!isOpen) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Language, Voice and Privacy Settings"
      className="fixed inset-0 z-50 bg-[#202522]/55 flex items-center justify-center p-4"
    >
      <div className="bg-white border border-[#E4DED3] rounded-2xl max-w-md w-full p-5 sm:p-6 shadow-xl text-[#202522] max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between pb-3 border-b border-[#E4DED3] mb-4">
          <h3 className="font-semibold text-lg text-[#145B57]">
            Language, Voice & Privacy
          </h3>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close settings"
            className="min-h-[40px] min-w-[40px] p-1.5 rounded-xl text-[#737B78] hover:text-[#202522] hover:bg-[#F7F5F0] inline-flex items-center justify-center"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="space-y-4 text-sm">
          {/* 1. Single Language Selector note */}
          <div className="p-3 rounded-xl bg-[#F7F5F0] border border-[#E4DED3] text-xs text-[#737B78] flex items-center gap-2">
            <Globe className="w-4 h-4 text-[#145B57] shrink-0" aria-hidden="true" />
            <span>Language ({LANG_BADGES[interfaceLang] || "Hinglish"}) is selected from the top header bar (7 Indian languages supported).</span>
          </div>

          {/* 2. Neural Voice Profile */}
          <div>
            <label
              htmlFor="nirnay-voice-profile"
              className="font-semibold text-xs text-[#202522] mb-1.5 flex items-center gap-1.5"
            >
              <Volume2 className="w-4 h-4 text-[#D97745]" aria-hidden="true" />
              <span>Neural Voice Persona</span>
            </label>
            <select
              id="nirnay-voice-profile"
              value={voiceGender}
              onChange={(e) =>
                onSelectVoiceGender(e.target.value === "male" ? "male" : "female")
              }
              className="w-full min-h-[44px] p-2.5 rounded-xl border border-[#E4DED3] bg-white text-[#202522] text-sm cursor-pointer"
            >
              <option value="female">
                Warm &amp; Natural (Swara / Neerja / Aarohi / Dhwani — Recommended)
              </option>
              <option value="male">
                Calm &amp; Composed (Madhur / Prabhat / Manohar / Niranjan)
              </option>
            </select>
          </div>

          {/* Spoken TTS Toggle */}
          <div className="flex items-center justify-between p-3.5 rounded-xl bg-[#F7F5F0] border border-[#E4DED3]">
            <div>
              <span className="font-semibold text-sm text-[#202522] block">
                Spoken Audio Guidance
              </span>
              <span className="text-xs text-[#737B78]">
                Read next action aloud automatically
              </span>
            </div>
            <input
              type="checkbox"
              checked={enableTTS}
              onChange={(e) => onToggleTTS(e.target.checked)}
              aria-label="Enable spoken audio guidance"
              className="w-5 h-5 accent-[#145B57] cursor-pointer"
            />
          </div>

          {/* Accurate Privacy Architecture Disclosure */}
          <div className="p-3.5 rounded-xl bg-[#E6F0ED]/65 border border-[#145B57]/20 space-y-1.5">
            <div className="flex items-center gap-1.5 font-semibold text-xs text-[#145B57]">
              <ShieldCheck className="w-4 h-4" aria-hidden="true" />
              <span>How Audio &amp; Words Are Handled</span>
            </div>
            <ul className="text-xs text-[#202522] leading-relaxed space-y-1 list-disc pl-4">
              <li>
                <strong>Audio Storage:</strong> NIRNAY never records or saves raw audio. Browser speech recognition may transcribe mic voice, and voice responses use neural TTS (or device speech offline).
              </li>
              <li>
                <strong>Session-Isolated Records:</strong> OTPs, PINs, passwords, and card/account numbers are scrubbed first. Active incident text is saved on our server bound only to this browser&apos;s private session token (other browsers cannot view or delete it). If Gemini AI is enabled on the server, scrubbed text may be sent for classification.
              </li>
              <li>
                <strong>Browser-Only History:</strong> Your saved history list is kept in this browser and can be deleted anytime.
              </li>
            </ul>
          </div>

          <button
            type="button"
            onClick={() => {
              if (confirm("Delete your saved history in this browser and clear this session?")) {
                onClearHistory();
                onClose();
              }
            }}
            className="w-full min-h-[44px] py-2.5 rounded-xl border border-[#C83E3E]/30 bg-[#FDF0F0] hover:bg-[#FCE2E2] text-[#C83E3E] text-sm font-semibold inline-flex items-center justify-center gap-1.5"
          >
            <Trash2 className="w-4 h-4" aria-hidden="true" />
            <span>Delete My Browser &amp; Session Data</span>
          </button>
        </div>
      </div>
    </div>
  );
};
