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
  voiceGender: "female" | "male";
  onSelectVoiceGender: (gender: "female" | "male") => void;
  enableTTS: boolean;
  onToggleTTS: (enabled: boolean) => void;
  onClearHistory: () => void;
}

/**
 * SettingsModal — Separately manages Interface Language, Speech Recognition Language,
 * Response/Voice Language, Neural Voice Profile, with an accurate privacy explanation.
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
  voiceGender,
  onSelectVoiceGender,
  enableTTS,
  onToggleTTS,
  onClearHistory,
}) => {
  if (!isOpen) return null;

  const uiOptions = [
    { key: "hinglish", label: "Hinglish" },
    { key: "en", label: "English" },
    { key: "hi", label: "हिन्दी (Hindi)" },
    { key: "mr", label: "मराठी (Marathi)" },
    { key: "bn", label: "বাংলা (Bengali)" },
    { key: "ta", label: "தமிழ் (Tamil)" },
  ];

  const speechOptions = [
    { code: "hi-IN", label: "Hindi (hi-IN — also handles common Hinglish)" },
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
              className="w-full min-h-[44px] p-2.5 rounded-xl border border-[#E4DED3] bg-white text-[#202522] text-sm cursor-pointer"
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
              className="w-full min-h-[44px] p-2.5 rounded-xl border border-[#E4DED3] bg-white text-[#202522] text-sm cursor-pointer"
            >
              {speechOptions.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label}
                </option>
              ))}
            </select>
            <p className="text-xs text-[#737B78] mt-1.5 leading-snug">
              Note: Browser speech engines do not provide a dedicated Hinglish recognizer. Hindi (`hi-IN`) works best for mixed speech, and you can always edit transcripts or type instead.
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
              className="w-full min-h-[44px] p-2.5 rounded-xl border border-[#E4DED3] bg-white text-[#202522] text-sm cursor-pointer"
            >
              {uiOptions.map((l) => (
                <option key={l.key} value={l.key}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>

          {/* 3B. Neural Voice Profile */}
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
                Warm &amp; Natural (Swara / Neerja Expressive / Aarohi — Recommended)
              </option>
              <option value="male">
                Calm &amp; Composed (Madhur / Prabhat / Manohar)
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
              <span>How Audio & Data Are Handled</span>
            </div>
            <ul className="text-xs text-[#202522] leading-relaxed space-y-1 list-disc pl-4">
              <li>
                <strong>Voice &amp; Synthesis:</strong> Mic volume levels are analysed locally in your browser. Speech-to-text uses your browser&apos;s speech engine, and spoken guidance is generated via NIRNAY&apos;s neural TTS endpoint (falling back to device speech if offline).
              </li>
              <li>
                <strong>Audio Storage:</strong> NIRNAY never records or saves raw audio files.
              </li>
              <li>
                <strong>Retained Records:</strong> Written transcripts, confirmed facts, timeline steps, and uploaded photos are stored in your local backend session and can be deleted anytime.
              </li>
            </ul>
          </div>

          <button
            type="button"
            onClick={() => {
              if (confirm("Delete all stored local incident history?")) {
                onClearHistory();
                onClose();
              }
            }}
            className="w-full min-h-[44px] py-2.5 rounded-xl border border-[#C83E3E]/30 bg-[#FDF0F0] hover:bg-[#FCE2E2] text-[#C83E3E] text-sm font-semibold inline-flex items-center justify-center gap-1.5"
          >
            <Trash2 className="w-4 h-4" aria-hidden="true" />
            <span>Delete All Local Incident Data</span>
          </button>
        </div>
      </div>
    </div>
  );
};
