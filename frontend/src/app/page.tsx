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
  Globe,
  ChevronRight,
  ExternalLink
} from "lucide-react";
import {
  GuidanceResponse,
  EmergencyCallBriefing,
  DocumentDraft,
  TimelineEvent,
  PlaybookStep
} from "@/types/incident";

type LangKey = "hi" | "en" | "mr" | "bn" | "ta";

const TRANSLATIONS: Record<LangKey, {
  name: string;
  code: string;
  speechCode: string;
  homeTitle: string;
  homeSubtitle: string;
  orType: string;
  pillAccident: string;
  pillPhone: string;
  pillUpi: string;
  pillOther: string;
  doneNext: string;
  repeat: string;
  cantDoThis: string;
  askDetails: string;
  viewRecord: string;
  recordTitle: string;
  addPhoto: string;
  edit: string;
  createDraft: string;
  deleteRecord: string;
  stuckTitle: string;
  stuckPrompt: string;
  understood: string;
}> = {
  hi: {
    name: "हिन्दी",
    code: "hi",
    speechCode: "hi-IN",
    homeTitle: "क्या हुआ? बोलिए",
    homeSubtitle: "Tap and speak, or type",
    orType: "या यहाँ लिखकर बताएं",
    pillAccident: "Accident",
    pillPhone: "Phone stolen",
    pillUpi: "UPI fraud",
    pillOther: "Something else",
    doneNext: "हो गया, अगला",
    repeat: "Repeat",
    cantDoThis: "I can't do this",
    askDetails: "Ask or add details",
    viewRecord: "View your record",
    recordTitle: "Your record",
    addPhoto: "Add photo",
    edit: "Edit",
    createDraft: "Create complaint draft",
    deleteRecord: "Delete record",
    stuckTitle: "वैकल्पिक सहायता",
    stuckPrompt: "यदि आप यह चरण पूरा नहीं कर पा रहे हैं:",
    understood: "समझ गया"
  },
  en: {
    name: "English",
    code: "en",
    speechCode: "en-IN",
    homeTitle: "What happened? Speak",
    homeSubtitle: "Tap and speak, or type",
    orType: "or type your situation here",
    pillAccident: "Accident",
    pillPhone: "Phone stolen",
    pillUpi: "UPI fraud",
    pillOther: "Something else",
    doneNext: "Done, next",
    repeat: "Repeat",
    cantDoThis: "I can't do this",
    askDetails: "Ask or add details",
    viewRecord: "View your record",
    recordTitle: "Your record",
    addPhoto: "Add photo",
    edit: "Edit",
    createDraft: "Create complaint draft",
    deleteRecord: "Delete record",
    stuckTitle: "Alternative Assistance",
    stuckPrompt: "If you cannot complete this step:",
    understood: "Understood"
  },
  mr: {
    name: "मराठी",
    code: "mr",
    speechCode: "mr-IN",
    homeTitle: "काय झाले? बोला",
    homeSubtitle: "Tap and speak, or type",
    orType: "किंवा येथे लिहून सांगा",
    pillAccident: "Accident",
    pillPhone: "Phone stolen",
    pillUpi: "UPI fraud",
    pillOther: "Something else",
    doneNext: "झाले, पुढचे",
    repeat: "पुन्हा ऐका",
    cantDoThis: "मी हे करू शकत नाही",
    askDetails: "अधिक माहिती जोडा",
    viewRecord: "तुमची नोंद पहा",
    recordTitle: "तुमची नोंद (Record)",
    addPhoto: "फोटो जोडा",
    edit: "संपादित करा",
    createDraft: "तक्रार ड्राफ्ट तयार करा",
    deleteRecord: "नोंद हटवा",
    stuckTitle: "पर्यायी मदत",
    stuckPrompt: "जर तुम्ही हे पाऊल पूर्ण करू शकत नसाल:",
    understood: "समजले"
  },
  bn: {
    name: "বাংলা",
    code: "bn",
    speechCode: "bn-IN",
    homeTitle: "কী হয়েছে? বলুন",
    homeSubtitle: "Tap and speak, or type",
    orType: "অথবা এখানে লিখে জানান",
    pillAccident: "Accident",
    pillPhone: "Phone stolen",
    pillUpi: "UPI fraud",
    pillOther: "Something else",
    doneNext: "সম্পন্ন, পরবর্তী",
    repeat: "পুনরায় শুনুন",
    cantDoThis: "আমি এটা করতে পারছি না",
    askDetails: "বিবরণ যুক্ত করুন",
    viewRecord: "আপনার রেকর্ড দেখুন",
    recordTitle: "আপনার রেকর্ড",
    addPhoto: "ছবি যুক্ত করুন",
    edit: "সম্পাদনা",
    createDraft: "অভিযোগের খসড়া তৈরি করুন",
    deleteRecord: "রেকর্ড মুছুন",
    stuckTitle: "বিকল্প সহায়তা",
    stuckPrompt: "আপনি যদি এই পদক্ষেপটি করতে না পারেন:",
    understood: "বুঝেছি"
  },
  ta: {
    name: "தமிழ்",
    code: "ta",
    speechCode: "ta-IN",
    homeTitle: "என்ன நடந்தது? சொல்லுங்கள்",
    homeSubtitle: "Tap and speak, or type",
    orType: "அல்லது இங்கே தட்டச்சு செய்யவும்",
    pillAccident: "Accident",
    pillPhone: "Phone stolen",
    pillUpi: "UPI fraud",
    pillOther: "Something else",
    doneNext: "முடிந்தது, அடுத்தது",
    repeat: "மீண்டும் கேளுங்கள்",
    cantDoThis: "என்னால் இதை செய்ய முடியவில்லை",
    askDetails: "விவரங்களைச் சேர்க்கவும்",
    viewRecord: "உங்கள் பதிவைக் காண்க",
    recordTitle: "உங்கள் பதிவு",
    addPhoto: "படம் சேர்க்கவும்",
    edit: "திருத்தவும்",
    createDraft: "புகார் வரைவு உருவாக்கவும்",
    deleteRecord: "பதிவை நீக்கு",
    stuckTitle: "மாற்று உதவி",
    stuckPrompt: "இந்த படியை உங்களால் முடிக்க முடியாவிட்டால்:",
    understood: "புரிந்தது"
  }
};

