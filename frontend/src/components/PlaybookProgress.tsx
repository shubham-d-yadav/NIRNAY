"use client";

import React, { useState } from "react";
import { Check, ExternalLink, ShieldCheck, FileText, AlertTriangle } from "lucide-react";
import { PlaybookStep, SourceReference } from "@/types/incident";

interface PlaybookProgressProps {
  incidentId: string;
  steps: PlaybookStep[];
  currentStepNumber: number;
  completedSteps: number[];
  onToggleStep: (stepNumber: number) => void;
  sources: SourceReference[];
  onOpenDraft: (draftType: string) => void;
  incidentType: string;
}

export const PlaybookProgress: React.FC<PlaybookProgressProps> = ({
  incidentId,
  steps,
  currentStepNumber,
  completedSteps,
  onToggleStep,
  sources,
  onOpenDraft,
  incidentType,
}) => {
  return (
    <div className="space-y-6">
      {/* Verified Playbook Checklist */}
      <div className="nirnay-card rounded-2xl p-5 md:p-6 shadow-sm border border-[#E6E4DF]">
        <div className="flex items-center justify-between pb-3 border-b border-[#F0EFEA] mb-4">
          <div className="flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-emerald-600" />
            <h4 className="text-sm font-bold text-charcoal-950 uppercase tracking-wide">
              Step-by-Step Response Playbook
            </h4>
          </div>
          <span className="text-xs font-semibold text-gray-500">
            {completedSteps.length} of {steps.length} completed
          </span>
        </div>

        <div className="space-y-3">
          {steps.map((step) => {
            const isCompleted = completedSteps.includes(step.step_number);
            const isCurrent = currentStepNumber === step.step_number;

            return (
              <div
                key={step.step_number}
                className={`p-3.5 rounded-xl border transition-all ${
                  isCompleted
                    ? "bg-gray-50 border-gray-200 opacity-80"
                    : isCurrent
                    ? "bg-[#FAF8F5] border-burnt-500/40 shadow-xs"
                    : "bg-white border-gray-200"
                }`}
              >
                <div className="flex items-start gap-3">
                  <button
                    onClick={() => onToggleStep(step.step_number)}
                    className={`mt-0.5 w-5 h-5 rounded-md flex items-center justify-center shrink-0 transition-colors border ${
                      isCompleted
                        ? "bg-emerald-600 border-emerald-600 text-white"
                        : "border-gray-300 hover:border-gray-400 bg-white"
                    }`}
                    title={isCompleted ? "Mark incomplete" : "Mark step completed"}
                  >
                    {isCompleted && <Check className="w-3.5 h-3.5 stroke-[3]" />}
                  </button>

                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <span className="text-[11px] font-bold text-gray-400 font-mono">
                        Step {step.step_number}
                      </span>
                      {isCurrent && (
                        <span className="text-[10px] font-bold px-1.5 py-0.2 rounded bg-burnt-100 text-burnt-700">
                          Current Action
                        </span>
                      )}
                    </div>
                    <h5
                      className={`text-xs font-bold mt-0.5 ${
                        isCompleted ? "line-through text-gray-500" : "text-charcoal-950"
                      }`}
                    >
                      {step.title}
                    </h5>
                    <p className="text-xs text-gray-600 mt-1 leading-relaxed">
                      {step.description || step.instruction}
                    </p>

                    {(step.warning_note || step.safety_warning) && (
                      <p className="text-[11px] text-amber-700 mt-1.5 font-medium flex items-center gap-1">
                        <AlertTriangle className="w-3 h-3 shrink-0" />
                        <span>{step.warning_note || step.safety_warning}</span>
                      </p>
                    )}

                    {step.portal_url && (
                      <div className="mt-2">
                        <a
                          href={step.portal_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1 text-[11px] font-bold text-burnt-600 hover:text-burnt-700 hover:underline"
                        >
                          <span>Open Official Portal ({step.portal_url})</span>
                          <ExternalLink className="w-3 h-3" />
                        </a>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Document Draft Action Bar */}
        {(incidentType === "financial_fraud" || incidentType === "lost_phone") && (
          <div className="mt-5 pt-4 border-t border-[#F0EFEA] flex flex-wrap items-center justify-between gap-3">
            <div>
              <span className="text-xs font-bold text-charcoal-900 block">
                Official Correspondence Draft
              </span>
              <p className="text-[11px] text-gray-500">
                Organize confirmed details into a legally phrased formal draft.
              </p>
            </div>

            <button
              onClick={() =>
                onOpenDraft(incidentType === "financial_fraud" ? "bank_dispute" : "lost_phone")
              }
              className="px-4 py-2 rounded-xl bg-charcoal-950 hover:bg-charcoal-900 text-white text-xs font-bold flex items-center gap-1.5 shadow transition-all active:scale-95"
            >
              <FileText className="w-3.5 h-3.5" />
              <span>
                {incidentType === "financial_fraud"
                  ? "Generate Bank Dispute Letter"
                  : "Generate Police Intimation Draft"}
              </span>
            </button>
          </div>
        )}
      </div>

      {/* Verified Official Sources Registry */}
      {sources.length > 0 && (
        <div className="nirnay-card rounded-2xl p-5 md:p-6 shadow-sm border border-[#E6E4DF]">
          <h4 className="text-xs font-bold text-gray-700 uppercase tracking-wider mb-3">
            Verified Statutory & Institutional Sources
          </h4>
          <div className="space-y-3">
            {sources.map((s, idx) => (
              <div key={idx} className="p-3 rounded-xl bg-[#FAF9F6] border border-[#EBE9E1] text-xs">
                <div className="flex items-start justify-between gap-2">
                  <a
                    href={s.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="font-bold text-charcoal-950 hover:text-burnt-600 hover:underline inline-flex items-center gap-1"
                  >
                    <span>{s.name}</span>
                    <ExternalLink className="w-3 h-3 text-gray-400" />
                  </a>
                  <span className="text-[10px] text-gray-500 font-mono shrink-0">
                    Verified: {s.last_verified}
                  </span>
                </div>
                <p className="text-[11px] text-gray-600 mt-1">{s.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
