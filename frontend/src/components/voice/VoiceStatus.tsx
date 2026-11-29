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
  };
}

/**
 * VoiceStatus — Shows live status, error recovery, and editable speech transcript
 * so users always verify or refine what NIRNAY heard.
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
  return (
    <div className="w-full space-y-3" aria-live="polite">
      {/* Status Line */}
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
              : orbState === "listening" || orbState === "processing"
              ? "text-[#145B57]"
              : "text-[#737B78]"
          }`}
        >
          {statusLabel}
        </p>
      </div>

      {/* Error Recovery Banner */}
      {orbState === "error" && errorMessage && (
        <div
          role="alert"
          className="p-3.5 rounded-xl bg-[#FDF0F0] border border-[#C83E3E]/30 text-left space-y-2.5"
        >
          <p className="text-sm text-[#202522] font-medium leading-snug">
            {errorMessage}
          </p>
          <div className="flex flex-wrap items-center gap-2">
            {onRetryMic && (
              <button
                type="button"
                onClick={onRetryMic}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-[#145B57] hover:bg-[#0F4744] text-white text-xs font-semibold transition-colors"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>{labels.retryMic}</span>
              </button>
            )}
            {onOpenTextFallback && (
              <button
                type="button"
                onClick={onOpenTextFallback}
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg border border-[#DDD8CE] bg-white hover:bg-[#F7F5F0] text-[#202522] text-xs font-semibold transition-colors"
              >
                <Edit3 className="w-3.5 h-3.5" />
                <span>{labels.typeInstead}</span>
              </button>
            )}
          </div>
        </div>
      )}

      {/* Live / Editable Speech Transcript Card */}
      {showTranscriptEditor && (
        <div className="p-3.5 rounded-xl bg-white border border-[#DDD8CE] shadow-xs text-left space-y-2">
          <div className="flex items-center justify-between text-xs text-[#737B78]">
            <span className="font-medium text-[#145B57] flex items-center gap-1">
              <Edit3 className="w-3.5 h-3.5" />
              <span>{labels.editTranscript}</span>
            </span>
            {orbState === "listening" && (
              <span className="text-[11px]">{labels.autoProceedHint}</span>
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
              placeholder="..."
              className="flex-1 text-sm px-3 py-2 rounded-lg border border-[#DDD8CE] bg-[#F7F5F0]/60 text-[#202522] focus:bg-white"
            />
            <button
              type="button"
              onClick={() => onSubmitTranscript(transcript)}
              disabled={isLoading || !transcript.trim()}
              aria-label={labels.sendTranscript}
              className="px-3.5 py-2 rounded-lg bg-[#D97745] hover:bg-[#C26334] text-white text-sm font-semibold inline-flex items-center gap-1.5 disabled:opacity-45 shrink-0 transition-colors"
            >
              <Send className="w-3.5 h-3.5" />
              <span>{labels.sendTranscript}</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