export default function Home() {
  const [screen, setScreen] = useState<"home" | "guidance" | "record">("home");
  const [lang, setLang] = useState<LangKey>("hi");
  const [showLangMenu, setShowLangMenu] = useState<boolean>(false);

  const [incident, setIncident] = useState<GuidanceResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  // Home inputs
  const [showTypeInput, setShowTypeInput] = useState<boolean>(false);
  const [inputText, setInputText] = useState<string>("");
  const [isListening, setIsListening] = useState<boolean>(false);
  const [speechRecognition, setSpeechRecognition] = useState<any>(null);

  // Guidance states
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [showStuckModal, setShowStuckModal] = useState<boolean>(false);
  const [showDetailInput, setShowDetailInput] = useState<boolean>(false);
  const [detailText, setDetailText] = useState<string>("");

  // Record / Draft / Edit states
  const [showDraftModal, setShowDraftModal] = useState<boolean>(false);
  const [draftData, setDraftData] = useState<DocumentDraft | null>(null);
  const [showEditFactsModal, setShowEditFactsModal] = useState<boolean>(false);
  const [editFactText, setEditFactText] = useState<string>("");
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const t = TRANSLATIONS[lang] || TRANSLATIONS.hi;

  // Web Speech Recognition Setup
  useEffect(() => {
    if (typeof window !== "undefined") {
      const SpeechRec =
        (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
      if (SpeechRec) {
        const recog = new SpeechRec();
        recog.continuous = false;
        recog.interimResults = true;
        recog.lang = t.speechCode;

        recog.onresult = (event: any) => {
          let transcript = "";
          for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript;
          }
          if (transcript.trim()) {
            setInputText(transcript);
          }
        };

        recog.onend = () => setIsListening(false);
        recog.onerror = () => setIsListening(false);
        setSpeechRecognition(recog);
      }
    }
  }, [lang, t.speechCode]);

  // Comprehensive SpeechSynthesis Voice Loader & Audio Speaker Engine
  const speak = (textToSpeak: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.lang = t.speechCode;
    utterance.rate = 0.95;
    utterance.pitch = 1.0;

    // Load available browser voices
    const voices = window.speechSynthesis.getVoices();
    if (voices.length > 0) {
      // Find matching language voice
      const targetLangPrefix = t.speechCode.split("-")[0];
      const bestVoice =
        voices.find((v) => v.lang.toLowerCase().startsWith(t.speechCode.toLowerCase())) ||
        voices.find((v) => v.lang.toLowerCase().startsWith(targetLangPrefix)) ||
        voices.find((v) => v.lang.toLowerCase().includes("in")) ||
        voices[0];
      if (bestVoice) {
        utterance.voice = bestVoice;
      }
    }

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

  // Helper to extract localized text from PlaybookStep
  const getStepText = (step: PlaybookStep | undefined, fallback: string) => {
    if (!step) return fallback;
    if (lang === "hi") return step.instruction_hi || step.instruction || fallback;
    if (lang === "mr") return step.instruction_mr || step.instruction_hi || step.instruction || fallback;
    if (lang === "bn") return step.instruction_bn || step.instruction_hi || step.instruction || fallback;
    if (lang === "ta") return step.instruction_ta || step.instruction_hi || step.instruction || fallback;
    return step.instruction || fallback;
  };

  const getStepTitle = (step: PlaybookStep | undefined, fallback: string) => {
    if (!step) return fallback;
    if (lang === "hi") return step.title_hi || step.title || fallback;
    if (lang === "mr") return step.title_mr || step.title_hi || step.title || fallback;
    if (lang === "bn") return step.title_bn || step.title_hi || step.title || fallback;
    if (lang === "ta") return step.title_ta || step.title_hi || step.title || fallback;
    return step.title || fallback;
  };

  const getStepWarning = (step: PlaybookStep | undefined) => {
    if (!step) return null;
    if (lang === "hi") return step.safety_warning_hi || step.safety_warning;
    if (lang === "mr") return step.safety_warning_mr || step.safety_warning_hi || step.safety_warning;
    if (lang === "bn") return step.safety_warning_bn || step.safety_warning_hi || step.safety_warning;
    if (lang === "ta") return step.safety_warning_ta || step.safety_warning_hi || step.safety_warning;
    return step.safety_warning;
  };

  const getStepStuckAlternative = (step: PlaybookStep | undefined) => {
    if (!step) return t.stuckPrompt;
    if (lang === "hi") return step.stuck_alternative_hi || step.stuck_alternative;
    return step.stuck_alternative || step.stuck_alternative_hi;
  };

  // Start Incident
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
          preferred_language: t.speechCode,
        }),
      });

      if (!res.ok) {
        alert("Server error. Please ensure backend is running.");
        return;
      }

      const data: GuidanceResponse = await res.json();
      setIncident(data);
      setScreen("guidance");

      // Auto-detect language if Devanagari/Tamil/Bengali/English detected
      if (data.detected_language === "mr-IN") setLang("mr");
      else if (data.detected_language === "bn-IN") setLang("bn");
      else if (data.detected_language === "ta-IN") setLang("ta");
      else if (data.detected_language === "en-IN") setLang("en");

      // Speak step out loud
      const textToRead = getStepText(data.current_step_data, data.message);
      setTimeout(() => speak(textToRead), 150);
    } catch (err) {
      alert("Network error connecting to NIRNAY backend.");
    } finally {
      setIsLoading(false);
      setInputText("");
      setIsListening(false);
    }
  };

  // Next Step Action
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

        if (data.completed_steps?.length === data.total_steps) {
          setScreen("record");
        } else {
          const stepText = getStepText(data.current_step_data, data.message);
          setTimeout(() => speak(stepText), 150);
        }
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  // Add detail to step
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

  // Photo upload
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

  // Create complaint draft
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
    if (confirm("Delete this record permanently?")) {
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

  // Mic Toggle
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

  // Incident specific Top Call Action (Never hardcode 112 for everything!)
  const getTopCallAction = () => {
    if (!incident) return { label: "Call 112", tel: "112", bg: "bg-[#FDE8E8] text-[#E02424]" };

    if (incident.incident_type === "road_accident") {
      return { label: "Call 112", tel: "112", bg: "bg-[#FDE8E8] text-[#E02424]" };
    }
    if (incident.incident_type === "financial_fraud") {
      if (incident.current_step === 2) {
        return { label: "Call 1930", tel: "1930", bg: "bg-blue-100 text-blue-700" };
      }
      return { label: "Call Bank", tel: "", bg: "bg-amber-100 text-amber-800" };
    }
    if (incident.incident_type === "lost_phone") {
      return { label: "Call Operator (198)", tel: "198", bg: "bg-purple-100 text-purple-800" };
    }
    return { label: "Call 112", tel: "112", bg: "bg-[#FDE8E8] text-[#E02424]" };
  };

  const getIncidentHeaderTitle = () => {
    if (!incident) return "";
    switch (incident.incident_type) {
      case "road_accident":
        return "Accident";
      case "lost_phone":
        return "Phone stolen";
      case "financial_fraud":
        return "UPI fraud";
      default:
        return "Guidance";
    }
  };

  return (
    <div className="min-h-screen bg-[#F0EFEB] md:py-6 flex justify-center items-start text-neutral-900 font-sans selection:bg-blue-100">
      {/* Mobile-First Frame: Exactly 1:1 match to wireframe drawing */}
      <div className="w-full max-w-[420px] min-h-screen md:min-h-[780px] bg-white md:rounded-3xl shadow-xl border border-neutral-200/80 flex flex-col justify-between overflow-hidden relative">

        {/* ============================================================== */}
        {/* SCREEN 1: HOME (Exact match to 1. Home drawing)                */}
        {/* ============================================================== */}
        {screen === "home" && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            {/* Top Bar: NIRNAY + Language Toggle Button */}
            <div>
              <div className="flex items-center justify-between pb-3">
                <span className="font-extrabold text-base tracking-tight text-neutral-900">
                  NIRNAY
                </span>

                {/* 5-Language Selector Button */}
                <div className="relative">
                  <button
                    onClick={() => setShowLangMenu(!showLangMenu)}
                    className="text-xs px-3 py-1 rounded-md border border-neutral-300 font-semibold text-neutral-800 hover:bg-neutral-50 flex items-center gap-1 shadow-2xs"
                  >
                    <span>{t.name}</span>
                    <Globe className="w-3 h-3 text-neutral-500" />
                  </button>

                  {showLangMenu && (
                    <div className="absolute right-0 top-8 bg-white border border-neutral-200 rounded-xl shadow-xl p-1 z-30 w-32 space-y-0.5">
                      {(Object.keys(TRANSLATIONS) as LangKey[]).map((k) => (
                        <button
                          key={k}
                          onClick={() => {
                            setLang(k);
                            setShowLangMenu(false);
                          }}
                          className={`w-full text-left px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
                            lang === k ? "bg-blue-50 text-blue-700 font-bold" : "text-neutral-700 hover:bg-neutral-100"
                          }`}
                        >
                          {TRANSLATIONS[k].name}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* Call 112 button: directly under header, always one tap away */}
              <a
                href="tel:112"
                className="w-full py-2.5 px-4 rounded-xl bg-[#FDE8E8] hover:bg-[#FBD5D5] text-[#E02424] font-bold text-xs flex items-center justify-center gap-1.5 transition-colors shadow-2xs mt-1"
              >
                <Phone className="w-3.5 h-3.5 fill-current" />
                <span>Call 112</span>
              </a>
            </div>

            {/* Center Hero: "क्या हुआ? बोलिए" + Big Blue Mic */}
            <div className="flex flex-col items-center justify-center my-6 text-center">
              <h1 className="text-xl md:text-2xl font-bold text-neutral-900 mb-6">
                {t.homeTitle}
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
                {isListening ? "Listening... speak now" : t.homeSubtitle}
              </p>

              {/* Live or manual text input */}
              {(showTypeInput || inputText || isListening) && (
                <div className="w-full mt-4 animate-in fade-in">
                  <div className="flex items-center gap-2">
                    <input
                      type="text"
                      value={inputText}
                      onChange={(e) => setInputText(e.target.value)}
                      placeholder={t.orType}
                      className="w-full text-xs p-2.5 rounded-xl border border-neutral-300 bg-neutral-50 text-neutral-900 focus:outline-none focus:ring-1 focus:ring-blue-500"
                      onKeyDown={(e) => {
                        if (e.key === "Enter") handleStartIncident(inputText);
                      }}
                      autoFocus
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
                  {t.orType}
                </button>
              )}
            </div>

            {/* Quick 4 Cards at Bottom */}
            <div className="grid grid-cols-2 gap-2.5 pt-2">
              <button
                onClick={() => handleStartIncident("There has been a road accident. Someone is injured.")}
                className="py-3 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 font-semibold text-xs text-center shadow-2xs transition-all active:scale-98"
              >
                {t.pillAccident}
              </button>

              <button
                onClick={() => handleStartIncident("My mobile phone was stolen or lost.")}
                className="py-3 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 font-semibold text-xs text-center shadow-2xs transition-all active:scale-98"
              >
                {t.pillPhone}
              </button>

              <button
                onClick={() => handleStartIncident("Money was deducted from my account via unauthorized UPI fraud.")}
                className="py-3 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 font-semibold text-xs text-center shadow-2xs transition-all active:scale-98"
              >
                {t.pillUpi}
              </button>

              <button
                onClick={() => {
                  setShowTypeInput(true);
                  setInputText("");
                }}
                className="py-3 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 font-semibold text-xs text-center shadow-2xs transition-all active:scale-98"
              >
                {t.pillOther}
              </button>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 2: GUIDANCE, ONE STEP AT A TIME (Exact match to drawing)*/}
        {/* ============================================================== */}
        {screen === "guidance" && incident && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            {/* Top Bar: Accident - step 1 of 4  +  Top Call Action */}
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
                    {getIncidentHeaderTitle()} - step {incident.current_step} of {incident.total_steps || 4}
                  </span>
                </div>

                {/* Context-aware top call button (e.g. Call 112 for Accident, Call 1930 for UPI fraud, Call 198 for SIM block) */}
                {(() => {
                  const callAct = getTopCallAction();
                  return (
                    <a
                      href={callAct.tel ? `tel:${callAct.tel}` : "#"}
                      className={`px-3 py-1 rounded-md font-bold text-xs flex items-center gap-1 shadow-2xs ${callAct.bg}`}
                    >
                      <Phone className="w-3 h-3 fill-current" />
                      <span>{callAct.label}</span>
                    </a>
                  );
                })()}
              </div>

              {/* Active Audio Playing Indicator Banner */}
              {isSpeaking && (
                <div className="mt-2.5 p-2 rounded-lg bg-blue-50 border border-blue-200 text-blue-800 text-[11px] font-semibold flex items-center justify-between animate-pulse">
                  <div className="flex items-center gap-1.5">
                    <Volume2 className="w-3.5 h-3.5" />
                    <span>Speaking instruction aloud...</span>
                  </div>
                  <button
                    onClick={stopSpeaking}
                    className="underline text-[10px] text-blue-900 font-bold"
                  >
                    Stop
                  </button>
                </div>
              )}

              {/* One screen, one step: Large text, read aloud */}
              <div className="mt-4 space-y-3">
                <h2 className="text-xl md:text-2xl font-black text-neutral-900 leading-tight">
                  {getStepTitle(incident.current_step_data, incident.next_action || "")}
                </h2>

                <p className="text-sm md:text-base font-semibold text-neutral-800 leading-relaxed">
                  {getStepText(incident.current_step_data, incident.message)}
                </p>

                {/* Safety Callout in soft yellow/amber box (e.g. "घायल को बेवजह न हिलाएँ") */}
                {getStepWarning(incident.current_step_data) && (
                  <div className="p-3 rounded-xl bg-[#FEF08A]/80 border border-[#FDE047] text-neutral-900 text-xs font-semibold flex items-center gap-2 mt-3">
                    <AlertTriangle className="w-4 h-4 text-amber-700 shrink-0" />
                    <span>{getStepWarning(incident.current_step_data)}</span>
                  </div>
                )}

                {/* Source · last checked date */}
                <p className="text-[11px] text-neutral-400 font-medium pt-1">
                  {incident.current_step_data?.source_info || "Source: Official Regulatory Protocol"}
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
                {t.doneNext}
              </button>

              {/* Below it: "Repeat" and "I can't do this", for someone who is stuck */}
              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => {
                    const stepPrompt = getStepText(incident.current_step_data, incident.message);
                    speak(stepPrompt);
                  }}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors"
                >
                  <Volume2 className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.repeat}</span>
                </button>

                <button
                  onClick={() => setShowStuckModal(true)}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold transition-colors text-center"
                >
                  {t.cantDoThis}
                </button>
              </div>

              {/* Tertiary bottom button: "🎤 Ask or add details" */}
              <button
                onClick={() => setShowDetailInput(!showDetailInput)}
                className="w-full py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors"
              >
                <Mic className="w-3.5 h-3.5 text-blue-600" />
                <span>{t.askDetails}</span>
              </button>

              {/* Expandable Add Details Form */}
              {showDetailInput && (
                <form onSubmit={handleAddDetail} className="mt-2 space-y-2 animate-in fade-in">
                  <input
                    type="text"
                    value={detailText}
                    onChange={(e) => setDetailText(e.target.value)}
                    placeholder="Location, vehicle number, or question..."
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
                  <span>{t.viewRecord}</span>
                  <ChevronRight className="w-3 h-3" />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 3: INCIDENT RECORD (Exact match to drawing)             */}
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
                    {t.recordTitle}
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

              {/* Timeline Cards: Time - you reported..., Time - you marked... */}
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

                {/* Uploaded Evidence Photos */}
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

            {/* Action Grid (Exact layout from 3. Incident record drawing) */}
            <div className="pt-6 space-y-2.5">
              {/* Row 1: Add photo | Edit */}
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
                  <span>{t.addPhoto}</span>
                </button>

                <button
                  onClick={() => setShowEditFactsModal(true)}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-semibold flex items-center justify-center gap-1.5 transition-colors"
                >
                  <Edit2 className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.edit}</span>
                </button>
              </div>

              {/* Row 2: Create complaint draft (Full Width) */}
              <button
                onClick={handleCreateDraft}
                className="w-full py-3 px-4 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-900 font-bold text-xs flex items-center justify-center gap-1.5 shadow-2xs transition-colors"
              >
                <FileText className="w-3.5 h-3.5 text-neutral-600" />
                <span>{t.createDraft}</span>
              </button>

              {/* Row 3: Delete record (Red outline button) */}
              <button
                onClick={handleDeleteRecord}
                className="w-full py-2.5 px-4 rounded-xl border border-red-200 bg-white hover:bg-red-50 text-red-600 font-semibold text-xs text-center transition-colors"
              >
                {t.deleteRecord}
              </button>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL: "I CAN'T DO THIS" (Stuck Assistance Fallback)           */}
        {/* ============================================================== */}
        {showStuckModal && incident && (
          <div className="absolute inset-0 bg-neutral-950/50 backdrop-blur-2xs flex items-end sm:items-center justify-center p-4 z-40 animate-in fade-in">
            <div className="bg-white rounded-2xl w-full max-w-sm p-5 shadow-2xl space-y-4 border border-neutral-200">
              <div className="flex items-center justify-between pb-2 border-b border-neutral-100">
                <span className="font-bold text-sm text-neutral-900 flex items-center gap-1.5">
                  <HelpCircle className="w-4 h-4 text-amber-600" />
                  <span>{t.stuckTitle}</span>
                </span>
                <button
                  onClick={() => setShowStuckModal(false)}
                  className="p-1 text-neutral-400 hover:text-neutral-900"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-2 text-xs text-neutral-700">
                <p className="font-semibold text-neutral-900">{t.stuckPrompt}</p>
                <p className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 leading-relaxed font-medium">
                  {getStepStuckAlternative(incident.current_step_data)}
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
                  {t.understood}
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
