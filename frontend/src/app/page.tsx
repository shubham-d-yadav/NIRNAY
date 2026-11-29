"use client";

import React, { useState, useEffect, useRef } from "react";
import {
  Phone,
  Mic,
  MicOff,
  Volume2,
  VolumeX,
  HelpCircle,
  FileText,
  Trash2,
  Camera,
  Edit2,
  Check,
  AlertTriangle,
  ArrowLeft,
  X,
  Upload,
  ExternalLink,
  ChevronRight
} from "lucide-react";
import {
  GuidanceResponse,
  EmergencyCallBriefing,
  DocumentDraft,
  TimelineEvent,
  PlaybookStep
} from "@/types/incident";

export default function Home() {
  // Screen state: 'home' | 'guidance' | 'record'
  const [screen, setScreen] = useState<"home" | "guidance" | "record">("home");

  // Language: 'hi' (हिंदी) or 'en' (English)
  const [lang, setLang] = useState<"hi" | "en">("hi");

  // Incident state
  const [incident, setIncident] = useState<GuidanceResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  // Home Screen Inputs
  const [showTypeInput, setShowTypeInput] = useState<boolean>(false);
  const [inputText, setInputText] = useState<string>("");
  const [isListening, setIsListening] = useState<boolean>(false);
  const [speechRecognition, setSpeechRecognition] = useState<any>(null);

  // Guidance Step States
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [showStuckModal, setShowStuckModal] = useState<boolean>(false);
  const [showDetailInput, setShowDetailInput] = useState<boolean>(false);
  const [detailText, setDetailText] = useState<string>("");

  // Record / Draft / Edit States
  const [showDraftModal, setShowDraftModal] = useState<boolean>(false);
  const [draftData, setDraftData] = useState<DocumentDraft | null>(null);
  const [showEditFactsModal, setShowEditFactsModal] = useState<boolean>(false);
  const [editFactText, setEditFactText] = useState<string>("");
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  // Initialize Web Speech Recognition
  useEffect(() => {
    if (typeof window !== "undefined") {
      const SpeechRec =
        (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
      if (SpeechRec) {
        const recog = new SpeechRec();
        recog.continuous = false;
        recog.interimResults = true;
        recog.lang = lang === "hi" ? "hi-IN" : "en-IN";

        recog.onresult = (event: any) => {
          let transcript = "";
          for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript;
          }
          if (transcript.trim()) {
            setInputText(transcript);
          }
        };

        recog.onend = () => {
          setIsListening(false);
        };

        recog.onerror = () => {
          setIsListening(false);
        };

        setSpeechRecognition(recog);
      }
    }
  }, [lang]);

  // Audio Speech Synthesis TTS
  const speak = (textToSpeak: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.lang = lang === "hi" ? "hi-IN" : "en-IN";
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

  // Start Incident from Speech or Quick Pill
  const handleStartIncident = async (phrase: string) => {
    if (!phrase.trim()) return;
    setIsLoading(true);
    stopSpeaking();
    try {
      const res = await fetch("/api/v1/incidents/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: phrase,
          preferred_language: lang === "hi" ? "hi-IN" : "en-IN",
        }),
      });

      if (!res.ok) {
        alert("Server error. Please ensure backend is running.");
        return;
      }

      const data: GuidanceResponse = await res.json();
      setIncident(data);
      setScreen("guidance");

      // Auto-detect language preference
      if (data.detected_language === "en-IN") {
        setLang("en");
      }

      // Speak the first step out loud
      const speechPrompt =
        lang === "hi"
          ? data.current_step_data?.instruction_hi || data.message_hi
          : data.current_step_data?.instruction || data.message;
      speak(speechPrompt);
    } catch (err) {
      alert("Network error connecting to NIRNAY backend.");
    } finally {
      setIsLoading(false);
      setInputText("");
      setIsListening(false);
    }
  };

  // Tap "हो गया, अगला" (Done, Next)
  const handleNextStep = async () => {
    if (!incident) return;
    setIsLoading(true);
    stopSpeaking();
    try {
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/next`, {
        method: "POST",
      });
      if (res.ok) {
        const data: GuidanceResponse = await res.json();
        setIncident(data);

        // If completed all steps, auto-transition to Record Screen
        if (data.completed_steps?.length === data.total_steps) {
          setScreen("record");
        } else {
          const stepPrompt =
            lang === "hi"
              ? data.current_step_data?.instruction_hi || data.message_hi
              : data.current_step_data?.instruction || data.message;
          speak(stepPrompt);
        }
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  // Add Detail via "🎤 Ask or add details"
  const handleAddDetail = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!incident || !detailText.trim()) return;
    setIsLoading(true);
    try {
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/detail`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ detail: detailText.trim() }),
      });
      if (res.ok) {
        const data: GuidanceResponse = await res.json();
        setIncident(data);
        setDetailText("");
        setShowDetailInput(false);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  // Upload Photo for Screen 3
  const handlePhotoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!incident || !e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    const formData = new FormData();
    formData.append("file", file);

    try {
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/photo`, {
        method: "POST",
        body: formData,
      });
      if (res.ok) {
        const data = await res.json();
        setIncident((prev) => (prev ? { ...prev, photos: data.photos } : null));
        // Refresh full record
        fetchIncident(incident.incident_id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const fetchIncident = async (id: string) => {
    try {
      const res = await fetch(`/api/v1/incidents/${id}`);
      if (res.ok) {
        const data = await res.json();
        setIncident(data);
      }
    } catch (err) {
      console.error(err);
    }
  };

  // Create Complaint Draft
  const handleCreateDraft = async () => {
    if (!incident) return;
    try {
      const res = await fetch(
        `/api/v1/incidents/${incident.incident_id}/draft/bank_dispute`
      );
      if (res.ok) {
        const data = await res.json();
        setDraftData(data);
        setShowDraftModal(true);
      }
    } catch (err) {
      alert("Could not generate complaint draft.");
    }
  };

  // Delete Record
  const handleDeleteRecord = async () => {
    if (!incident) return;
    if (confirm(lang === "hi" ? "क्या आप इस रिकॉर्ड को हटाना चाहते हैं?" : "Delete this incident record?")) {
      try {
        await fetch(`/api/v1/incidents/${incident.incident_id}`, {
          method: "DELETE",
        });
        setIncident(null);
        setScreen("home");
      } catch (err) {
        console.error(err);
      }
    }
  };

  // Toggle Mic Recording
  const toggleListening = () => {
    if (!speechRecognition) {
      setShowTypeInput(true);
      return;
    }
    if (isListening) {
      speechRecognition.stop();
      setIsListening(false);
      if (inputText.trim()) {
        handleStartIncident(inputText);
      }
    } else {
      setInputText("");
      speechRecognition.start();
      setIsListening(true);
    }
  };

  const getIncidentName = () => {
    if (!incident) return "";
    switch (incident.incident_type) {
      case "road_accident":
        return lang === "hi" ? "Accident" : "Accident";
      case "lost_phone":
        return lang === "hi" ? "Phone stolen" : "Phone stolen";
      case "financial_fraud":
        return lang === "hi" ? "UPI fraud" : "UPI fraud";
      default:
        return "Incident";
    }
  };

  return (
    <div className="min-h-screen bg-[#F0EFEB] md:py-8 flex justify-center items-start text-neutral-900 font-sans selection:bg-blue-100">
      {/* Mobile Canvas Card (Centered, exact 1:1 match to wireframe drawing) */}
      <div className="w-full max-w-[420px] min-h-screen md:min-h-[760px] bg-white md:rounded-3xl shadow-xl border border-neutral-200/80 flex flex-col justify-between overflow-hidden relative">

        {/* ============================================================== */}
        {/* SCREEN 1: HOME SCREEN                                         */}
        {/* ============================================================== */}
        {screen === "home" && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            {/* Top Bar: NIRNAY + Language Toggle */}
            <div>
              <div className="flex items-center justify-between pb-3">
                <span className="font-extrabold text-base tracking-tight text-neutral-900">
                  NIRNAY
                </span>
                <button
                  onClick={() => setLang(lang === "hi" ? "en" : "hi")}
                  className="text-xs px-2.5 py-1 rounded-md border border-neutral-300 font-medium text-neutral-700 hover:bg-neutral-50 transition-colors"
                >
                  {lang === "hi" ? "English" : "हिंदी"}
                </button>
              </div>

              {/* 112 button: always one tap away at the top, opens phone dialer */}
              <a
                href="tel:112"
                className="w-full py-2.5 px-4 rounded-xl bg-[#FDE8E8] hover:bg-[#FBD5D5] text-[#E02424] font-bold text-xs flex items-center justify-center gap-1.5 transition-colors shadow-2xs mt-1"
              >
                <Phone className="w-3.5 h-3.5 fill-current" />
                <span>Call 112</span>
              </a>
            </div>

            {/* Center Hero: "क्या हुआ? बोलिए" + Big Blue Mic */}
            <div className="flex flex-col items-center justify-center my-8 text-center">
              <h1 className="text-xl md:text-2xl font-bold text-neutral-900 mb-6">
                {lang === "hi" ? "क्या हुआ? बोलिए" : "What happened? Speak"}
              </h1>

              {/* Biggest button, in the centre of home */}
              <button
                onClick={toggleListening}
                className={`w-24 h-24 rounded-full flex items-center justify-center shadow-lg transition-all active:scale-95 ${
                  isListening
                    ? "bg-red-500 text-white animate-pulse ring-8 ring-red-200"
                    : "bg-[#2563EB] hover:bg-[#1D4ED8] text-white"
                }`}
                title="Tap to speak"
              >
                {isListening ? (
                  <MicOff className="w-10 h-10" />
                ) : (
                  <Mic className="w-10 h-10" />
                )}
              </button>

              <p className="text-xs text-neutral-500 mt-4 font-medium">
                {isListening
                  ? lang === "hi"
                    ? "सुन रहे हैं... बोलिए"
                    : "Listening... speak now"
                  : lang === "hi"
                  ? "Tap and speak, or type"
                  : "Tap and speak, or type"}
              </p>

              {/* Expandable or live text box if speaking or user prefers typing */}
              {(showTypeInput || inputText || isListening) && (
                <div className="w-full mt-4">
                  <div className="flex items-center gap-2">
                    <input
                      type="text"
                      value={inputText}
                      onChange={(e) => setInputText(e.target.value)}
                      placeholder={
                        lang === "hi"
                          ? "यहाँ टाइप करें... (उदा. एक्सीडेंट हो गया)"
                          : "Type here... (e.g. accident happened)"
                      }
                      className="w-full text-xs p-2.5 rounded-xl border border-neutral-300 bg-neutral-50 text-neutral-900 focus:outline-none focus:ring-1 focus:ring-blue-500"
                      onKeyDown={(e) => {
                        if (e.key === "Enter") handleStartIncident(inputText);
                      }}
                    />
                    <button
                      onClick={() => handleStartIncident(inputText)}
                      disabled={isLoading || !inputText.trim()}
                      className="px-3 py-2 rounded-xl bg-neutral-900 text-white text-xs font-semibold hover:bg-neutral-800 disabled:opacity-40"
                    >
                      Go
                    </button>
                  </div>
                </div>
              )}

              {!showTypeInput && !inputText && !isListening && (
                <button
                  onClick={() => setShowTypeInput(true)}
                  className="text-[11px] text-neutral-400 hover:text-neutral-600 underline mt-1"
                >
                  {lang === "hi" ? "या लिखकर बताएं" : "or type instead"}
                </button>
              )}
            </div>

            {/* Quick 4 Cards at Bottom */}
            <div className="grid grid-cols-2 gap-2.5 pt-2">
              <button
                onClick={() =>
                  handleStartIncident(
                    lang === "hi"
                      ? "सड़क दुर्घटना हो गई है, कोई घायल है।"
                      : "There has been an accident. Someone is injured."
                  )
                }
                className="py-3 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 font-semibold text-xs text-center shadow-2xs transition-all active:scale-98"
              >
                Accident
              </button>

              <button
                onClick={() =>
                  handleStartIncident(
                    lang === "hi"
                      ? "मेरा फोन चोरी हो गया है।"
                      : "My phone was stolen."
                  )
                }
                className="py-3 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 font-semibold text-xs text-center shadow-2xs transition-all active:scale-98"
              >
                Phone stolen
              </button>

              <button
                onClick={() =>
                  handleStartIncident(
                    lang === "hi"
                      ? "मेरे खाते से अनधिकृत UPI पैसे कट गए हैं।"
                      : "Money was deducted from my account without my permission."
                  )
                }
                className="py-3 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 font-semibold text-xs text-center shadow-2xs transition-all active:scale-98"
              >
                UPI fraud
              </button>

              <button
                onClick={() => {
                  setShowTypeInput(true);
                  setInputText("");
                }}
                className="py-3 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 font-semibold text-xs text-center shadow-2xs transition-all active:scale-98"
              >
                Something else
              </button>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 2: GUIDANCE, ONE STEP AT A TIME                         */}
        {/* ============================================================== */}
        {screen === "guidance" && incident && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            {/* Top Bar: Accident - step 1 of 4  +  112 pill button */}
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <div className="flex items-center gap-1.5">
                  <button
                    onClick={() => setScreen("home")}
                    className="p-1 -ml-1 text-neutral-500 hover:text-neutral-900"
                    title="Home"
                  >
                    <ArrowLeft className="w-4 h-4" />
                  </button>
                  <span className="text-xs font-bold text-neutral-700">
                    {getIncidentName()} - step {incident.current_step} of {incident.total_steps || 4}
                  </span>
                </div>

                <a
                  href="tel:112"
                  className="px-3 py-1 rounded-md bg-[#FDE8E8] text-[#E02424] font-bold text-xs flex items-center gap-1 shadow-2xs hover:bg-[#FBD5D5]"
                >
                  <Phone className="w-3 h-3 fill-current" />
                  <span>112</span>
                </a>
              </div>

              {/* One screen, one step: Large text, read aloud */}
              <div className="mt-5 space-y-3">
                <h2 className="text-xl md:text-2xl font-black text-neutral-900 leading-tight">
                  {lang === "hi"
                    ? incident.current_step_data?.title_hi || incident.next_action_hi || "112 पर कॉल करें"
                    : incident.current_step_data?.title || incident.next_action || "Call 112"}
                </h2>

                <p className="text-sm md:text-base font-semibold text-neutral-800 leading-relaxed">
                  {lang === "hi"
                    ? incident.current_step_data?.instruction_hi || incident.message_hi
                    : incident.current_step_data?.instruction || incident.message}
                </p>

                {/* Safety Callout in soft yellow/amber box */}
                {(incident.current_step_data?.safety_warning_hi ||
                  incident.current_step_data?.safety_warning) && (
                  <div className="p-3 rounded-xl bg-[#FEF08A]/70 border border-[#FDE047] text-neutral-900 text-xs font-semibold flex items-center gap-2 mt-3">
                    <AlertTriangle className="w-4 h-4 text-amber-700 shrink-0" />
                    <span>
                      {lang === "hi"
                        ? incident.current_step_data?.safety_warning_hi
                        : incident.current_step_data?.safety_warning}
                    </span>
                  </div>
                )}

                {/* Source · last checked date (subtle line) */}
                <p className="text-[11px] text-neutral-400 font-medium pt-1">
                  {incident.current_step_data?.source_info || "Source: Official Gov Protocol · Nov 2024"}
                </p>
              </div>
            </div>

            {/* Bottom Controls */}
            <div className="pt-6 space-y-2.5">
              {/* One main button: "हो गया, अगला" (Done, next) */}
              <button
                onClick={handleNextStep}
                disabled={isLoading}
                className="w-full py-3.5 px-4 rounded-xl bg-neutral-950 hover:bg-neutral-900 text-white font-bold text-sm text-center shadow transition-all active:scale-98 disabled:opacity-50"
              >
                {lang === "hi" ? "हो गया, अगला" : "Done, next"}
              </button>

              {/* Below it: "Repeat" and "I can't do this", for someone who is stuck */}
              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => {
                    const speechPrompt =
                      lang === "hi"
                        ? incident.current_step_data?.instruction_hi || incident.message_hi
                        : incident.current_step_data?.instruction || incident.message;
                    speak(speechPrompt);
                  }}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors"
                >
                  <Volume2 className="w-3.5 h-3.5 text-neutral-600" />
                  <span>Repeat</span>
                </button>

                <button
                  onClick={() => setShowStuckModal(true)}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold transition-colors text-center"
                >
                  {lang === "hi" ? "I can't do this" : "I can't do this"}
                </button>
              </div>

              {/* Tertiary bottom button: "🎤 Ask or add details" */}
              <button
                onClick={() => setShowDetailInput(!showDetailInput)}
                className="w-full py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors"
              >
                <Mic className="w-3.5 h-3.5 text-blue-600" />
                <span>
                  {lang === "hi" ? "Ask or add details" : "Ask or add details"}
                </span>
              </button>

              {/* Expandable Add Details Form */}
              {showDetailInput && (
                <form onSubmit={handleAddDetail} className="mt-2 space-y-2 animate-in fade-in">
                  <input
                    type="text"
                    value={detailText}
                    onChange={(e) => setDetailText(e.target.value)}
                    placeholder={
                      lang === "hi"
                        ? "जैसे: जगह का नाम या गाड़ी का नंबर..."
                        : "e.g. location landmark or vehicle number..."
                    }
                    className="w-full text-xs p-2.5 rounded-xl border border-neutral-300 bg-neutral-50 text-neutral-900 focus:outline-none focus:ring-1 focus:ring-neutral-900"
                    autoFocus
                  />
                  <div className="flex justify-end gap-2">
                    <button
                      type="button"
                      onClick={() => setShowDetailInput(false)}
                      className="px-3 py-1.5 text-xs text-neutral-500 hover:text-neutral-800"
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      disabled={isLoading || !detailText.trim()}
                      className="px-3 py-1.5 rounded-lg bg-neutral-900 text-white text-xs font-semibold hover:bg-neutral-800 disabled:opacity-40"
                    >
                      Save Detail
                    </button>
                  </div>
                </form>
              )}

              {/* Subtle navigation to record screen */}
              <div className="text-center pt-1">
                <button
                  onClick={() => setScreen("record")}
                  className="text-[11px] text-neutral-400 hover:text-neutral-700 font-medium inline-flex items-center gap-1"
                >
                  <span>View your record</span>
                  <ChevronRight className="w-3 h-3" />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 3: INCIDENT RECORD                                      */}
        {/* ============================================================== */}
        {screen === "record" && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            <div>
              {/* Header */}
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => (incident ? setScreen("guidance") : setScreen("home"))}
                    className="p-1 -ml-1 text-neutral-500 hover:text-neutral-900"
                  >
                    <ArrowLeft className="w-4 h-4" />
                  </button>
                  <h2 className="text-lg font-bold text-neutral-900">
                    Your record
                  </h2>
                </div>

                <a
                  href="tel:112"
                  className="px-2.5 py-1 rounded-md bg-[#FDE8E8] text-[#E02424] font-bold text-xs flex items-center gap-1"
                >
                  <Phone className="w-3 h-3 fill-current" />
                  <span>112</span>
                </a>
              </div>

              {/* Timeline Cards */}
              <div className="mt-4 space-y-2.5">
                {incident?.timeline_events && incident.timeline_events.length > 0 ? (
                  incident.timeline_events.map((evt: TimelineEvent, idx: number) => (
                    <div
                      key={idx}
                      className="p-3 rounded-xl border border-neutral-200 bg-neutral-50/70 text-xs text-neutral-800 flex items-start justify-between gap-2"
                    >
                      <span className="font-semibold text-neutral-900">
                        {lang === "hi" ? evt.description_hi : evt.description}
                      </span>
                      <span className="text-[10px] text-neutral-400 font-mono shrink-0">
                        {evt.timestamp_formatted}
                      </span>
                    </div>
                  ))
                ) : (
                  <div className="p-4 rounded-xl border border-neutral-200 bg-neutral-50 text-center text-xs text-neutral-500">
                    No active timeline entries recorded yet.
                  </div>
                )}

                {/* Uploaded Photos Grid */}
                {incident?.photos && incident.photos.length > 0 && (
                  <div className="pt-2">
                    <span className="text-[11px] font-bold text-neutral-500 uppercase tracking-wider block mb-1.5">
                      Attached Evidence Photos ({incident.photos.length})
                    </span>
                    <div className="flex flex-wrap gap-2">
                      {incident.photos.map((p, idx) => (
                        <div
                          key={idx}
                          className="w-16 h-16 rounded-lg bg-neutral-200 border border-neutral-300 flex items-center justify-center text-[10px] text-neutral-500 overflow-hidden"
                        >
                          Photo #{idx + 1}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Action Grid */}
            <div className="pt-6 space-y-2.5">
              {/* Row 1: Add Photo | Edit */}
              <div className="grid grid-cols-2 gap-2">
                <input
                  type="file"
                  ref={fileInputRef}
                  onChange={handlePhotoUpload}
                  accept="image/*"
                  className="hidden"
                />
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors"
                >
                  <Camera className="w-3.5 h-3.5 text-neutral-600" />
                  <span>Add photo</span>
                </button>

                <button
                  onClick={() => setShowEditFactsModal(true)}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors"
                >
                  <Edit2 className="w-3.5 h-3.5 text-neutral-600" />
                  <span>Edit</span>
                </button>
              </div>

              {/* Row 2: Create complaint draft (Full Width) */}
              <button
                onClick={handleCreateDraft}
                className="w-full py-3 px-4 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-900 font-bold text-xs flex items-center justify-center gap-1.5 shadow-2xs transition-colors"
              >
                <FileText className="w-3.5 h-3.5 text-neutral-600" />
                <span>Create complaint draft</span>
              </button>

              {/* Row 3: Delete record (Red text outline) */}
              <button
                onClick={handleDeleteRecord}
                className="w-full py-2.5 px-4 rounded-xl border border-red-200 bg-white hover:bg-red-50 text-red-600 font-semibold text-xs text-center transition-colors"
              >
                Delete record
              </button>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL: "I CAN'T DO THIS" (Stuck Assistance Alternative)        */}
        {/* ============================================================== */}
        {showStuckModal && incident && (
          <div className="absolute inset-0 bg-neutral-950/50 backdrop-blur-2xs flex items-end sm:items-center justify-center p-4 z-40 animate-in fade-in">
            <div className="bg-white rounded-2xl w-full max-w-sm p-5 shadow-2xl space-y-4 border border-neutral-200">
              <div className="flex items-center justify-between pb-2 border-b border-neutral-100">
                <span className="font-bold text-sm text-neutral-900 flex items-center gap-1.5">
                  <HelpCircle className="w-4 h-4 text-amber-600" />
                  <span>Alternative Assistance</span>
                </span>
                <button
                  onClick={() => setShowStuckModal(false)}
                  className="p-1 text-neutral-400 hover:text-neutral-900"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-2 text-xs text-neutral-700">
                <p className="font-semibold text-neutral-900">
                  {lang === "hi"
                    ? "यदि आप यह चरण पूरा नहीं कर पा रहे हैं:"
                    : "If you cannot complete this step:"}
                </p>
                <p className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 leading-relaxed">
                  {lang === "hi"
                    ? incident.current_step_data?.stuck_alternative_hi ||
                      "पास के किसी भी व्यक्ति से सहायता का अनुरोध करें या 112 डायल करें।"
                    : incident.current_step_data?.stuck_alternative ||
                      "Ask any nearby bystander to assist or tap the 112 button above."}
                </p>
              </div>

              <div className="pt-2 flex items-center gap-2">
                <a
                  href="tel:112"
                  className="flex-1 py-2.5 rounded-xl bg-red-600 text-white font-bold text-xs text-center shadow"
                >
                  Dial 112
                </a>
                <button
                  onClick={() => setShowStuckModal(false)}
                  className="flex-1 py-2.5 rounded-xl border border-neutral-300 bg-white text-neutral-800 text-xs font-semibold"
                >
                  Understood
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL: COMPLAINT DRAFT (From Screen 3)                          */}
        {/* ============================================================== */}
        {showDraftModal && draftData && (
          <div className="absolute inset-0 bg-neutral-950/60 backdrop-blur-2xs flex items-center justify-center p-4 z-40 animate-in fade-in">
            <div className="bg-white rounded-2xl w-full max-w-sm max-h-[85vh] p-5 shadow-2xl flex flex-col justify-between border border-neutral-200">
              <div className="flex items-center justify-between pb-2 border-b border-neutral-200">
                <span className="font-bold text-xs uppercase tracking-wider text-amber-700">
                  {draftData.watermark}
                </span>
                <button
                  onClick={() => setShowDraftModal(false)}
                  className="p-1 text-neutral-400 hover:text-neutral-900"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="my-3 flex-1 overflow-y-auto">
                <textarea
                  readOnly
                  value={draftData.body}
                  rows={12}
                  className="w-full text-[11px] font-mono p-3 rounded-xl border border-neutral-200 bg-neutral-50 text-neutral-800 focus:outline-none resize-none leading-relaxed"
                />
              </div>

              <div className="pt-2 flex items-center gap-2">
                <button
                  onClick={() => {
                    navigator.clipboard.writeText(draftData.body);
                    alert("Draft letter copied to clipboard!");
                  }}
                  className="w-full py-2.5 rounded-xl bg-neutral-900 text-white font-semibold text-xs shadow hover:bg-neutral-800 transition-colors"
                >
                  Copy Complaint Letter
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL: EDIT FACTS (From Screen 3)                              */}
        {/* ============================================================== */}
        {showEditFactsModal && (
          <div className="absolute inset-0 bg-neutral-950/50 backdrop-blur-2xs flex items-center justify-center p-4 z-40 animate-in fade-in">
            <div className="bg-white rounded-2xl w-full max-w-sm p-5 shadow-2xl space-y-3 border border-neutral-200">
              <div className="flex items-center justify-between pb-2 border-b border-neutral-200">
                <span className="font-bold text-sm text-neutral-900">
                  Edit Incident Details
                </span>
                <button
                  onClick={() => setShowEditFactsModal(false)}
                  className="p-1 text-neutral-400 hover:text-neutral-900"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-2 text-xs">
                <label className="text-neutral-600 block">Add or correct factual details:</label>
                <textarea
                  value={editFactText}
                  onChange={(e) => setEditFactText(e.target.value)}
                  placeholder="e.g. Bank: SBI, Amount: 15000, Location: Ring Road..."
                  rows={4}
                  className="w-full p-2.5 rounded-xl border border-neutral-300 text-xs text-neutral-900 focus:outline-none focus:ring-1 focus:ring-neutral-900"
                />
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <button
                  onClick={() => setShowEditFactsModal(false)}
                  className="px-3 py-1.5 text-xs text-neutral-500 hover:text-neutral-800"
                >
                  Cancel
                </button>
                <button
                  onClick={async () => {
                    if (incident && editFactText.trim()) {
                      await fetch(`/api/v1/incidents/${incident.incident_id}/facts`, {
                        method: "PATCH",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                          facts: { user_manual_edit: editFactText.trim() },
                        }),
                      });
                      fetchIncident(incident.incident_id);
                      setEditFactText("");
                      setShowEditFactsModal(false);
                    }
                  }}
                  className="px-4 py-2 rounded-xl bg-neutral-900 text-white font-semibold text-xs"
                >
                  Save
                </button>
              </div>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}
