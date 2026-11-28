"use client";

import React, { useState, useEffect } from "react";
import {
  Volume2,
  VolumeX,
  RotateCcw,
  HelpCircle,
  ArrowRight,
  ShieldAlert,
  ShieldCheck,
  CheckCircle2
} from "lucide-react";
import { GuidanceResponse } from "@/types/incident";

interface GuidanceCardProps {
  guidance: GuidanceResponse;
  onReply: (reply: string) => void;
  isReplying: boolean;
  selectedLang: string;
  enableTTS: boolean;
}

export const GuidanceCard: React.FC<GuidanceCardProps> = ({
  guidance,
  onReply,
  isReplying,
  selectedLang,
  enableTTS,
}) => {
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [quickReply, setQuickReply] = useState("");

  const speakText = (text: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = selectedLang;
    utterance.rate = 0.95;

    utterance.onstart = () => setIsSpeaking(true);
    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    window.speechSynthesis.speak(utterance);
  };

  const stopSpeaking = () => {
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
    }
  };

  // Speak automatically if TTS enabled
  useEffect(() => {
    if (enableTTS && guidance.spoken_message) {
      speakText(guidance.spoken_message);
    }
    return () => {
      stopSpeaking();
    };
  }, [guidance.spoken_message, enableTTS]);

  const handleSendReply = (e: React.FormEvent) => {
    e.preventDefault();
    if (!quickReply.trim()) return;
    onReply(quickReply.trim());
    setQuickReply("");
  };

  const getUrgencyBadge = () => {
    if (guidance.urgency === "emergency") {
      return (
        <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-red-100 text-red-800 border border-red-300">
          Emergency (Call 112)
        </span>
      );
    }
    if (guidance.urgency === "urgent") {
      return (
        <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-amber-100 text-amber-800 border border-amber-300">
          Urgent Action Required
        </span>
      );
    }
    return (
      <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
        Normal Guidance
      </span>
    );
  };

  const getCategoryTitle = () => {
    switch (guidance.incident_type) {
      case "financial_fraud":
        return "Unauthorized Financial Transaction & Fraud";
      case "lost_phone":
        return "Lost or Stolen Mobile Device";
      case "road_accident":
        return "Road Incident & Safety Emergency";
      default:
        return "Incident Assessment & Guidance";
    }
  };

  return (
    <div className="nirnay-card rounded-2xl p-5 md:p-6 shadow-sm border border-[#E6E4DF]">
      {/* Category & Urgency Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-[#F0EFEA]">
        <div>
          <span className="text-[11px] font-bold text-gray-500 uppercase tracking-wider block">
            Incident Assessment
          </span>
          <h3 className="text-base font-bold text-charcoal-950 mt-0.5">
            {getCategoryTitle()}
          </h3>
        </div>
        <div>{getUrgencyBadge()}</div>
      </div>

      {/* Voice Readout Controls & Message */}
      <div className="mt-4 p-4 rounded-xl bg-[#FAF9F6] border border-[#EBE9E1]">
        <div className="flex items-center justify-between mb-2">
          <span className="text-[11px] font-bold text-burnt-600 uppercase tracking-wider flex items-center gap-1.5">
            <Volume2 className="w-3.5 h-3.5" />
            <span>NIRNAY Guidance</span>
          </span>

          <div className="flex items-center gap-1.5">
            {isSpeaking ? (
              <button
                onClick={stopSpeaking}
                className="px-2 py-1 rounded-md text-[11px] font-medium bg-red-100 text-red-700 hover:bg-red-200 transition-colors flex items-center gap-1"
              >
                <VolumeX className="w-3 h-3" />
                <span>Stop Audio</span>
              </button>
            ) : (
              <button
                onClick={() => speakText(guidance.spoken_message)}
                className="px-2 py-1 rounded-md text-[11px] font-medium bg-gray-200 text-charcoal-800 hover:bg-gray-300 transition-colors flex items-center gap-1"
              >
                <RotateCcw className="w-3 h-3" />
                <span>Repeat Audio</span>
              </button>
            )}
          </div>
        </div>

        <p className="text-sm text-charcoal-900 leading-relaxed font-medium">
          {guidance.message}
        </p>
      </div>

      {/* One Clear Next Action */}
      {guidance.next_action && (
        <div className="mt-4 p-3.5 rounded-xl bg-emerald-50/70 border border-emerald-200/80 flex items-start gap-2.5">
          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
          <div>
            <span className="text-[10px] font-bold text-emerald-800 uppercase tracking-wider block">
              One Next Practical Action
            </span>
            <p className="text-xs font-semibold text-emerald-950 mt-0.5">
              {guidance.next_action}
            </p>
          </div>
        </div>
      )}

      {/* Current Adaptive Question */}
      {guidance.question && (
        <div className="mt-4 pt-4 border-t border-[#F0EFEA]">
          <div className="flex items-center gap-1.5 mb-2">
            <HelpCircle className="w-4 h-4 text-burnt-600" />
            <span className="text-xs font-bold text-charcoal-900">
              Clarification Question:
            </span>
          </div>
          <p className="text-xs text-gray-700 italic mb-3">"{guidance.question}"</p>

          {/* Quick Confirmation Buttons or Input */}
          {guidance.requires_confirmation ? (
            <div className="flex items-center gap-2">
              <button
                onClick={() => onReply("No, I did not authorize this transaction.")}
                disabled={isReplying}
                className="flex-1 py-2 rounded-xl bg-charcoal-950 hover:bg-charcoal-800 text-white text-xs font-bold transition-all disabled:opacity-40"
              >
                No, It Was Unauthorized
              </button>
              <button
                onClick={() => onReply("Yes, I authorized or approved this transaction.")}
                disabled={isReplying}
                className="flex-1 py-2 rounded-xl border border-gray-300 bg-white hover:bg-gray-50 text-charcoal-900 text-xs font-semibold transition-all disabled:opacity-40"
              >
                Yes, I Authorized It
              </button>
            </div>
          ) : (
            <form onSubmit={handleSendReply} className="flex gap-2">
              <input
                type="text"
                value={quickReply}
                onChange={(e) => setQuickReply(e.target.value)}
                placeholder="Type or speak your answer..."
                className="flex-1 text-xs px-3 py-2 rounded-xl border border-gray-300 bg-white text-charcoal-950 focus:outline-none focus:ring-1 focus:ring-burnt-500"
              />
              <button
                type="submit"
                disabled={isReplying || !quickReply.trim()}
                className="px-4 py-2 rounded-xl bg-charcoal-950 hover:bg-charcoal-800 text-white text-xs font-bold flex items-center gap-1 disabled:opacity-40"
              >
                <span>Reply</span>
                <ArrowRight className="w-3 h-3" />
              </button>
            </form>
          )}
        </div>
      )}
    </div>
  );
};
