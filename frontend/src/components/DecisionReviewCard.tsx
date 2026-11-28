"use client";

import React from "react";
import { CheckCircle2, AlertTriangle, ShieldCheck, ArrowRight, XCircle } from "lucide-react";

interface DecisionReviewCardProps {
  decision: any;
  onExecute: (decisionId: string) => void;
  isExecuting: boolean;
}

export const DecisionReviewCard: React.FC<DecisionReviewCardProps> = ({
  decision,
  onExecute,
  isExecuting,
}) => {
  if (!decision) {
    return (
      <div className="glass-panel rounded-2xl p-8 flex flex-col items-center justify-center text-center text-slate-500 min-h-[300px]">
        <ShieldCheck className="w-12 h-12 mb-3 text-slate-600 stroke-[1.5]" />
        <p className="text-sm font-medium">Awaiting voice command input</p>
        <p className="text-xs text-slate-600 mt-1 max-w-xs">
          Speak or submit a command above to observe real-time entity parsing and deterministic rule verification.
        </p>
      </div>
    );
  }

  const {
    decision_id,
    intent,
    confidence,
    status,
    raw_transcript,
    payload,
    evaluation,
    confirmation_prompt,
    action_hash,
  } = decision;

  const isValid = evaluation?.is_valid;

  return (
    <div
      className={`glass-panel rounded-2xl p-6 shadow-2xl transition-all border ${
        isValid ? "border-emerald-500/30" : "border-red-500/30"
      }`}
    >
      {/* Header Status Bar */}
      <div className="flex items-center justify-between pb-4 border-b border-slate-800">
        <div>
          <div className="flex items-center gap-2">
            <span
              className={`text-xs px-2.5 py-0.5 rounded-md font-semibold tracking-wide ${
                isValid
                  ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20"
                  : "bg-red-500/10 text-red-400 border border-red-500/20"
              }`}
            >
              {status}
            </span>
            <span className="text-xs text-slate-400 font-mono">ID: {decision_id}</span>
          </div>
          <h3 className="text-base font-bold text-white mt-1.5 flex items-center gap-2">
            Intent: <span className="text-emerald-400 font-mono text-sm">{intent}</span>
          </h3>
        </div>

        <div className="text-right">
          <span className="text-xs text-slate-400">Confidence</span>
          <p className="text-sm font-bold text-slate-200">{(confidence * 100).toFixed(0)}%</p>
        </div>
      </div>

      {/* Raw Spoken Input */}
      <div className="mt-4 p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-xs text-slate-300">
        <span className="text-slate-500 block mb-1 font-mono uppercase tracking-wider text-[10px]">
          Raw Acoustic Transcript
        </span>
        "{raw_transcript}"
      </div>

      {/* Structured Domain Entities */}
      <div className="mt-4 grid grid-cols-2 gap-3 text-xs">
        {payload?.counterparty && (
          <div className="p-3 rounded-xl bg-slate-900/40 border border-slate-800">
            <span className="text-slate-500 block text-[10px] uppercase font-mono">Counterparty</span>
            <span className="font-semibold text-slate-200 text-sm">{payload.counterparty}</span>
          </div>
        )}

        {payload?.department && (
          <div className="p-3 rounded-xl bg-slate-900/40 border border-slate-800">
            <span className="text-slate-500 block text-[10px] uppercase font-mono">Civic Department</span>
            <span className="font-semibold text-slate-200 text-sm">{payload.department}</span>
          </div>
        )}

        {payload?.total_amount !== undefined && (
          <div className="p-3 rounded-xl bg-slate-900/40 border border-slate-800">
            <span className="text-slate-500 block text-[10px] uppercase font-mono">Total Stated</span>
            <span className="font-bold text-emerald-400 text-sm">₹{payload.total_amount.toFixed(2)}</span>
          </div>
        )}

        {evaluation?.calculated_balance !== undefined && (
          <div className="p-3 rounded-xl bg-slate-900/40 border border-slate-800">
            <span className="text-slate-500 block text-[10px] uppercase font-mono">Balance Due</span>
            <span className="font-bold text-amber-400 text-sm">₹{evaluation.calculated_balance.toFixed(2)}</span>
          </div>
        )}
      </div>

      {/* Deterministic Rules & Invariant Proofs */}
      <div className="mt-4 pt-3 border-t border-slate-800">
        <span className="text-[10px] uppercase tracking-wider font-mono text-slate-400 block mb-2">
          Deterministic Rule Verification
        </span>
        <div className="space-y-1.5">
          {evaluation?.rules_passed?.map((rule: string) => (
            <div key={rule} className="flex items-center gap-1.5 text-xs text-emerald-400/90 font-mono">
              <CheckCircle2 className="w-3.5 h-3.5 flex-shrink-0 text-emerald-400" />
              <span>{rule}</span>
            </div>
          ))}

          {evaluation?.discrepancies?.map((err: string) => (
            <div key={err} className="flex items-center gap-1.5 text-xs text-red-400 font-mono">
              <XCircle className="w-3.5 h-3.5 flex-shrink-0 text-red-400" />
              <span>{err}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Confirmation & Execution Prompt */}
      {isValid && (
        <div className="mt-5 pt-4 border-t border-slate-800 flex items-center justify-between gap-4">
          <p className="text-xs text-slate-300 font-medium italic flex-1">
            "{confirmation_prompt}"
          </p>

          <button
            onClick={() => onExecute(decision_id)}
            disabled={isExecuting}
            className="px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-semibold text-xs transition-all flex items-center gap-2 disabled:opacity-50"
          >
            <span>{isExecuting ? "Executing..." : "Confirm & Execute"}</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      )}

      {/* Cryptographic Action Fingerprint */}
      {action_hash && (
        <div className="mt-3 text-[10px] font-mono text-slate-500 truncate" title={action_hash}>
          SHA-256: {action_hash}
        </div>
      )}
    </div>
  );
};
