"use client";

import React from "react";
import { AlertCircle, Check, Edit3, Send, RotateCcw } from "lucide-react";
import type { VoiceOrbState } from "./NIRNAYVoiceOrb";

export interface VoiceStatusProps {
  orbState: VoiceOrbState;
  statusLabel: string;
  transcript: string;
  onChangeTranscript: (val: string) => void;
  onSubmitTranscript: (text: string) => void;
  errorMessage?: string | null;
  onRetryMic?: () => void;
  onOpenTextFallback?: () => void;
  showTranscriptEditor: boolean;
  isLoading?: boolean;
  labels: {
    editTranscript: string;
    sendTranscript: string;
    retryMic: string;
    typeInstead: string;
    autoProceedHint: string;
    transcriptPlaceholder: string;
  };
}

/**
 * VoiceStatus — Shows live voice state ONLY when active/error/completed (no redundant
 * idle prompt repetition), clear mic failure recovery, and editable transcript fallback.
 */
export const VoiceStatus: React.FC<VoiceStatusProps> = ({
  orbState,
  statusLabel,
  transcript,
  onChangeTranscript,
  onSubmitTranscript,
  errorMessage,
  onRetryMic,
  onOpenTextFallback,
  showTranscriptEditor,
  isLoading = false,
  labels,
}) => {
  const showActiveStatusLine = orbState !== "idle" && Boolean(statusLabel);

  if (!showActiveStatusLine && !showTranscriptEditor && !errorMessage) {
    return null;
  }

  return (
    <div className="w-full max-w-md mx-auto space-y-3" aria-live="polite">
      {showActiveStatusLine && (
        <div className="flex items-center justify-center gap-2 min-h-[24px]">
          {orbState === "error" && (
            <AlertCircle className="w-4 h-4 text-[#C83E3E] shrink-0" aria-hidden="true" />
          )}
          {orbState === "completed" && (
            <Check className="w-4 h-4 text-[#27845A] shrink-0" aria-hidden="true" />
          )}
          <p
            className={`text-sm font-semibold text-center ${
              orbState === "error"
                ? "text-[#C83E3E]"
                : orbState === "speaking"
                ? "text-[#D97745]"
                : orbState === "completed"
                ? "text-[#27845A]"
                : "text-[#145B57]"
            }`}
          >
            {statusLabel}
          </p>
        </div>
      )}

      {/* Microphone Permission / Unsupported Short Message */}
      {errorMessage && (
        <div
          role="alert"
          className="px-3 py-2 rounded-xl bg-[#FDF0F0] border border-[#C83E3E]/30 flex flex-wrap items-center justify-between gap-2 text-left"
        >
          <p className="text-xs sm:text-sm text-[#C83E3E] font-medium leading-snug inline-flex items-center gap-1.5">
            <AlertCircle className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
            <span>{errorMessage}</span>
          </p>
          {onRetryMic && (
            <button
              type="button"
              onClick={onRetryMic}
              className="text-xs font-semibold text-[#145B57] hover:underline inline-flex items-center gap-1 shrink-0"
            >
              <RotateCcw className="w-3 h-3" aria-hidden="true" />
              <span>{labels.retryMic}</span>
            </button>
          )}
        </div>
      )}

      {/* Editable Live Transcript / Text Fallback Card */}
      {showTranscriptEditor && (
        <div className="p-3.5 rounded-2xl bg-white border border-[#E4DED3] shadow-xs text-left space-y-2">
          <div className="flex items-center justify-between text-xs text-[#737B78]">
            <span className="font-semibold text-[#145B57] inline-flex items-center gap-1.5">
              <Edit3 className="w-3.5 h-3.5" aria-hidden="true" />
              <span>{labels.editTranscript}</span>
            </span>
            {orbState === "listening" && (
              <span>{labels.autoProceedHint}</span>
            )}
          </div>

          <div className="flex items-center gap-2">
            <input
              type="text"
              value={transcript}
              onChange={(e) => onChangeTranscript(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && transcript.trim()) {
                  onSubmitTranscript(transcript);
                }
              }}
              aria-label={labels.editTranscript}
              placeholder={labels.transcriptPlaceholder}
              className="flex-1 min-w-0 text-base px-3 py-2.5 rounded-xl border border-[#E4DED3] bg-[#F7F5F0]/60 text-[#202522] focus:bg-white"
            />
            <button
              type="button"
              onClick={() => onSubmitTranscript(transcript)}
              disabled={isLoading || !transcript.trim()}
              aria-label={labels.sendTranscript}
              className="min-h-[44px] px-4 py-2.5 rounded-xl bg-[#D97745] hover:bg-[#C26334] text-white text-sm font-semibold inline-flex items-center gap-1.5 disabled:opacity-45 shrink-0 transition-colors"
            >
              <Send className="w-4 h-4" aria-hidden="true" />
              <span>{labels.sendTranscript}</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
