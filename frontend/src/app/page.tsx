"use client";

import React, { useState, useEffect } from "react";
import { VoiceInputPanel } from "@/components/VoiceInputPanel";
import { DecisionReviewCard } from "@/components/DecisionReviewCard";
import { LedgerTable } from "@/components/LedgerTable";
import { Cpu, Terminal, Shield, Sparkles, ExternalLink, Activity } from "lucide-react";

export default function Home() {
  const [currentDecision, setCurrentDecision] = useState<any>(null);
  const [transactions, setTransactions] = useState<any[]>([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isExecuting, setIsExecuting] = useState(false);
  const [systemStatus, setSystemStatus] = useState<string>("Checking...");

  // Health check on mount
  useEffect(() => {
    fetch("/api/v1/health")
      .then((res) => res.json())
      .then((data) => {
        if (data.status === "healthy") {
          setSystemStatus("Operational");
        }
      })
      .catch(() => setSystemStatus("Local Mode"));

    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    try {
      const res = await fetch("/api/v1/ledger/transactions");
      if (res.ok) {
        const data = await res.json();
        setTransactions(data);
      }
    } catch (e) {
      console.log("No transactions endpoint active or empty.");
    }
  };

  const handleProcessVoice = async (text: string) => {
    setIsProcessing(true);
    try {
      const res = await fetch("/api/v1/voice/process", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text,
          language: "hi-IN",
        }),
      });

      if (!res.ok) {
        const err = await res.json();
        alert(`Parsing Error: ${err.detail || "Unable to parse command."}`);
        return;
      }

      const decisionData = await res.json();
      setCurrentDecision(decisionData);
    } catch (err) {
      alert("Failed to communicate with NIRNAY Labs Engine. Ensure backend is running on :8000.");
    } finally {
      setIsProcessing(false);
    }
  };

  const handleExecuteDecision = async (decisionId: string) => {
    setIsExecuting(true);
    try {
      const res = await fetch("/api/v1/decision/execute", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          decision_id: decisionId,
          confirmed: true,
        }),
      });

      if (res.ok) {
        const result = await res.json();
        // Update decision status
        setCurrentDecision((prev: any) =>
          prev ? { ...prev, status: "EXECUTED" } : null
        );
        // Refresh transactions ledger
        fetchTransactions();
      } else {
        const err = await res.json();
        alert(`Execution Failed: ${err.detail || "Error committing decision."}`);
      }
    } catch (err) {
      alert("Network error during decision execution.");
    } finally {
      setIsExecuting(false);
    }
  };

  return (
    <main className="min-h-screen flex flex-col p-6 md:p-12 max-w-7xl mx-auto space-y-8">
      {/* Top Navigation / Brand Header */}
      <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 pb-6 border-b border-slate-800">
        <div>
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
              <Cpu className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-2xl font-black tracking-tight text-white flex items-center gap-2">
                NIRNAY Labs <span className="text-xs px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 font-mono">v1.0</span>
              </h1>
              <p className="text-xs text-slate-400">
                Voice-First Autonomous Decision & Transaction Operating System
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 text-xs font-mono px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800">
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping" />
            <span className="text-slate-400">Engine:</span>
            <span className="text-emerald-400 font-semibold">{systemStatus}</span>
          </div>

          <a
            href="https://github.com/shubham-d-yadav"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1.5 text-xs text-slate-400 hover:text-white px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 transition-colors"
          >
            <span>shubham-d-yadav</span>
            <ExternalLink className="w-3 h-3" />
          </a>
        </div>
      </header>

      {/* Main Execution Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
        {/* Left Column: Voice Ingestion */}
        <section className="space-y-6">
          <VoiceInputPanel onProcess={handleProcessVoice} isLoading={isProcessing} />

          {/* Architecture Badge */}
          <div className="glass-panel rounded-2xl p-5 text-xs text-slate-400 space-y-2">
            <div className="flex items-center gap-2 text-slate-300 font-semibold uppercase tracking-wider text-[11px]">
              <Shield className="w-4 h-4 text-emerald-400" />
              <span>Deterministic Invariance Guarantee</span>
            </div>
            <p>
              NIRNAY isolates semantic transcription from business execution. Quantities, prices, GST computations, and double-entry debits are evaluated by an invariant state machine with zero LLM hallucination.
            </p>
          </div>
        </section>

        {/* Right Column: Decision Synthesis & Review */}
        <section className="space-y-6">
          <DecisionReviewCard
            decision={currentDecision}
            onExecute={handleExecuteDecision}
            isExecuting={isExecuting}
          />
        </section>
      </div>

      {/* Lower Section: Transaction Ledger */}
      <section className="pt-4">
        <LedgerTable transactions={transactions} />
      </section>

      {/* Footer */}
      <footer className="pt-8 border-t border-slate-800/80 flex flex-col md:flex-row items-center justify-between text-xs text-slate-500 gap-4">
        <p>Built for Scaler x Wispr Flow | Designed & Engineered by Shubham Yadav.</p>
        <div className="flex items-center gap-4 font-mono">
          <span>Clean Architecture</span>
          <span>•</span>
          <span>Zero-Secret Posture</span>
          <span>•</span>
          <span>Indic Speech ASR</span>
        </div>
      </footer>
    </main>
  );
}
