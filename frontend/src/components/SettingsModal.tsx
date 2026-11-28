"use client";

import React from "react";
import { X, Volume2, Shield, Globe, Trash2 } from "lucide-react";

interface SettingsModalProps {
  isOpen: boolean;
  onClose: () => void;
  selectedLang: string;
  onSelectLang: (lang: string) => void;
  enableTTS: boolean;
  onToggleTTS: (enabled: boolean) => void;
  onClearHistory: () => void;
}

export const SettingsModal: React.FC<SettingsModalProps> = ({
  isOpen,
  onClose,
  selectedLang,
  onSelectLang,
  enableTTS,
  onToggleTTS,
  onClearHistory,
}) => {
  if (!isOpen) return null;

  const languages = [
    { code: "hi-IN", label: "हिन्दी (Hindi)" },
    { code: "en-IN", label: "English" },
    { code: "mr-IN", label: "मराठी (Marathi)" },
    { code: "bn-IN", label: "বাংলা (Bengali)" },
    { code: "ta-IN", label: "தமிழ் (Tamil)" },
  ];

  return (
    <div className="fixed inset-0 z-50 bg-charcoal-950/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-white border border-[#E6E4DF] rounded-2xl max-w-md w-full p-6 shadow-2xl relative text-charcoal-900 animate-in fade-in zoom-in-95 duration-150">
        <div className="flex items-center justify-between pb-3 border-b border-gray-200 mb-4">
          <h3 className="font-bold text-base text-charcoal-950">Settings & Privacy</h3>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-gray-500 hover:text-charcoal-900 hover:bg-gray-100 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="space-y-5 text-xs">
          {/* Preferred Language */}
          <div>
            <label className="font-bold text-gray-700 block mb-1.5 flex items-center gap-1.5">
              <Globe className="w-4 h-4 text-gray-500" />
              <span>Preferred Response & Voice Language</span>
            </label>
            <select
              value={selectedLang}
              onChange={(e) => onSelectLang(e.target.value)}
              className="w-full p-2.5 rounded-xl border border-gray-300 bg-white text-charcoal-950 focus:outline-none focus:ring-1 focus:ring-burnt-500 cursor-pointer text-xs"
            >
              {languages.map((l) => (
                <option key={l.code} value={l.code}>
                  {l.label}
                </option>
              ))}
            </select>
          </div>

          {/* Spoken TTS Responses */}
          <div className="flex items-center justify-between p-3 rounded-xl bg-gray-50 border border-gray-200">
            <div className="flex items-center gap-2">
              <Volume2 className="w-4 h-4 text-gray-600" />
              <div>
                <span className="font-bold text-charcoal-950 block">Spoken Audio Guidance</span>
                <span className="text-[11px] text-gray-500">Read responses aloud automatically</span>
              </div>
            </div>
            <input
              type="checkbox"
              checked={enableTTS}
              onChange={(e) => onToggleTTS(e.target.checked)}
              className="w-4 h-4 accent-burnt-600 cursor-pointer"
            />
          </div>

          {/* Privacy Posture Callout */}
          <div className="p-3.5 rounded-xl bg-[#FAF9F6] border border-[#EBE9E1]">
            <div className="flex items-center gap-1.5 font-bold text-charcoal-900 mb-1">
              <Shield className="w-4 h-4 text-emerald-600" />
              <span>NIRNAY Privacy Guarantee</span>
            </div>
            <p className="text-[11px] text-gray-600 leading-relaxed">
              • No raw audio recordings are stored on remote cloud servers.<br />
              • Zero secret keys are needed to run NIRNAY.<br />
              • You maintain full ownership: you can delete single incidents or purge all history at any time.
            </p>
          </div>

          {/* Clear History Button */}
          <div className="pt-2">
            <button
              onClick={() => {
                if (confirm("Are you sure you want to clear all stored incident history?")) {
                  onClearHistory();
                  onClose();
                }
              }}
              className="w-full py-2.5 rounded-xl border border-red-200 bg-red-50 hover:bg-red-100 text-red-700 font-semibold flex items-center justify-center gap-1.5 transition-colors"
            >
              <Trash2 className="w-3.5 h-3.5" />
              <span>Delete All Local Incident Data</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
