"use client";

import React, { useState, useEffect } from "react";
import { Navbar } from "@/components/Navbar";
import { VoiceInputBar } from "@/components/VoiceInputBar";
import { EmergencyBanner } from "@/components/EmergencyBanner";
import { GuidanceCard } from "@/components/GuidanceCard";
import { PlaybookProgress } from "@/components/PlaybookProgress";
import { EmergencyBriefingModal } from "@/components/EmergencyBriefingModal";
import { DocumentDraftModal } from "@/components/DocumentDraftModal";
import { HistoryDrawer } from "@/components/HistoryDrawer";
import { SettingsModal } from "@/components/SettingsModal";
import { GuidanceResponse, EmergencyCallBriefing, DocumentDraft } from "@/types/incident";
import { ShieldCheck, Sparkles, RefreshCw, AlertCircle, PhoneCall, ArrowRight } from "lucide-react";

export default function Home() {
  const [selectedLang, setSelectedLang] = useState<string>("hi-IN");
  const [enableTTS, setEnableTTS] = useState<boolean>(true);
  const [guidance, setGuidance] = useState<GuidanceResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isReplying, setIsReplying] = useState<boolean>(false);

  // Modals & Drawers
  const [isBriefingOpen, setIsBriefingOpen] = useState<boolean>(false);
  const [briefingData, setBriefingData] = useState<EmergencyCallBriefing | null>(null);

  const [isDraftOpen, setIsDraftOpen] = useState<boolean>(false);
  const [draftData, setDraftData] = useState<DocumentDraft | null>(null);

  const [isHistoryOpen, setIsHistoryOpen] = useState<boolean>(false);
  const [historyList, setHistoryList] = useState<any[]>([]);

  const [isSettingsOpen, setIsSettingsOpen] = useState<boolean>(false);

  // Load history on mount
  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const res = await fetch("/api/v1/incidents/history/all");
      if (res.ok) {
        const data = await res.json();
        setHistoryList(data);
      }
    } catch (err) {
      console.log("History fetch ignored on startup.");
    }
  };

  const handleStartIncident = async (text: string) => {
    setIsLoading(true);
    try {
      const res = await fetch("/api/v1/incidents/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text,
          preferred_language: selectedLang,
        }),
      });

      if (!res.ok) {
        alert("Failed to process incident. Please check if the backend is running.");
        return;
      }

      const data: GuidanceResponse = await res.json();
      setGuidance(data);

      // If emergency escalation, fetch initial briefing
      if (data.requires_emergency_escalation) {
        fetchBriefing(data.incident_id);
      }

      fetchHistory();
    } catch (err) {
      alert("Network error: Could not reach NIRNAY backend server.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleReplyIncident = async (reply: string) => {
    if (!guidance) return;
    setIsReplying(true);
    try {
      const res = await fetch(`/api/v1/incidents/${guidance.incident_id}/reply`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reply }),
      });

      if (!res.ok) {
        alert("Failed to submit reply. Please try again.");
        return;
      }

      const updated: GuidanceResponse = await res.json();
      setGuidance((prev) =>
        prev
          ? {
              ...updated,
              completed_steps: prev.completed_steps || [],
            }
          : updated
      );

      if (updated.requires_emergency_escalation) {
        fetchBriefing(updated.incident_id);
      }

      fetchHistory();
    } catch (err) {
      alert("Network error while submitting reply.");
    } finally {
      setIsReplying(false);
    }
  };

  const handleToggleStep = async (stepNumber: number) => {
    if (!guidance) return;
    try {
      const res = await fetch(
        `/api/v1/incidents/${guidance.incident_id}/steps/${stepNumber}/toggle`,
        { method: "POST" }
      );
      if (res.ok) {
        const data = await res.json();
        setGuidance((prev) =>
          prev ? { ...prev, completed_steps: data.completed_steps } : null
        );
      }
    } catch (err) {
      console.error("Failed to toggle step completion.");
    }
  };

  const fetchBriefing = async (incidentId: string) => {
    try {
      const res = await fetch(`/api/v1/incidents/${incidentId}/briefing`);
      if (res.ok) {
        const data: EmergencyCallBriefing = await res.json();
        setBriefingData(data);
      }
    } catch (err) {
      console.error("Could not fetch emergency briefing.");
    }
  };

  const handleOpenDraft = async (draftType: string) => {
    if (!guidance) return;
    try {
      const res = await fetch(
        `/api/v1/incidents/${guidance.incident_id}/draft/${draftType}`
      );
      if (res.ok) {
        const data: DocumentDraft = await res.json();
        setDraftData(data);
        setIsDraftOpen(true);
      }
    } catch (err) {
      alert("Failed to generate document draft.");
    }
  };

  const handleDeleteIncident = async (id: string) => {
    try {
      const res = await fetch(`/api/v1/incidents/${id}`, { method: "DELETE" });
      if (res.ok) {
        if (guidance?.incident_id === id) {
          setGuidance(null);
        }
        fetchHistory();
      }
    } catch (err) {
      console.error("Failed to delete incident.");
    }
  };

  const handleClearAllHistory = async () => {
    try {
      const res = await fetch("/api/v1/incidents/history/clear", { method: "DELETE" });
      if (res.ok) {
        setGuidance(null);
        fetchHistory();
      }
    } catch (err) {
      console.error("Failed to clear history.");
    }
  };

  const handleResumeIncident = async (id: string) => {
    try {
      const res = await fetch(`/api/v1/incidents/${id}`);
      // Fallback: we can re-evaluate or start
      fetchHistory();
    } catch (err) {
      console.error("Error resuming incident.");
    }
  };

  const resetToHome = () => {
    setGuidance(null);
  };

  return (
    <div className="min-h-screen flex flex-col bg-[#F8F7F4] text-charcoal-900 selection:bg-burnt-500/20 selection:text-burnt-700">
      {/* Top Brand Navigation */}
      <Navbar
        selectedLang={selectedLang}
        onSelectLang={setSelectedLang}
        onOpenHistory={() => setIsHistoryOpen(true)}
        onOpenSettings={() => setIsSettingsOpen(true)}
        onReset={resetToHome}
      />

      {/* Main Container */}
      <main className="flex-1 max-w-4xl w-full mx-auto px-4 py-6 md:py-10 space-y-6">
        {/* State A: Home / No Incident Started */}
        {!guidance ? (
          <div className="space-y-8 py-4 md:py-8 animate-in fade-in duration-200">
            {/* Hero Header */}
            <div className="text-center max-w-xl mx-auto space-y-3">
              <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white border border-[#E6E4DF] text-xs font-semibold text-charcoal-800 shadow-2xs">
                <Sparkles className="w-3.5 h-3.5 text-burnt-600" />
                <span>Voice-First Incident Guidance for India</span>
              </div>
              <h2 className="text-3xl md:text-4xl font-extrabold text-charcoal-950 tracking-tight leading-tight">
                Tell us what happened.
                <span className="block text-burnt-600 font-bold">We'll help with the next step.</span>
              </h2>
              <p className="text-xs md:text-sm text-gray-600 leading-relaxed max-w-md mx-auto">
                Speak naturally in your preferred language. NIRNAY verifies statutory playbooks, prioritizes emergency safety, and guides you one action at a time.
              </p>
            </div>

            {/* Main Microphone Ingestion Bar */}
            <div className="max-w-2xl mx-auto">
              <VoiceInputBar
                onProcess={handleStartIncident}
                isLoading={isLoading}
                selectedLang={selectedLang}
              />
            </div>

            {/* Benchmark Hackathon Demonstration Scenarios */}
            <div className="max-w-2xl mx-auto pt-2">
              <div className="flex items-center justify-between mb-3 px-1">
                <span className="text-xs font-bold text-gray-500 uppercase tracking-wider">
                  Example Scenarios & Audio Benchmarks
                </span>
                <span className="text-[11px] text-gray-400">Tap to test workflow</span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <button
                  onClick={() =>
                    handleStartIncident("Mere account se paise cut gaye hain, maine transaction nahi kiya.")
                  }
                  className="nirnay-card p-3.5 rounded-xl text-left hover:border-burnt-500/50 hover:bg-white transition-all group shadow-2xs"
                >
                  <div className="flex items-center justify-between text-[11px] font-bold text-burnt-600 mb-1">
                    <span>DEMO 1 • Financial Fraud</span>
                    <ArrowRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </div>
                  <p className="text-xs text-charcoal-900 font-medium line-clamp-2">
                    "Mere account se paise cut gaye hain, maine transaction nahi kiya."
                  </p>
                </button>

                <button
                  onClick={() =>
                    handleStartIncident("There has been an accident. Someone is injured.")
                  }
                  className="nirnay-card p-3.5 rounded-xl text-left hover:border-burnt-500/50 hover:bg-white transition-all group shadow-2xs"
                >
                  <div className="flex items-center justify-between text-[11px] font-bold text-red-600 mb-1">
                    <span>DEMO 2 • Road Accident (112)</span>
                    <ArrowRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </div>
                  <p className="text-xs text-charcoal-900 font-medium line-clamp-2">
                    "There has been an accident. Someone is injured."
                  </p>
                </button>

                <button
                  onClick={() =>
                    handleStartIncident("My phone is missing. I am worried someone might access my accounts.")
                  }
                  className="nirnay-card p-3.5 rounded-xl text-left hover:border-burnt-500/50 hover:bg-white transition-all group shadow-2xs"
                >
                  <div className="flex items-center justify-between text-[11px] font-bold text-amber-600 mb-1">
                    <span>DEMO 3 • Lost Phone & CEIR</span>
                    <ArrowRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </div>
                  <p className="text-xs text-charcoal-900 font-medium line-clamp-2">
                    "My phone is missing. I am worried someone might access my accounts."
                  </p>
                </button>

                <button
                  onClick={() =>
                    handleStartIncident("Mera phone lost ho gaya, and I don't know what to do.")
                  }
                  className="nirnay-card p-3.5 rounded-xl text-left hover:border-burnt-500/50 hover:bg-white transition-all group shadow-2xs"
                >
                  <div className="flex items-center justify-between text-[11px] font-bold text-blue-600 mb-1">
                    <span>DEMO 4 • Code-Mixed Speech</span>
                    <ArrowRight className="w-3.5 h-3.5 opacity-0 group-hover:opacity-100 transition-opacity" />
                  </div>
                  <p className="text-xs text-charcoal-900 font-medium line-clamp-2">
                    "Mera phone lost ho gaya, and I don't know what to do."
                  </p>
                </button>
              </div>
            </div>

            {/* Security & Operational Guarantees */}
            <div className="max-w-2xl mx-auto pt-4 border-t border-[#E6E4DF] grid grid-cols-1 sm:grid-cols-3 gap-3 text-center">
              <div className="p-3 bg-white rounded-xl border border-[#E6E4DF] text-xs">
                <span className="font-bold text-charcoal-900 block">No Secret API Keys</span>
                <span className="text-[11px] text-gray-500">Deterministic local execution</span>
              </div>
              <div className="p-3 bg-white rounded-xl border border-[#E6E4DF] text-xs">
                <span className="font-bold text-charcoal-900 block">User In Full Control</span>
                <span className="text-[11px] text-gray-500">No automatic third-party actions</span>
              </div>
              <div className="p-3 bg-white rounded-xl border border-[#E6E4DF] text-xs">
                <span className="font-bold text-charcoal-900 block">Verified Official Sources</span>
                <span className="text-[11px] text-gray-500">RBI, CEIR, Cybercrime 1930, 112</span>
              </div>
            </div>
          </div>
        ) : (
          /* State B: Active Incident View */
          <div className="space-y-6 animate-in fade-in duration-200">
            {/* Top Action Bar */}
            <div className="flex items-center justify-between pb-2 border-b border-[#E6E4DF]">
              <button
                onClick={resetToHome}
                className="text-xs font-semibold text-gray-600 hover:text-charcoal-950 flex items-center gap-1.5 transition-colors"
              >
                <span>← Back to Start</span>
              </button>

              <span className="text-[11px] text-gray-500 font-mono">
                Incident ID: {guidance.incident_id.slice(0, 8)}...
              </span>
            </div>

            {/* Immediate Emergency 112 Banner if Emergency */}
            {guidance.requires_emergency_escalation && (
              <EmergencyBanner onOpenBriefing={() => setIsBriefingOpen(true)} />
            )}

            {/* Core Guidance Card (One Step at a Time) */}
            <GuidanceCard
              guidance={guidance}
              onReply={handleReplyIncident}
              isReplying={isReplying}
              selectedLang={selectedLang}
              enableTTS={enableTTS}
            />

            {/* Adaptive Speech Input Bar */}
            <div className="pt-2">
              <span className="text-[11px] font-bold text-gray-500 uppercase tracking-wider block mb-2 px-1">
                Answer Follow-Up Question or Add Information (Speech or Text)
              </span>
              <VoiceInputBar
                onProcess={handleReplyIncident}
                isLoading={isReplying}
                selectedLang={selectedLang}
                placeholder="Speak or type your answer to the question above..."
              />
            </div>

            {/* Verified Playbook Steps & Sources */}
            <PlaybookProgress
              incidentId={guidance.incident_id}
              steps={guidance.playbook_steps}
              currentStepNumber={guidance.current_step}
              completedSteps={guidance.completed_steps || []}
              onToggleStep={handleToggleStep}
              sources={guidance.source_references}
              onOpenDraft={handleOpenDraft}
              incidentType={guidance.incident_type}
            />
          </div>
        )}
      </main>

      {/* Modals & Drawers */}
      <EmergencyBriefingModal
        briefing={briefingData}
        isOpen={isBriefingOpen}
        onClose={() => setIsBriefingOpen(false)}
      />

      <DocumentDraftModal
        draft={draftData}
        isOpen={isDraftOpen}
        onClose={() => setIsDraftOpen(false)}
      />

      <HistoryDrawer
        isOpen={isHistoryOpen}
        onClose={() => setIsHistoryOpen(false)}
        incidents={historyList}
        onSelectIncident={handleResumeIncident}
        onDeleteIncident={handleDeleteIncident}
        onClearAll={handleClearAllHistory}
      />

      <SettingsModal
        isOpen={isSettingsOpen}
        onClose={() => setIsSettingsOpen(false)}
        selectedLang={selectedLang}
        onSelectLang={setSelectedLang}
        enableTTS={enableTTS}
        onToggleTTS={setEnableTTS}
        onClearHistory={handleClearAllHistory}
      />

      {/* Clean Footer */}
      <footer className="border-t border-[#E6E4DF] bg-white py-6 mt-12 text-center text-xs text-gray-500">
        <div className="max-w-4xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3">
          <p className="font-medium text-charcoal-900">
            NIRNAY — From Confusion to Clarity
          </p>
          <p className="text-[11px] text-gray-400">
            Scaler × Wispr Flow Hackathon • Built with human-crafted clean architecture by Shubham Yadav
          </p>
        </div>
      </footer>
    </div>
  );
}
