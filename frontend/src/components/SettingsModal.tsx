"use client";

import React from "react";
import { X, Volume2, ShieldCheck, Globe, Mic, Trash2 } from "lucide-react";

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  interfaceLang: string;
  onSelectInterfaceLang: (langKey: string) => void;
  speechLang: string;
  onSelectSpeechLang: (code: string) => void;
  responseLang: string;
  onSelectResponseLang: (langKey: string) => void;
  enableTTS: boolean;
  onToggleTTS: (enabled: boolean) => void;
  onClearHistory: () => void;
}

/**
 * SettingsModal — Provides separate handling for Interface Language,
 * Speech Recognition Language, and Response/Voice Output Language, plus
 * audio playback toggle and privacy controls.
 */
export const SettingsModal: React.FC<SettingsModalProps> = ({
  isOpen,
  onClose,
  interfaceLang,
  onSelectInterfaceLang,
  speechLang,
  onSelectSpeechLang,
  responseLang,
  onSelectResponseLang,
  enableTTS,
  onToggleTTS,
  onClearHistory,
}) => {
  if (!isOpen) return null;

  const uiOptions = [
    { key: "en", label: "English" },
    { key: "hi", label: "हिन्दी (Hindi)" },
    { key: "hinglish", label: "Hinglish" },
    { key: "mr", label: "मराठी (Marathi)" },
    { key: "bn", label: "বাংলা (Bengali)" },
    { key: "ta", label: "தமிழ் (Tamil)" },
  ];

  const speechOptions = [
    { code: "hi-IN", label: "Hindi / Hinglish (hi-IN)" },
    { code: "en-IN", label: "English (India — en-IN)" },
    { code: "mr-IN", label: "Marathi (mr-IN)" },
    { code: "bn-IN", label: "Bengali (bn-IN)" },
    { code: "ta-IN", label: "Tamil (ta-IN)" },
  ];

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Language, Voice and Privacy Settings"
      className="fixed inset-0 z-50 bg-[#202522]/55 flex items-center justify-center p-4"
    >
      <div className="bg-white border border-[#DDD8CE] rounded-2xl max-w-md w-full p-5 sm:p-6 shadow-xl text-[#202522] max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between pb-3 border-b border-[#DDD8CE] mb-4">
          <h3 className="font-bold text-base text-[#145B57]">
            Language, Voice & Privacy
          </h3>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close settings"
            className="p-1.5 rounded-lg text-[#737B78] hover:text-[#202522] hover:bg-[#F7F5F0]"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="space-y-4 text-sm">
          {/* 1. Interface Language */}
          <div>
            <label
              htmlFor="nirnay-ui-lang"
              className="font-semibold text-xs text-[#202522] mb-1.5 flex items-center gap-1.5"
            >
              <Globe className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
              <span>Interface Language</span>
            </label>
            <select
              id="nirnay-ui-lang"
              value={interfaceLang}
              onChange={(e) => onSelectInterfaceLang(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-[#DDD8CE] bg-white text-[#202522] text-sm cursor-pointer"
            >
              {uiOptions.map((l) => (
                <option key={l.key} value={l.key}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>

          {/* 2. Speech Recognition Language */}
          <div>
            <label
              htmlFor="nirnay-speech-lang"
              className="font-semibold text-xs text-[#202522] mb-1.5 flex items-center gap-1.5"
            >
              <Mic className="w-4 h-4 text-[#D97745]" aria-hidden="true" />
              <span>Speech Recognition Language (Microphone)</span>
            </label>
            <select
              id="nirnay-speech-lang"
              value={speechLang}
              onChange={(e) => onSelectSpeechLang(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-[#DDD8CE] bg-white text-[#202522] text-sm cursor-pointer"
            >
              {speechOptions.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label}
                </option>
              ))}
            </select>
            <p className="text-xs text-[#737B78] mt-1">
              Uses browser speech recognition; noisy rooms or heavy code-switching can affect accuracy, and you can edit transcripts anytime.
            </p>
          </div>

          {/* 3. Guidance / Response Language */}
          <div>
            <label
              htmlFor="nirnay-resp-lang"
              className="font-semibold text-xs text-[#202522] mb-1.5 flex items-center gap-1.5"
            >
              <Volume2 className="w-4 h-4 text-[#145B57]" aria-hidden="true" />
              <span>Guidance & Spoken Response Language</span>
            </label>
            <select
              id="nirnay-resp-lang"
              value={responseLang}
              onChange={(e) => onSelectResponseLang(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-[#DDD8CE] bg-white text-[#202522] text-sm cursor-pointer"
            >
              {uiOptions.map((l) => (
                <option key={l.key} value={l.key}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>

          {/* Spoken TTS Toggle */}
          <div className="flex items-center justify-between p-3 rounded-xl bg-[#F7F5F0] border border-[#DDD8CE]">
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
              className="w-4 h-4 accent-[#145B57] cursor-pointer"
            />
          </div>

          {/* Privacy Note */}
          <div className="p-3.5 rounded-xl bg-[#E6F0ED]/65 border border-[#145B57]/15">
            <div className="flex items-center gap-1.5 font-semibold text-xs text-[#145B57] mb-1">
              <ShieldCheck className="w-4 h-4" aria-hidden="true" />
              <span>Privacy & Control</span>
            </div>
            <p className="text-xs text-[#202522] leading-relaxed">
              Raw microphone audio is processed live in your browser and never stored remotely. You always initiate emergency calls and control your saved records.
            </p>
          </div>

          <button
            type="button"
            onClick={() => {
              if (confirm("Delete all stored local incident history?")) {
                onClearHistory();
                onClose();
              }
            }}
            className="w-full min-h-[42px] py-2.5 rounded-xl border border-[#C83E3E]/30 bg-[#FDF0F0] hover:bg-[#FCE2E2] text-[#C83E3E] text-xs font-semibold inline-flex items-center justify-center gap-1.5"
          >
            <Trash2 className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Delete All Local Incident Data</span>
          </button>
        </div>
      </div>
    </div>
  );
};
