"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import {
  ChevronRight,
  HelpCircle,
  Volume2,
  VolumeX,
  X,
  AlertCircle,
  Edit3,
  CheckCircle2,
  WifiOff,
  Phone,
} from "lucide-react";
import {
  GuidanceResponse,
  DocumentDraft,
  PlaybookStep,
  TimelineEvent,
  EmergencyCallBriefing,
} from "@/types/incident";
import {
  buildOfflineIncidentStart,
  buildOfflineClarification,
  buildOfflineNextStep,
  isOfflineIncident,
} from "@/lib/offlinePlaybooks";
import { Header, LangOption } from "@/components/layout/Header";
import { MainLayout } from "@/components/layout/MainLayout";
import { NIRNAYVoiceOrb, VoiceOrbState } from "@/components/voice/NIRNAYVoiceOrb";
import { useAudioAnalyser, AudioVisualizer } from "@/components/voice/AudioVisualizer";
import { VoiceStatus } from "@/components/voice/VoiceStatus";
import { VoiceControls } from "@/components/voice/VoiceControls";
import { QuickIncidentGrid } from "@/components/incident/IncidentCard";
import { GuidanceStep } from "@/components/incident/GuidanceStep";
import { IncidentTimeline } from "@/components/incident/IncidentTimeline";
import { SettingsModal } from "@/components/SettingsModal";
import { HistoryDrawer } from "@/components/HistoryDrawer";
import { EmergencyBriefingModal } from "@/components/EmergencyBriefingModal";

export type LangKey = "hinglish" | "en" | "hi" | "mr" | "bn" | "ta" | "gu";

interface TranslationBundle {
  key: LangKey;
  name: string;
  badge: string;
  speechCode: string;
  scriptAttr: "latin" | "devanagari" | "bengali" | "tamil" | "gujarati";
  htmlLang: string;
  homeHeadline: string;
  homeSupporting: string;
  tapToSpeak: string;
  tapToStop: string;
  tapToInterrupt: string;
  typeInstead: string;
  listeningLabel: string;
  processingLabel: string;
  speakingStatusLabel: string;
  clarifyStatusLabel: string;
  completedStatusLabel: string;
  errorStatusLabel: string;
  editTranscript: string;
  sendTranscript: string;
  retryMic: string;
  autoProceedHint: string;
  transcriptPlaceholder: string;
  privacyShort: string;
  privacyDetailsLabel: string;
  privacySummary: string;
  micPermissionError: string;
  micUnsupportedError: string;
  emergencyQuickLabel: string;
  emergencyQuickNote: string;
  cardsTitle: string;
  accidentTitle: string;
  accidentDesc: string;
  phoneTitle: string;
  phoneDesc: string;
  upiTitle: string;
  upiDesc: string;
  otherTitle: string;
  otherDesc: string;
  clarifyTitle: string;
  clarifySubtitle: string;
  tapToConfirm: string;
  doneNext: string;
  repeat: string;
  speakingLabel: string;
  cantDoThis: string;
  askDetails: string;
  viewRecord: string;
  recordTitle: string;
  addPhoto: string;
  edit: string;
  createDraft: string;
  deleteRecord: string;
  emptyTimeline: string;
  photosLabel: string;
  stuckTitle: string;
  stuckPrompt: string;
  understood: string;
  stepWord: string;
  ofWord: string;
  incidentAccident: string;
  incidentPhone: string;
  incidentUpi: string;
  incidentOther: string;
  casualHeader: string;
  casualPrompt: string;
  voiceFallbackNote: string;
  homeBtn: string;
  stepsBtn: string;
  historyLabel: string;
  settingsLabel: string;
  emergencyHeading: string;
  emergencyPrompt: string;
  emergencyDisclaimer: string;
  dial112: string;
  callBriefing: string;
  followUpLabel: string;
  understoodLabel: string;
  confirmedLabel: string;
  uncertainLabel: string;
  urgencyEmergency: string;
  urgencyUrgent: string;
  urgencyNormal: string;
  sourcesHeading: string;
  voiceDetailHint: string;
}

const TRANSLATIONS: Record<LangKey, TranslationBundle> = {
  hinglish: {
    key: "hinglish",
    name: "Hinglish",
    badge: "Hinglish",
    speechCode: "hi-IN",
    scriptAttr: "latin",
    htmlLang: "en",
    homeHeadline: "Bataiye, kya hua?",
    homeSupporting: "Aap apni baat kahiye. Hum aapko agla sahi kadam samjhayenge.",
    tapToSpeak: "Bolne ke liye circle dabaiye",
    tapToStop: "Sunna rokein",
    tapToInterrupt: "Awaaz rokein",
    typeInstead: "Type karke batayein",
    listeningLabel: "Sun raha hoon...",
    processingLabel: "Samajh raha hoon...",
    speakingStatusLabel: "Bol raha hoon...",
    clarifyStatusLabel: "Kripya confirm karein",
    completedStatusLabel: "Step poora mark hua",
    errorStatusLabel: "Mic uplabdh nahi hai",
    editTranscript: "Jo suna gaya use check ya edit karein",
    sendTranscript: "Bhejein",
    retryMic: "Mic retry karein",
    autoProceedHint: "Rukne par aage badhega",
    transcriptPlaceholder: "Yahan apni baat likhein ya bolkar check karein...",
    privacyShort: "Raw audio save nahi hota; history is browser me aur session token se isolated rehti hai.",
    privacyDetailsLabel: "Details",
    privacySummary:
      "NIRNAY raw audio save nahi karta; mic ke liye browser speech engine use ho sakta hai. OTP/PIN/password hata kar session data sirf is browser ke private token se backend par save hota hai (doosra browser ise dekh ya delete nahi kar sakta), aur server par Gemini key active hone par scrubbed text classification ke liye ja sakta hai. History is browser me rehti hai aur kabhi bhi delete ho sakti hai.",
    micPermissionError:
      "Mic band/denied hai — neeche type karein.",
    micUnsupportedError:
      "Is browser me mic nahi chalta — neeche type karein.",
    emergencyQuickLabel: "Emergency? Call 112",
    emergencyQuickNote: "Aap khud 112 dial karenge",
    cardsTitle: "Ya seedhe category chunein",
    accidentTitle: "Road Accident",
    accidentDesc: "Emergency help, immediate safety and next steps.",
    phoneTitle: "Phone Lost or Stolen",
    phoneDesc: "SIM block, UPI suraksha aur Phone block karein.",
    upiTitle: "Bank / UPI Fraud",
    upiDesc: "Secure your account and report financial fraud.",
    otherTitle: "Something Else",
    otherDesc: "Tell us what happened in your own words.",
    clarifyTitle: "Confirm Incident",
    clarifySubtitle: "Jo suna gaya aur pehchana gaya:",
    tapToConfirm: "Confirm karein:",
    doneNext: "Ho gaya",
    repeat: "Dobara boliye",
    speakingLabel: "Bol raha hoon",
    cantDoThis: "Nahi kar pa raha",
    askDetails: "Aur detail likhein",
    viewRecord: "Aapka record dekhein",
    recordTitle: "Aapka Incident Record",
    addPhoto: "Photo jodein",
    edit: "Facts badlein",
    createDraft: "Complaint draft banayein",
    deleteRecord: "Record delete karein",
    emptyTimeline: "Abhi koi timeline event record nahi hua hai.",
    photosLabel: "Attached Photos",
    stuckTitle: "Doosra Rasta",
    stuckPrompt: "Agar yeh step abhi mushkil lag raha hai:",
    understood: "Samajh gaya",
    stepWord: "Step",
    ofWord: "of",
    incidentAccident: "Road Accident",
    incidentPhone: "Phone Lost or Stolen",
    incidentUpi: "Bank / UPI Fraud",
    incidentOther: "Safety Guidance",
    casualHeader: "NIRNAY Assistant",
    casualPrompt: "Aur baat karne ke liye NIRNAY symbol dabaiye ya category chunein.",
    voiceFallbackNote: "Device par available fallback voice chal rahi hai.",
    homeBtn: "Home",
    stepsBtn: "Steps",
    historyLabel: "History",
    settingsLabel: "Settings",
    emergencyHeading: "Immediate Safety Priority",
    emergencyPrompt: "Turant khatra ho toh abhi 112 par call karein. App ka intezaar na karein.",
    emergencyDisclaimer:
      "NIRNAY apne aap emergency services ko call nahi karta. Call aapko khud initiate karna hoga.",
    dial112: "Call 112",
    callBriefing: "Call Briefing",
    followUpLabel: "Confirm karein:",
    understoodLabel: "NIRNAY ne samjha:",
    confirmedLabel: "Confirmed details:",
    uncertainLabel: "Confirm karna baaki:",
    urgencyEmergency: "Emergency",
    urgencyUrgent: "Urgent",
    urgencyNormal: "Calm Guidance",
    sourcesHeading: "Official Sources",
    voiceDetailHint: "Bolkar detail jodein",
  },
  en: {
    key: "en",
    name: "English",
    badge: "English",
    speechCode: "en-IN",
    scriptAttr: "latin",
    htmlLang: "en",
    homeHeadline: "Tell us what happened.",
    homeSupporting: "Speak naturally. We will help you understand the next right step.",
    tapToSpeak: "Tap circle to speak",
    tapToStop: "Stop listening",
    tapToInterrupt: "Stop speaking",
    typeInstead: "Type instead",
    listeningLabel: "Listening...",
    processingLabel: "Understanding...",
    speakingStatusLabel: "Speaking...",
    clarifyStatusLabel: "Please confirm this detail",
    completedStatusLabel: "Step marked complete",
    errorStatusLabel: "Microphone unavailable",
    editTranscript: "What was heard (review or edit)",
    sendTranscript: "Send",
    retryMic: "Retry mic",
    autoProceedHint: "Auto-proceeds on pause",
    transcriptPlaceholder: "Describe what happened...",
    privacyShort: "Audio is not saved; history stays in this browser with a private session token.",
    privacyDetailsLabel: "Details",
    privacySummary:
      "NIRNAY never records raw audio; your browser speech service may transcribe voice. OTPs, PINs, passwords, and card numbers are scrubbed first. Active session text is saved on the server tied only to this browser's private session token (other browsers cannot read or delete it), and scrubbed text may go to Gemini if configured. History stays in this browser and can be deleted anytime.",
    micPermissionError:
      "Mic access denied — type below.",
    micUnsupportedError:
      "Mic unavailable here — type below.",
    emergencyQuickLabel: "Emergency? Call 112",
    emergencyQuickNote: "You initiate the call",
    cardsTitle: "Or choose a situation",
    accidentTitle: "Road Accident",
    accidentDesc: "Emergency help, immediate safety and next steps.",
    phoneTitle: "Phone Lost or Stolen",
    phoneDesc: "SIM blocking, UPI safety and Phone block karein.",
    upiTitle: "Bank / UPI Fraud",
    upiDesc: "Secure your account and report financial fraud.",
    otherTitle: "Something Else",
    otherDesc: "Tell us what happened in your own words.",
    clarifyTitle: "Confirm Incident",
    clarifySubtitle: "Review what we heard and confirm:",
    tapToConfirm: "Confirm:",
    doneNext: "Done",
    repeat: "Repeat",
    speakingLabel: "Speaking",
    cantDoThis: "Can't do this",
    askDetails: "Add detail in text",
    viewRecord: "View incident record",
    recordTitle: "Your Incident Record",
    addPhoto: "Add photo",
    edit: "Edit facts",
    createDraft: "Create complaint draft",
    deleteRecord: "Delete record",
    emptyTimeline: "No timeline events recorded yet.",
    photosLabel: "Attached Evidence Photos",
    stuckTitle: "Alternative Option",
    stuckPrompt: "If you cannot complete this step right now:",
    understood: "Understood",
    stepWord: "Step",
    ofWord: "of",
    incidentAccident: "Road Accident",
    incidentPhone: "Phone Lost or Stolen",
    incidentUpi: "Bank / UPI Fraud",
    incidentOther: "Safety Guidance",
    casualHeader: "NIRNAY Assistant",
    casualPrompt: "Tap the NIRNAY symbol to keep speaking or select a category below.",
    voiceFallbackNote: "Using available fallback voice on this device.",
    homeBtn: "Home",
    stepsBtn: "Steps",
    historyLabel: "History",
    settingsLabel: "Settings",
    emergencyHeading: "Immediate Safety Priority",
    emergencyPrompt: "If anyone is in immediate danger, dial 112 now. Do not wait for this app.",
    emergencyDisclaimer:
      "NIRNAY never places calls automatically. You remain in control and initiate the call.",
    dial112: "Call 112",
    callBriefing: "Call Briefing",
    followUpLabel: "Confirm this detail:",
    understoodLabel: "What NIRNAY understood:",
    confirmedLabel: "Confirmed details:",
    uncertainLabel: "Details requiring confirmation:",
    urgencyEmergency: "Emergency",
    urgencyUrgent: "Urgent",
    urgencyNormal: "Calm Guidance",
    sourcesHeading: "Official Sources",
    voiceDetailHint: "Tap to speak detail",
  },
  hi: {
    key: "hi",
    name: "हिन्दी",
    badge: "हिन्दी",
    speechCode: "hi-IN",
    scriptAttr: "devanagari",
    htmlLang: "hi",
    homeHeadline: "बताइए, क्या हुआ?",
    homeSupporting: "आप अपनी बात कहिए। हम आपको अगला सही कदम समझाएंगे।",
    tapToSpeak: "बोलने के लिए गोले पर टैप करें",
    tapToStop: "सुनना रोकें",
    tapToInterrupt: "आवाज़ रोकें",
    typeInstead: "लिखकर बताएं",
    listeningLabel: "सुन रहा हूँ...",
    processingLabel: "समझ रहा हूँ...",
    speakingStatusLabel: "बोल रहा हूँ...",
    clarifyStatusLabel: "कृपया इस बात की पुष्टि करें",
    completedStatusLabel: "चरण पूरा चिह्नित",
    errorStatusLabel: "माइक उपलब्ध नहीं है",
    editTranscript: "जो सुना गया उसे जांचें या बदलें",
    sendTranscript: "भेजें",
    retryMic: "माइक फिर प्रयास करें",
    autoProceedHint: "रुकने पर आगे बढ़ेगा",
    transcriptPlaceholder: "अपनी स्थिति यहाँ लिखें...",
    privacyShort: "कच्चा ऑडियो सेव नहीं होता; हिस्ट्री इस ब्राउज़र में और सेशन निजी टोकन से सुरक्षित रहता है।",
    privacyDetailsLabel: "Details",
    privacySummary:
      "NIRNAY कच्चा ऑडियो सेव नहीं करता। माइक के लिए ब्राउज़र स्पीच सेवा का उपयोग हो सकता है। OTP, PIN, पासवर्ड और कार्ड नंबर पहले हटाए जाते हैं; सक्रिय घटना केवल इस ब्राउज़र के निजी टोकन से सर्वर पर सहेजी जाती है (कोई अन्य ब्राउज़र इसे देख या हटा नहीं सकता)। सर्वर पर Gemini सक्रिय होने पर साफ़ किया गया टेक्स्ट समझने के लिए भेजा जा सकता है। हिस्ट्री इस ब्राउज़र में रहती है और कभी भी हटाई जा सकती है।",
    micPermissionError:
      "माइक की अनुमति नहीं है — नीचे टाइप करें।",
    micUnsupportedError:
      "इस ब्राउज़र में माइक उपलब्ध नहीं — नीचे टाइप करें।",
    emergencyQuickLabel: "आपातकाल? 112 पर कॉल करें",
    emergencyQuickNote: "कॉल आप स्वयं करेंगे",
    cardsTitle: "या स्थिति चुनें",
    accidentTitle: "सड़क दुर्घटना",
    accidentDesc: "तत्काल मदद, सुरक्षा और अगले कदम।",
    phoneTitle: "फोन गुम या चोरी",
    phoneDesc: "सिम बंद करना, UPI सुरक्षा और फोन ब्लॉक करें मार्गदर्शन।",
    upiTitle: "बैंक / UPI धोखाधड़ी",
    upiDesc: "अपना खाता सुरक्षित करें और धोखाधड़ी की रिपोर्ट करें।",
    otherTitle: "कुछ और समस्या",
    otherDesc: "अपने शब्दों में बताएं कि क्या हुआ।",
    clarifyTitle: "घटना की पुष्टि",
    clarifySubtitle: "जो सुना गया और पहचाना गया:",
    tapToConfirm: "पुष्टि करें:",
    doneNext: "हो गया",
    repeat: "दोबारा बोलिए",
    speakingLabel: "बोल रहा हूँ",
    cantDoThis: "नहीं कर पा रहा",
    askDetails: "लिखकर विवरण जोड़ें",
    viewRecord: "अपना रिकॉर्ड देखें",
    recordTitle: "आपका घटना रिकॉर्ड",
    addPhoto: "फोटो जोड़ें",
    edit: "तथ्य बदलें",
    createDraft: "शिकायत पत्र तैयार करें",
    deleteRecord: "रिकॉर्ड हटाएं",
    emptyTimeline: "अभी कोई गतिविधि दर्ज नहीं है।",
    photosLabel: "संलग्न फोटो साक्ष्य",
    stuckTitle: "वैकल्पिक सहायता",
    stuckPrompt: "यदि आप यह चरण अभी पूरा नहीं कर पा रहे हैं:",
    understood: "समझ गया",
    stepWord: "चरण",
    ofWord: "/",
    incidentAccident: "सड़क दुर्घटना",
    incidentPhone: "फोन गुम या चोरी",
    incidentUpi: "बैंक / UPI धोखाधड़ी",
    incidentOther: "सुरक्षा मार्गदर्शन",
    casualHeader: "NIRNAY सहायक",
    casualPrompt: "बात जारी रखने के लिए NIRNAY चिह्न दबाएं या नीचे से विषय चुनें।",
    voiceFallbackNote: "इस डिवाइस पर उपलब्ध सहायक आवाज़ उपयोग की जा रही है।",
    homeBtn: "होम",
    stepsBtn: "चरण",
    historyLabel: "इतिहास",
    settingsLabel: "सेटिंग्स",
    emergencyHeading: "तत्काल सुरक्षा प्राथमिकता",
    emergencyPrompt: "यदि कोई तत्काल खतरे में है, तो तुरंत 112 पर कॉल करें। इस ऐप का इंतज़ार न करें।",
    emergencyDisclaimer:
      "NIRNAY अपने आप कॉल नहीं करता। नियंत्रण आपके पास है — कॉल आप स्वयं करेंगे।",
    dial112: "112 पर कॉल करें",
    callBriefing: "कॉल स्क्रिप्ट",
    followUpLabel: "पुष्टि करें:",
    understoodLabel: "NIRNAY ने यह समझा:",
    confirmedLabel: "पुष्ट जानकारी:",
    uncertainLabel: "पुष्टि शेष:",
    urgencyEmergency: "आपातकाल",
    urgencyUrgent: "तत्काल",
    urgencyNormal: "सामान्य मार्गदर्शन",
    sourcesHeading: "आधिकारिक स्रोत",
    voiceDetailHint: "बोलकर विवरण जोड़ें",
  },
  mr: {
    key: "mr",
    name: "मराठी",
    badge: "मराठी",
    speechCode: "mr-IN",
    scriptAttr: "devanagari",
    htmlLang: "mr",
    homeHeadline: "सांगा, काय झाले?",
    homeSupporting: "तुम्ही तुमची परिस्थिती सांगा. आम्ही पुढचे योग्य पाऊल समजावून सांगू.",
    tapToSpeak: "बोलण्यासाठी टॅप करा",
    tapToStop: "ऐकणे थांबवा",
    tapToInterrupt: "आवाज थांबवा",
    typeInstead: "लिहून सांगा",
    listeningLabel: "ऐकत आहे...",
    processingLabel: "तुमची परिस्थिती समजून घेत आहे...",
    speakingStatusLabel: "NIRNAY उत्तर देत आहे...",
    clarifyStatusLabel: "कृपया ही एक माहिती निश्चित करा",
    completedStatusLabel: "पाऊल पूर्ण नोंदवले",
    errorStatusLabel: "माइक उपलब्ध नाही",
    editTranscript: "ऐकलेला मजकूर तपासा किंवा बदला",
    sendTranscript: "पाठवा",
    retryMic: "माइक पुन्हा सुरू करा",
    autoProceedHint: "थांबल्यावर पुढे जाईल",
    transcriptPlaceholder: "काय झाले ते येथे लिहा...",
    privacyShort: "ऑडिओ जतन केला जात नाही; नोंदी फोनवर राहतात.",
    privacyDetailsLabel: "Details",
    privacySummary:
      "NIRNAY कच्चा ऑडिओ जतन करत नाही. ब्राउझरची स्पीच सेवा आवाजाचे रूपांतर करू शकते; जतन केलेल्या नोंदी स्थानिक राहतात व तुम्ही कधीही हटवू शकता.",
    micPermissionError:
      "माइकची परवानगी नाकारली गेली. पुन्हा प्रयत्न करा किंवा खाली टाइप करा.",
    micUnsupportedError:
      "या ब्राउझरमध्ये व्हॉइस ओळख उपलब्ध नाही. कृपया खाली टाइप करा.",
    emergencyQuickLabel: "आणीबाणी? 112 वर कॉल करा",
    emergencyQuickNote: "कॉल तुम्ही स्वतः कराल",
    cardsTitle: "किंवा परिस्थिती निवडा",
    accidentTitle: "रस्ता अपघात",
    accidentDesc: "तातडीची मदत, सुरक्षितता आणि पुढील पावले.",
    phoneTitle: "फोन हरवला किंवा चोरीला",
    phoneDesc: "सिम ब्लॉक, UPI सुरक्षा आणि फोन ब्लॉक मार्गदर्शन.",
    upiTitle: "बँक / UPI फसवणूक",
    upiDesc: "खाते सुरक्षित करा आणि आर्थिक फसवणुकीची तक्रार नोंदवा.",
    otherTitle: "इतर समस्या",
    otherDesc: "तुमच्या स्वतःच्या शब्दांत काय झाले ते सांगा.",
    clarifyTitle: "त्वरित तपासणी",
    clarifySubtitle: "योग्य मदतीसाठी कृपया खात्री करा:",
    tapToConfirm: "पर्याय निवडा:",
    doneNext: "झाले, पुढचे पाऊल",
    repeat: "पुन्हा ऐका",
    speakingLabel: "बोलत आहे",
    cantDoThis: "हे मला जमत नाहीये",
    askDetails: "लिहून माहिती जोडा",
    viewRecord: "तुमची नोंद पहा",
    recordTitle: "तुमची घटना नोंद",
    addPhoto: "फोटो जोडा",
    edit: "माहिती बदला",
    createDraft: "तक्रार पत्र तयार करा",
    deleteRecord: "नोंद हटवा",
    emptyTimeline: "अद्याप कोणतीही नोंद नाही.",
    photosLabel: "जोडलेले फोटो पुरावे",
    stuckTitle: "पर्यायी मार्ग",
    stuckPrompt: "जर हे पाऊल आत्ता पूर्ण करणे शक्य नसेल:",
    understood: "समजले",
    stepWord: "पाऊल",
    ofWord: "/",
    incidentAccident: "रस्ता अपघात",
    incidentPhone: "फोन हरवला किंवा चोरीला",
    incidentUpi: "बँक / UPI फसवणूक",
    incidentOther: "सुरक्षा मार्गदर्शन",
    casualHeader: "NIRNAY सोबती",
    casualPrompt: "पुढे बोलण्यासाठी NIRNAY चिन्ह दाबा किंवा खालील विषय निवडा.",
    voiceFallbackNote: "या डिव्हाइसवर मराठी आवाज नसल्याने सहाय्यक आवाजात ऐकवत आहे.",
    homeBtn: "होम",
    stepsBtn: "पावले",
    historyLabel: "नोंदी",
    settingsLabel: "सेटिंग्ज",
    emergencyHeading: "तात्काळ सुरक्षितता प्राधान्य",
    emergencyPrompt: "कोणीही तात्काळ धोक्यात असल्यास लगेच 112 वर कॉल करा. अॅपची वाट पाहू नका.",
    emergencyDisclaimer:
      "NIRNAY स्वतःहून कॉल करत नाही. कॉल करण्याची जबाबदारी व नियंत्रण तुमचे आहे.",
    dial112: "112 वर कॉल करा",
    callBriefing: "कॉल माहिती",
    followUpLabel: "खात्री करा:",
    understoodLabel: "NIRNAY ने हे समजले:",
    confirmedLabel: "निश्चित माहिती:",
    uncertainLabel: "खात्री बाकी:",
    urgencyEmergency: "आणीबाणी",
    urgencyUrgent: "तातडीचे",
    urgencyNormal: "शांत मार्गदर्शन",
    sourcesHeading: "पडताळलेले अधिकृत स्रोत",
    voiceDetailHint: "अधिक माहिती बोलण्यासाठी NIRNAY चिन्ह दाबा",
  },
  bn: {
    key: "bn",
    name: "বাংলা",
    badge: "বাংলা",
    speechCode: "bn-IN",
    scriptAttr: "bengali",
    htmlLang: "bn",
    homeHeadline: "বলুন, কী হয়েছে?",
    homeSupporting: "আপনার কথা বলুন। আমরা আপনাকে পরবর্তী সঠিক পদক্ষেপ বুঝিয়ে দেব।",
    tapToSpeak: "বলতে ট্যাপ করুন",
    tapToStop: "শোনা বন্ধ করুন",
    tapToInterrupt: "কথা থামান",
    typeInstead: "লিখে জানান",
    listeningLabel: "শুনছি...",
    processingLabel: "আপনার কথা বুঝে নিচ্ছি...",
    speakingStatusLabel: "NIRNAY উত্তর দিচ্ছে...",
    clarifyStatusLabel: "অনুগ্রহ করে এই বিষয়টি নিশ্চিত করুন",
    completedStatusLabel: "ধাপ সম্পন্ন হয়েছে",
    errorStatusLabel: "মাইক্রোফোন পাওয়া যায়নি",
    editTranscript: "শোনা কথাটি যাচাই বা সম্পাদনা করুন",
    sendTranscript: "পাঠান",
    retryMic: "আবার চেষ্টা করুন",
    autoProceedHint: "থামলে এগিয়ে যাবে",
    transcriptPlaceholder: "কী ঘটেছে তা লিখুন...",
    privacyShort: "অডিও সেভ হয় না; রেকর্ড আপনার ডিভাইসে থাকে।",
    privacyDetailsLabel: "Details",
    privacySummary:
      "NIRNAY কোনো কাঁচা অডিও সংরক্ষণ করে না। ব্রাউজার স্পিচ সার্ভিস কথা লিখতে সাহায্য করতে পারে; সংরক্ষিত রেকর্ড স্থানীয় থাকে এবং যেকোনো সময় মুছে ফেলা যায়।",
    micPermissionError:
      "মাইক্রোফোন অনুমতি পাওয়া যায়নি। আবার চেষ্টা করুন বা নিচে লিখুন।",
    micUnsupportedError:
      "এই ব্রাউজারে ভয়েস সাপোর্ট নেই। অনুগ্রহ করে নিচে লিখে জানান।",
    emergencyQuickLabel: "জরুরি অবস্থা? 112 কল করুন",
    emergencyQuickNote: "আপনি নিজেই কল করবেন",
    cardsTitle: "অথবা পরিস্থিতি বেছে নিন",
    accidentTitle: "সড়ক দুর্ঘটনা",
    accidentDesc: "জরুরি সহায়তা, তাৎক্ষণিক নিরাপত্তা ও পরবর্তী পদক্ষেপ।",
    phoneTitle: "ফোন হারানো বা চুরি",
    phoneDesc: "সিম ব্লক, UPI সুরক্ষা এবং ফোন ব্লক নির্দেশনা।",
    upiTitle: "ব্যাংক / UPI জালিয়াতি",
    upiDesc: "আপনার অ্যাকাউন্ট সুরক্ষিত করুন ও প্রতারণার অভিযোগ জানান।",
    otherTitle: "অন্য কিছু",
    otherDesc: "আপনার নিজের ভাষায় কী ঘটেছে বলুন।",
    clarifyTitle: "দ্রুত যাচাই",
    clarifySubtitle: "সঠিক সাহায্যের জন্য অনুগ্রহ করে নিশ্চিত করুন:",
    tapToConfirm: "উত্তর বেছে নিন:",
    doneNext: "হয়ে গেছে, পরের ধাপ",
    repeat: "আবার শুনুন",
    speakingLabel: "বলছে",
    cantDoThis: "এটা করতে পারছি না",
    askDetails: "লিখে তথ্য যোগ করুন",
    viewRecord: "আপনার রেকর্ড দেখুন",
    recordTitle: "আপনার ঘটনার রেকর্ড",
    addPhoto: "ছবি যুক্ত করুন",
    edit: "তথ্য সম্পাদনা",
    createDraft: "অভিযোগের খসড়া তৈরি করুন",
    deleteRecord: "রেকর্ড মুছুন",
    emptyTimeline: "এখনও কোনো তথ্য নথিভুক্ত হয়নি।",
    photosLabel: "সংযুক্ত ছবি",
    stuckTitle: "বিকল্প উপায়",
    stuckPrompt: "এখন এই ধাপটি করা সম্ভব না হলে:",
    understood: "বুঝেছি",
    stepWord: "ধাপ",
    ofWord: "/",
    incidentAccident: "সড়ক দুর্ঘটনা",
    incidentPhone: "ফোন হারানো বা চুরি",
    incidentUpi: "ব্যাংক / UPI জালিয়াতি",
    incidentOther: "নিরাপত্তা নির্দেশিকা",
    casualHeader: "NIRNAY সাথী",
    casualPrompt: "কথা বলতে NIRNAY চিহ্নে ট্যাপ করুন বা নিচে থেকে বেছে নিন।",
    voiceFallbackNote: "এই ডিভাইসে উপলব্ধ বিকল্প ভয়েসে শোনানো হচ্ছে।",
    homeBtn: "হোম",
    stepsBtn: "ধাপসমূহ",
    historyLabel: "ইতিহাস",
    settingsLabel: "সেটিংস",
    emergencyHeading: "জরুরি নিরাপত্তা অগ্রাধিকার",
    emergencyPrompt: "কেউ তাৎক্ষণিক বিপদে থাকলে এখনই 112 নম্বরে কল করুন।",
    emergencyDisclaimer: "NIRNAY নিজে থেকে কল করে না। আপনি নিজে কল শুরু করবেন।",
    dial112: "112 কল করুন",
    callBriefing: "কল স্ক্রিপ্ট",
    followUpLabel: "নিশ্চিত করুন:",
    understoodLabel: "NIRNAY যা বুঝেছে:",
    confirmedLabel: "নিশ্চিত তথ্য:",
    uncertainLabel: "যাচাই বাকি:",
    urgencyEmergency: "জরুরি",
    urgencyUrgent: "অবিলম্বে করণীয়",
    urgencyNormal: "স্বাভাবিক নির্দেশনা",
    sourcesHeading: "যাচাইকৃত সরকারি সূত্র",
    voiceDetailHint: "আরও তথ্য বলতে NIRNAY চিহ্নে ট্যাপ করুন",
  },
  ta: {
    key: "ta",
    name: "தமிழ்",
    badge: "தமிழ்",
    speechCode: "ta-IN",
    scriptAttr: "tamil",
    htmlLang: "ta",
    homeHeadline: "சொல்லுங்கள், என்ன நடந்தது?",
    homeSupporting: "உங்கள் நிலையைக் கூறுங்கள். அடுத்த சரியான படியை நாங்கள் விளக்குவோம்.",
    tapToSpeak: "பேச தட்டவும்",
    tapToStop: "கேட்பதை நிறுத்து",
    tapToInterrupt: "பேச்சை நிறுத்து",
    typeInstead: "தட்டச்சு செய்யவும்",
    listeningLabel: "கேட்கிறேன்...",
    processingLabel: "உங்கள் நிலையைப் புரிந்துகொள்கிறோம்...",
    speakingStatusLabel: "NIRNAY பதிலளிக்கிறது...",
    clarifyStatusLabel: "தயவுசெய்து இந்த விவரத்தை உறுதிப்படுத்தவும்",
    completedStatusLabel: "படி முடிந்தது",
    errorStatusLabel: "மைக்ரோஃபோன் கிடைக்கவில்லை",
    editTranscript: "கேட்டதைச் சரிபார்த்து திருத்தவும்",
    sendTranscript: "அனுப்பு",
    retryMic: "மீண்டும் முயற்சி",
    autoProceedHint: "நிறுத்தியதும் தொடரும்",
    transcriptPlaceholder: "என்ன நடந்தது என்று தட்டச்சு செய்யுங்கள்...",
    privacyShort: "ஆடியோ சேமிக்கப்படுவதில்லை; பதிவுகள் சாதனத்தில் இருக்கும்.",
    privacyDetailsLabel: "Details",
    privacySummary:
      "NIRNAY நேரடி ஆடியோவைச் சேமிப்பதில்லை. உலாவியின் பேச்சு சேவை குரலை உரையாக மாற்றலாம்; சேமிக்கப்பட்ட பதிவுகள் உள்ளூரில் இருக்கும், எப்போது வேண்டுமானாலும் நீக்கலாம்.",
    micPermissionError:
      "மைக் அனுமதி மறுக்கப்பட்டது. மீண்டும் முயற்சிக்கவும் அல்லது கீழே தட்டச்சு செய்யவும்.",
    micUnsupportedError:
      "இந்த உலாவியில் குரல் அறிதல் இல்லை. கீழே தட்டச்சு செய்யவும்.",
    emergencyQuickLabel: "அவசரமா? 112 அழைக்கவும்",
    emergencyQuickNote: "நீங்களே அழைப்பைத் தொடங்குவீர்கள்",
    cardsTitle: "அல்லது சூழ்நிலையைத் தேர்ந்தெடுக்கவும்",
    accidentTitle: "சாலை விபத்து",
    accidentDesc: "அவசர உதவி, உடனடி பாதுகாப்பு மற்றும் அடுத்த படிகள்.",
    phoneTitle: "போன் தொலைந்தது / திருடு",
    phoneDesc: "சிம் முடக்கம், UPI பாதுகாப்பு மற்றும் போன் பிளாக் வழிகாட்டல்.",
    upiTitle: "வங்கி / UPI மோசடி",
    upiDesc: "உங்கள் கணக்கைப் பாதுகாத்து நிதி மோசடியைப் புகாரளிக்கவும்.",
    otherTitle: "வேறு ஏதேனும்",
    otherDesc: "என்ன நடந்தது என்பதை உங்கள் சொந்த வார்த்தைகளில் சொல்லுங்கள்.",
    clarifyTitle: "விரைவு உறுதிப்படுத்தல்",
    clarifySubtitle: "சரியான வழிகாட்டுதலுக்கு உறுதிப்படுத்தவும்:",
    tapToConfirm: "பதிலைத் தேர்ந்தெடுக்கவும்:",
    doneNext: "முடிந்தது, அடுத்த படி",
    repeat: "மீண்டும் கேளுங்கள்",
    speakingLabel: "பேசுகிறது",
    cantDoThis: "செய்ய முடியவில்லை",
    askDetails: "எழுதி விவரம் சேர்க்கவும்",
    viewRecord: "பதிவைப் பார்க்கவும்",
    recordTitle: "உங்கள் நிகழ்வு பதிவு",
    addPhoto: "படம் சேர்க்கவும்",
    edit: "விவரம் திருத்து",
    createDraft: "புகார் வரைவு தயாரிக்கவும்",
    deleteRecord: "பதிவை நீக்கு",
    emptyTimeline: "இதுவரை பதிவுகள் எதுவும் இல்லை.",
    photosLabel: "இணைக்கப்பட்ட படங்கள்",
    stuckTitle: "மாற்று வழி",
    stuckPrompt: "இப்போது இதைச் செய்ய முடியாவிட்டால்:",
    understood: "புரிந்தது",
    stepWord: "படி",
    ofWord: "/",
    incidentAccident: "சாலை விபத்து",
    incidentPhone: "போன் தொலைந்தது / திருடு",
    incidentUpi: "வங்கி / UPI மோசடி",
    incidentOther: "பாதுகாப்பு வழிகாட்டி",
    casualHeader: "NIRNAY துணை",
    casualPrompt: "தொடர்ந்து பேச NIRNAY சின்னத்தைத் தட்டவும் அல்லது கீழே தேர்ந்தெடுக்கவும்.",
    voiceFallbackNote: "சாதனத்தில் உள்ள மாற்று குரல் பயன்படுத்தப்படுகிறது.",
    homeBtn: "முகப்பு",
    stepsBtn: "படிகள்",
    historyLabel: "வரலாறு",
    settingsLabel: "அமைப்புகள்",
    emergencyHeading: "உடனடி பாதுகாப்பு முன்னுரிமை",
    emergencyPrompt: "யாராவது உடனடி ஆபத்தில் இருந்தால் உடனே 112-ஐ அழைக்கவும்.",
    emergencyDisclaimer: "NIRNAY தானாக அழைப்புகளை மேற்கொள்ளாது. நீங்களே அழைப்பைத் தொடங்குவீர்கள்.",
    dial112: "112 அழைக்கவும்",
    callBriefing: "அழைப்பு குறிப்பு",
    followUpLabel: "உறுதிப்படுத்தவும்:",
    understoodLabel: "NIRNAY புரிந்துகொண்டது:",
    confirmedLabel: "உறுதிசெய்யப்பட்டவை:",
    uncertainLabel: "உறுதிப்படுத்த வேண்டியவை:",
    urgencyEmergency: "அவசரம்",
    urgencyUrgent: "உடனடி",
    urgencyNormal: "அமைதி வழிகாட்டல்",
    sourcesHeading: "சரிபார்க்கப்பட்ட அரசு ஆதாரங்கள்",
    voiceDetailHint: "கூடுதல் விவரம் பேச NIRNAY சின்னத்தைத் தட்டவும்",
  },
  gu: {
    key: "gu",
    name: "ગુજરાતી (Gujarati)",
    badge: "ગુજરાતી",
    speechCode: "gu-IN",
    scriptAttr: "gujarati",
    htmlLang: "gu",
    homeHeadline: "જણાવો શું થયું છે.",
    homeSupporting: "શાંતિથી બોલો. અમે તમને આગળનું યોગ્ય પગલું સમજવામાં મદદ કરીશું.",
    tapToSpeak: "બોલવા માટે ગોળ પર ટચ કરો",
    tapToStop: "સાંભળવાનું બંધ કરો",
    tapToInterrupt: "બોલવાનું બંધ કરો",
    typeInstead: "ટાઈપ કરીને જણાવો",
    listeningLabel: "સાંભળી રહ્યા છીએ...",
    processingLabel: "સમજી રહ્યા છીએ...",
    speakingStatusLabel: "બોલી રહ્યા છીએ...",
    clarifyStatusLabel: "કૃપા કરીને આ વિગત તપાસો",
    completedStatusLabel: "પગલું પૂર્ણ થયું",
    errorStatusLabel: "માઇક્રોફોન ઉપલબ્ધ નથી",
    editTranscript: "અમે જે સાંભળ્યું (સુધારો કે ચકાસો)",
    sendTranscript: "મોકલો",
    retryMic: "ફરી બોલો",
    autoProceedHint: "રોકાશો એટલે આપમેળે આગળ વધશે",
    transcriptPlaceholder: "શું થયું તે અહીં લખો...",
    privacyShort: "ઓડિયો સાચવવામાં આવતો નથી; ઇતિહાસ તમારા બ્રાઉઝરમાં ખાનગી ટોકન સાથે રહે છે.",
    privacyDetailsLabel: "વિગત",
    privacySummary:
      "NIRNAY ક્યારેય ઓડિયો રેકોર્ડ કરતું નથી; બ્રાઉઝરની વૉઇસ સેવા લખાણમાં ફેરવી શકે છે. OTP, PIN, પાસવર્ડ અને કાર્ડ નંબર પહેલાં હટાવી દેવામાં આવે છે. ઇતિહાસ તમારા બ્રાઉઝરમાં જ રહે છે અને ગમે ત્યારે કાઢી શકાય છે.",
    micPermissionError: "માઇકની પરવાનગી નથી — નીચે ટાઈપ કરો.",
    micUnsupportedError: "અહીં માઇક ઉપલબ્ધ નથી — નીચે ટાઈપ કરો.",
    emergencyQuickLabel: "ઈમરજન્સી? 112 પર કોલ કરો",
    emergencyQuickNote: "કોલ તમે જ કરશો",
    cardsTitle: "અથવા વિકલ્પ પસંદ કરો",
    accidentTitle: "માર્ગ અકસ્માત",
    accidentDesc: "તાત્કાલિક સુરક્ષા અને આગળના પગલાં.",
    phoneTitle: "ફોન ચોરી કે ખોવાયો",
    phoneDesc: "SIM બ્લોક, UPI સુરક્ષા અને ફોન લોક કરો.",
    upiTitle: "બેંક / UPI ફ્રોડ",
    upiDesc: "ખાતું સુરક્ષિત કરો અને તરત રિપોર્ટ કરો.",
    otherTitle: "અન્ય કોઈ વાત",
    otherDesc: "તમારા શબ્દોમાં જણાવો કે શું થયું છે.",
    clarifyTitle: "માહિતીની પુષ્ટિ કરો",
    clarifySubtitle: "અમે જે સાંભળ્યું તેની પુષ્ટિ કરો:",
    tapToConfirm: "પુષ્ટિ કરો:",
    doneNext: "પૂર્ણ, આગળ વધો",
    repeat: "ફરી સાંભળો",
    speakingLabel: "બોલી રહ્યા છીએ",
    cantDoThis: "અત્યારે આ શક્ય નથી",
    askDetails: "લખીને વધુ વિગત ઉમેરો",
    viewRecord: "ઘટના રેકોર્ડ જુઓ",
    recordTitle: "તમારો ઘટના રેકોર્ડ",
    addPhoto: "ફોટો ઉમેરો",
    edit: "વિગતો સુધારો",
    createDraft: "ફરિયાદ ડ્રાફ્ટ બનાવો",
    deleteRecord: "રેકોર્ડ કાઢી નાખો",
    emptyTimeline: "હજુ સુધી કોઈ સમયરેખા નોંધાયેલી નથી.",
    photosLabel: "જોડાયેલા પુરાવાના ફોટા",
    stuckTitle: "વૈકલ્પિક રસ્તો",
    stuckPrompt: "જો અત્યારે આ પગલું શક્ય ન હોય:",
    understood: "સમજાયું",
    stepWord: "પગલું",
    ofWord: "માંથી",
    incidentAccident: "માર્ગ અકસ્માત",
    incidentPhone: "ફોન ચોરી / ખોવાયો",
    incidentUpi: "બેંક / UPI ફ્રોડ",
    incidentOther: "સુરક્ષા માર્ગદર્શન",
    casualHeader: "NIRNAY સહાયક",
    casualPrompt: "આગળ વાત કરવા માટે NIRNAY ચિહ્ન દબાવો અથવા નીચેથી વિકલ્પ પસંદ કરો.",
    voiceFallbackNote: "આ ડિવાઇસનો ઉપલબ્ધ વૉઇસ વપરાઈ રહ્યો છે.",
    homeBtn: "હોમ",
    stepsBtn: "પગલાં",
    historyLabel: "ઇતિહાસ",
    settingsLabel: "સેટિંગ્સ",
    emergencyHeading: "તાત્કાલિક સુરક્ષા પ્રાથમિકતા",
    emergencyPrompt: "જો કોઈને તરત જોખમ હોય, તો હમણાં જ 112 ડાયલ કરો.",
    emergencyDisclaimer: "NIRNAY આપમેળે કોલ કરતું નથી. કોલ તમે જ શરૂ કરો છો.",
    dial112: "112 ડાયલ કરો",
    callBriefing: "કોલ સારાંશ",
    followUpLabel: "આ વિગત તપાસો:",
    understoodLabel: "NIRNAY શું સમજ્યું:",
    confirmedLabel: "પુષ્ટિ થયેલ વિગતો:",
    uncertainLabel: "પુષ્ટિ માટે બાકી વિગતો:",
    urgencyEmergency: "તાત્કાલિક",
    urgencyUrgent: "મહત્વપૂર્ણ",
    urgencyNormal: "શાંત માર્ગદર્શન",
    sourcesHeading: "અધિકૃત સરકારી સ્ત્રોતો",
    voiceDetailHint: "વધુ વિગત કહેવા NIRNAY ચિહ્ન દબાવો",
  },
};

const ACTIVE_LANG_KEYS: LangKey[] = ["hinglish", "en", "hi", "mr", "bn", "ta", "gu"];

const LANG_OPTIONS: LangOption[] = [
  { key: "hinglish", name: "Hinglish", badge: "Hinglish" },
  { key: "en", name: "English", badge: "English" },
  { key: "hi", name: "हिन्दी (Hindi)", badge: "हिन्दी" },
  { key: "mr", name: "मराठी (Marathi)", badge: "मराठी" },
  { key: "bn", name: "বাংলা (Bengali)", badge: "বাংলা" },
  { key: "ta", name: "தமிழ் (Tamil)", badge: "தமிழ்" },
  { key: "gu", name: "ગુજરાતી (Gujarati)", badge: "ગુજરાતી" },
];

const SPEECH_HUMAN_NAME: Record<string, string> = {
  "hi-IN": "Hindi",
  "en-IN": "English (India)",
  "mr-IN": "Marathi",
  "bn-IN": "Bengali",
  "ta-IN": "Tamil",
  "gu-IN": "Gujarati",
};

const ZERO_BANDS: [number, number, number, number, number] = [0, 0, 0, 0, 0];
const SESSION_STORAGE_KEY = "nirnay_session_id";
const HISTORY_STORAGE_KEY = "nirnay_browser_history";

interface StoredHistoryItem {
  incident_id: string;
  incident_type: string;
  created_at: string;
  original_transcript: string;
  completed_steps?: number[];
  snapshot?: GuidanceResponse;
}

function getBrowserSessionToken(): string {
  if (typeof window === "undefined") return "";
  let token = localStorage.getItem(SESSION_STORAGE_KEY) || "";
  if (token.length < 16) {
    token =
      typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
        ? `${crypto.randomUUID()}-${Math.random().toString(36).slice(2, 10)}`
        : `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}-${Math.random().toString(36).slice(2)}`;
    localStorage.setItem(SESSION_STORAGE_KEY, token);
  }
  return token;
}

function sessionHeaders(includeJson = true): Record<string, string> {
  const headers: Record<string, string> = {};
  if (includeJson) headers["Content-Type"] = "application/json";
  const token = getBrowserSessionToken();
  if (token) headers["X-Nirnay-Session"] = token;
  return headers;
}

function readBrowserHistory(): StoredHistoryItem[] {
  if (typeof window === "undefined") return [];
  try {
    const raw = localStorage.getItem(HISTORY_STORAGE_KEY);
    return raw ? (JSON.parse(raw) as StoredHistoryItem[]) : [];
  } catch {
    return [];
  }
}

function upsertBrowserHistory(inc: GuidanceResponse): StoredHistoryItem[] {
  if (typeof window === "undefined" || !inc.incident_id) return [];
  const item: StoredHistoryItem = {
    incident_id: inc.incident_id,
    incident_type: inc.incident_type,
    created_at: new Date().toISOString(),
    original_transcript: String(inc.confirmed_facts?.initial_statement || inc.message || ""),
    completed_steps: inc.completed_steps || [],
    snapshot: inc,
  };
  const prev = readBrowserHistory().filter((x) => x.incident_id !== inc.incident_id);
  const next = [item, ...prev].slice(0, 30);
  try {
    localStorage.setItem(HISTORY_STORAGE_KEY, JSON.stringify(next));
  } catch {}
  return next;
}

function removeFromBrowserHistory(incidentId: string): StoredHistoryItem[] {
  if (typeof window === "undefined") return [];
  const next = readBrowserHistory().filter((x) => x.incident_id !== incidentId);
  try {
    localStorage.setItem(HISTORY_STORAGE_KEY, JSON.stringify(next));
  } catch {}
  return next;
}

function clearBrowserHistory(): void {
  if (typeof window === "undefined") return;
  try {
    localStorage.removeItem(HISTORY_STORAGE_KEY);
  } catch {}
}

export default function Home() {
  const [screen, setScreen] = useState<"home" | "clarify" | "guidance" | "record">("home");

  // Separate handling for Interface Language, Speech Recognition Language, and Response Language
  const [interfaceLang, setInterfaceLang] = useState<LangKey>("hinglish");
  const [speechLang, setSpeechLang] = useState<string>("hi-IN");
  const [responseLang, setResponseLang] = useState<LangKey>("hinglish");
  const [voiceGender, setVoiceGender] = useState<"female" | "male">("female");
  const [enableTTS, setEnableTTS] = useState<boolean>(true);

  const [incident, setIncident] = useState<GuidanceResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [isOfflineMode, setIsOfflineMode] = useState<boolean>(false);
  const [isEditingHeard, setIsEditingHeard] = useState<boolean>(false);
  const [heardDraftText, setHeardDraftText] = useState<string>("");

  // Voice & Transcript State
  const [showTypeInput, setShowTypeInput] = useState<boolean>(false);
  const [inputText, setInputText] = useState<string>("");
  const [isListening, setIsListening] = useState<boolean>(false);
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const [completedFlash, setCompletedFlash] = useState<boolean>(false);
  const [speechSupported, setSpeechSupported] = useState<boolean>(true);
  const recognitionRef = useRef<any>(null);

  // Never run getUserMedia simultaneously with Web SpeechRecognition (prevents Android Chrome mic lockout)
  const { audioLevel, bandLevels } = useAudioAnalyser(false);

  // Real TTS Speaking Playback State (Backend Neural TTS + Web Audio Analyser + Fallback)
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [speakingLevel, setSpeakingLevel] = useState<number>(0);
  const [speakingBands, setSpeakingBands] =
    useState<[number, number, number, number, number]>(ZERO_BANDS);
  const [voiceFallbackUsed, setVoiceFallbackUsed] = useState<boolean>(false);
  const voicesRef = useRef<SpeechSynthesisVoice[]>([]);
  const speakSeqRef = useRef<number>(0);
  const speakTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const decayRafRef = useRef<number | null>(null);
  const lastBoundaryRef = useRef<number>(0);
  const ttsAbortRef = useRef<AbortController | null>(null);
  const neuralAudioRef = useRef<HTMLAudioElement | null>(null);
  const neuralUrlRef = useRef<string | null>(null);
  const ttsAudioCtxRef = useRef<AudioContext | null>(null);
  const ttsAnalyserRef = useRef<AnalyserNode | null>(null);
  const audioUnlockedRef = useRef<boolean>(false);

  const unlockMobileAudio = useCallback(() => {
    if (typeof window === "undefined" || audioUnlockedRef.current) return;
    try {
      if (!neuralAudioRef.current) {
        neuralAudioRef.current = new Audio();
      }
      const el = neuralAudioRef.current;
      el.src =
        "data:audio/wav;base64,UklGRigAAABXQVZFZm10IBIAAAABAAEARKwAAIhYAQACABAAAABkYXRhAgAAAAEA";
      const playPromise = el.play();
      if (playPromise && typeof playPromise.then === "function") {
        playPromise
          .then(() => {
            audioUnlockedRef.current = true;
          })
          .catch(() => {});
      }
    } catch {}
  }, []);

  // Modals & History
  const [showSettings, setShowSettings] = useState<boolean>(false);
  const [showHistory, setShowHistory] = useState<boolean>(false);
  const [historyList, setHistoryList] = useState<any[]>([]);
  const [showStuckModal, setShowStuckModal] = useState<boolean>(false);
  const [showDraftModal, setShowDraftModal] = useState<boolean>(false);
  const [draftData, setDraftData] = useState<DocumentDraft | null>(null);
  const [showEditFactsModal, setShowEditFactsModal] = useState<boolean>(false);
  const [editFactText, setEditFactText] = useState<string>("");
  const [showBriefingModal, setShowBriefingModal] = useState<boolean>(false);
  const [briefingData, setBriefingData] = useState<EmergencyCallBriefing | null>(null);

  // Refs avoiding stale Web Speech closures
  const silenceTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const currentTranscriptRef = useRef<string>("");
  const hasSubmittedSessionRef = useRef<boolean>(false);
  const screenRef = useRef(screen);
  const incidentRef = useRef(incident);
  const isLoadingRef = useRef(isLoading);
  const responseLangRef = useRef(responseLang);
  const enableTTSRef = useRef(enableTTS);

  const voiceGenderRef = useRef<"female" | "male">(voiceGender);

  screenRef.current = screen;
  incidentRef.current = incident;
  isLoadingRef.current = isLoading;
  responseLangRef.current = responseLang;
  enableTTSRef.current = enableTTS;
  voiceGenderRef.current = voiceGender;

  const t = TRANSLATIONS[interfaceLang] || TRANSLATIONS.hinglish;

  // Load saved preferences once on mount
  useEffect(() => {
    if (typeof window === "undefined") return;
    const savedUi = localStorage.getItem("nirnay_lang") as LangKey;
    const savedSpeech = localStorage.getItem("nirnay_speech_lang");
    const savedResp = localStorage.getItem("nirnay_resp_lang") as LangKey;
    const savedGender = localStorage.getItem("nirnay_voice_gender");
    if (savedGender === "male" || savedGender === "female") {
      setVoiceGender(savedGender);
    }
    if (savedUi && ACTIVE_LANG_KEYS.includes(savedUi) && TRANSLATIONS[savedUi]) {
      const safeResp = savedResp && ACTIVE_LANG_KEYS.includes(savedResp) ? savedResp : savedUi;
      setInterfaceLang(savedUi);
      setResponseLang(safeResp);
      setSpeechLang(savedSpeech || TRANSLATIONS[savedUi].speechCode);
    } else if (savedUi) {
      setInterfaceLang("hinglish");
      setResponseLang("hinglish");
      setSpeechLang(TRANSLATIONS.hinglish.speechCode);
    }
    // Pre-warm backend silently so cloud free-tier instances wake up before user speaks
    fetch("/api/v1/health").catch(() => {});
  }, []);

  // Sync browser TTS voices cleanly
  useEffect(() => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    const syncVoices = () => {
      const list = window.speechSynthesis.getVoices();
      if (list && list.length > 0) voicesRef.current = list;
    };
    syncVoices();
    window.speechSynthesis.onvoiceschanged = syncVoices;
    return () => {
      window.speechSynthesis.onvoiceschanged = null;
    };
  }, []);

  const handleSelectInterfaceLang = (langKey: string) => {
    const key = (TRANSLATIONS[langKey as LangKey] ? langKey : "hinglish") as LangKey;
    setInterfaceLang(key);
    setResponseLang(key);
    setSpeechLang(TRANSLATIONS[key].speechCode);
    setVoiceFallbackUsed(false);
    if (typeof window !== "undefined") {
      localStorage.setItem("nirnay_lang", key);
      localStorage.setItem("nirnay_resp_lang", key);
      localStorage.setItem("nirnay_speech_lang", TRANSLATIONS[key].speechCode);
    }
  };

  const handleSelectSpeechLang = (code: string) => {
    setSpeechLang(code);
    if (typeof window !== "undefined") {
      localStorage.setItem("nirnay_speech_lang", code);
    }
  };

  const handleSelectResponseLang = (langKey: string) => {
    const key = (TRANSLATIONS[langKey as LangKey] ? langKey : "hinglish") as LangKey;
    setResponseLang(key);
    if (typeof window !== "undefined") {
      localStorage.setItem("nirnay_resp_lang", key);
    }
  };

  const handleSelectVoiceGender = (gender: "female" | "male") => {
    setVoiceGender(gender);
    if (typeof window !== "undefined") {
      localStorage.setItem("nirnay_voice_gender", gender);
    }
  };

  const stopSpeaking = useCallback(() => {
    speakSeqRef.current += 1;
    if (speakTimerRef.current) {
      clearTimeout(speakTimerRef.current);
      speakTimerRef.current = null;
    }
    if (ttsAbortRef.current) {
      ttsAbortRef.current.abort();
      ttsAbortRef.current = null;
    }
    if (neuralAudioRef.current) {
      try {
        neuralAudioRef.current.pause();
        neuralAudioRef.current.currentTime = 0;
        neuralAudioRef.current.onplay = null;
        neuralAudioRef.current.onended = null;
        neuralAudioRef.current.onerror = null;
      } catch {}
    }
    if (neuralUrlRef.current) {
      try {
        URL.revokeObjectURL(neuralUrlRef.current);
      } catch {}
      neuralUrlRef.current = null;
    }
    if (ttsAudioCtxRef.current) {
      try {
        ttsAudioCtxRef.current.close();
      } catch {}
      ttsAudioCtxRef.current = null;
      ttsAnalyserRef.current = null;
    }
    if (decayRafRef.current !== null) {
      cancelAnimationFrame(decayRafRef.current);
      decayRafRef.current = null;
    }
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    setIsSpeaking(false);
    setSpeakingLevel(0);
    setSpeakingBands(ZERO_BANDS);
  }, []);

  // Playback-synchronized speaking waveform loop (live neural AnalyserNode or fallback envelope)
  useEffect(() => {
    if (!isSpeaking) {
      if (decayRafRef.current !== null) {
        cancelAnimationFrame(decayRafRef.current);
        decayRafRef.current = null;
      }
      setSpeakingLevel(0);
      setSpeakingBands(ZERO_BANDS);
      return;
    }

    const tick = () => {
      const analyser = ttsAnalyserRef.current;
      const audioEl = neuralAudioRef.current;

      if (analyser && audioEl && !audioEl.paused && !audioEl.ended) {
        const freq = new Uint8Array(analyser.frequencyBinCount);
        analyser.getByteFrequencyData(freq);
        const avg = (s: number, e: number) => {
          let sum = 0;
          const end = Math.min(freq.length, e);
          const count = Math.max(1, end - s);
          for (let i = s; i < end; i++) sum += freq[i];
          return Math.min(1, sum / count / 160);
        };
        const bands: [number, number, number, number, number] = [
          avg(1, 4),
          avg(4, 10),
          avg(10, 20),
          avg(20, 32),
          avg(32, 48),
        ];
        const overall = Math.min(1, (bands[0] + bands[1] + bands[2] + bands[3] + bands[4]) / 4.2);
        setSpeakingLevel(overall);
        setSpeakingBands(bands);
        decayRafRef.current = requestAnimationFrame(tick);
        return;
      }

      const now = performance.now();
      const sinceBoundary = now - lastBoundaryRef.current;
      const boundaryDecay = Math.max(0, 1 - sinceBoundary / 280);
      const gentleEnvelope =
        sinceBoundary < 500
          ? 0.25 + boundaryDecay * 0.65
          : 0.28 + Math.abs(Math.sin(now / 210)) * 0.35;

      setSpeakingLevel(gentleEnvelope);
      setSpeakingBands([
        gentleEnvelope * 0.55,
        gentleEnvelope * 0.82,
        gentleEnvelope,
        gentleEnvelope * 0.85,
        gentleEnvelope * 0.52,
      ]);

      const stillBrowserSpeaking =
        typeof window !== "undefined" && Boolean(window.speechSynthesis?.speaking);
      const stillNeuralPlaying =
        Boolean(audioEl && !audioEl.paused && !audioEl.ended);

      if (stillBrowserSpeaking || stillNeuralPlaying) {
        decayRafRef.current = requestAnimationFrame(tick);
      } else {
        setIsSpeaking(false);
      }
    };

    decayRafRef.current = requestAnimationFrame(tick);
    return () => {
      if (decayRafRef.current !== null) {
        cancelAnimationFrame(decayRafRef.current);
        decayRafRef.current = null;
      }
    };
  }, [isSpeaking]);

  const speakBrowserFallback = useCallback(
    (primaryText: string, alternatives?: { hi?: string; hinglish?: string; en?: string }) => {
      if (typeof window === "undefined" || !("speechSynthesis" in window)) {
        setIsSpeaking(false);
        return;
      }
      const voices =
        voicesRef.current.length > 0
          ? voicesRef.current
          : window.speechSynthesis.getVoices();
      if (voices.length > 0) voicesRef.current = voices;

      const pickNaturalVoice = (candidates: SpeechSynthesisVoice[]) => {
        if (candidates.length === 0) return undefined;
        return (
          candidates.find((v) =>
            /natural|google|swara|madhur|kalpana|lekha|rishi|neerja/i.test(v.name)
          ) || candidates[0]
        );
      };

      const byPrefix = (prefix: string) =>
        voices.filter((v) => v.lang.toLowerCase().startsWith(prefix.toLowerCase()));

      const activeKey = responseLangRef.current;
      let targetText = primaryText;
      let chosenVoice: SpeechSynthesisVoice | undefined;
      let chosenLang = TRANSLATIONS[activeKey].speechCode;
      let fallback = false;

      if (activeKey === "en") {
        chosenVoice = pickNaturalVoice([...byPrefix("en-IN"), ...byPrefix("en")]);
        chosenLang = chosenVoice?.lang || "en-IN";
      } else if (activeKey === "hinglish") {
        const hiVoices = byPrefix("hi");
        if (hiVoices.length > 0 && alternatives?.hi) {
          targetText = alternatives.hi;
          chosenVoice = pickNaturalVoice(hiVoices);
          chosenLang = chosenVoice?.lang || "hi-IN";
        } else {
          chosenVoice =
            hiVoices.length > 0
              ? pickNaturalVoice(hiVoices)
              : pickNaturalVoice([...byPrefix("en-IN"), ...byPrefix("en")]);
          chosenLang = chosenVoice?.lang || "hi-IN";
        }
      } else if (activeKey === "hi") {
        const hiVoices = byPrefix("hi");
        if (hiVoices.length > 0) {
          chosenVoice = pickNaturalVoice(hiVoices);
          chosenLang = chosenVoice?.lang || "hi-IN";
        } else {
          targetText = alternatives?.hinglish || alternatives?.en || primaryText;
          chosenVoice = pickNaturalVoice([...byPrefix("en-IN"), ...byPrefix("en")]);
          chosenLang = chosenVoice?.lang || "en-IN";
          fallback = Boolean(alternatives?.hinglish || alternatives?.en);
        }
      } else if (activeKey === "mr") {
        const mrVoices = byPrefix("mr");
        const hiVoices = byPrefix("hi");
        if (mrVoices.length > 0) {
          chosenVoice = pickNaturalVoice(mrVoices);
          chosenLang = chosenVoice?.lang || "mr-IN";
        } else if (hiVoices.length > 0) {
          chosenVoice = pickNaturalVoice(hiVoices);
          chosenLang = chosenVoice?.lang || "hi-IN";
          fallback = true;
        } else {
          targetText = alternatives?.hinglish || alternatives?.en || primaryText;
          chosenVoice = pickNaturalVoice([...byPrefix("en-IN"), ...byPrefix("en")]);
          chosenLang = chosenVoice?.lang || "en-IN";
          fallback = true;
        }
      } else if (activeKey === "bn" || activeKey === "ta" || activeKey === "gu") {
        const nativeVoices = byPrefix(activeKey);
        if (nativeVoices.length > 0) {
          chosenVoice = pickNaturalVoice(nativeVoices);
          chosenLang = chosenVoice?.lang || `${activeKey}-IN`;
        } else {
          const hiVoices = byPrefix("hi");
          if (hiVoices.length > 0 && alternatives?.hi) {
            targetText = alternatives.hi;
            chosenVoice = pickNaturalVoice(hiVoices);
            chosenLang = chosenVoice?.lang || "hi-IN";
          } else {
            targetText = alternatives?.en || primaryText;
            chosenVoice = pickNaturalVoice([...byPrefix("en-IN"), ...byPrefix("en")]);
            chosenLang = chosenVoice?.lang || "en-IN";
          }
          fallback = true;
        }
      }

      setVoiceFallbackUsed(fallback);

      const utterance = new SpeechSynthesisUtterance(targetText);
      utterance.lang = chosenLang;
      utterance.rate = 0.94;
      utterance.pitch = 0.98;
      if (chosenVoice) utterance.voice = chosenVoice;

      utterance.onstart = () => {
        lastBoundaryRef.current = performance.now();
        setIsSpeaking(true);
      };
      utterance.onboundary = () => {
        lastBoundaryRef.current = performance.now();
      };
      utterance.onend = () => setIsSpeaking(false);
      utterance.onerror = () => setIsSpeaking(false);

      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(utterance);
    },
    []
  );

  const speak = useCallback(
    (
      primaryText: string,
      alternatives?: { hi?: string; hinglish?: string; en?: string },
      speechStyle: string = "calm"
    ) => {
      if (!enableTTSRef.current || typeof window === "undefined" || !primaryText) {
        return;
      }

      stopSpeaking();
      const seq = speakSeqRef.current;

      const performSpeak = async (activeSeq: number) => {
        if (activeSeq !== speakSeqRef.current) return;

        // Avoid failing /api/v1/voice/tts calls when already running in offline fallback mode
        if (isOfflineIncident(incidentRef.current)) {
          speakBrowserFallback(primaryText, alternatives);
          return;
        }

        const activeKey = responseLangRef.current;
        const gender = voiceGenderRef.current;
        const voiceByLangGender: Record<string, { female: string; male: string }> = {
          hinglish: { female: "hi-IN-SwaraNeural", male: "hi-IN-MadhurNeural" },
          hi: { female: "hi-IN-SwaraNeural", male: "hi-IN-MadhurNeural" },
          en: { female: "en-IN-NeerjaExpressiveNeural", male: "en-IN-PrabhatNeural" },
          mr: { female: "mr-IN-AarohiNeural", male: "mr-IN-ManoharNeural" },
          bn: { female: "bn-IN-TanishaaNeural", male: "bn-IN-BashkarNeural" },
          ta: { female: "ta-IN-PallaviNeural", male: "ta-IN-ValluvarNeural" },
          gu: { female: "gu-IN-DhwaniNeural", male: "gu-IN-NiranjanNeural" },
        };
        const selectedVoiceId =
          voiceByLangGender[activeKey]?.[gender] || "hi-IN-SwaraNeural";

        // Send Devanagari text for Hinglish neural speech so hi-IN voices pronounce naturally without English phonetics
        const hasDevanagariAlt =
          activeKey === "hinglish" &&
          Boolean(alternatives?.hi && /[\u0900-\u097F]/.test(alternatives.hi));
        const ttsPayloadText = hasDevanagariAlt ? alternatives!.hi! : primaryText;
        const ttsPayloadLang = hasDevanagariAlt ? "hi" : activeKey;

        const controller = new AbortController();
        ttsAbortRef.current = controller;

        try {
          const res = await fetch("/api/v1/voice/tts", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            signal: controller.signal,
            body: JSON.stringify({
              text: ttsPayloadText,
              language: ttsPayloadLang,
              speech_style: speechStyle || "calm",
              voice_id: selectedVoiceId,
            }),
          });

          if (activeSeq !== speakSeqRef.current || controller.signal.aborted) return;

          if (!res.ok) {
            throw new Error(`Neural TTS unavailable (${res.status})`);
          }

          const blob = await res.blob();
          if (activeSeq !== speakSeqRef.current || controller.signal.aborted || blob.size === 0) {
            return;
          }

          const url = URL.createObjectURL(blob);
          neuralUrlRef.current = url;
          const audio = neuralAudioRef.current || new Audio();
          audio.src = url;
          audio.preload = "auto";
          neuralAudioRef.current = audio;
          setVoiceFallbackUsed(false);

          // Play directly through HTML5 Audio (avoids mobile Chrome suspended AudioContext hijacking neural voice to robotic fallback)
          audio.onplay = () => {
            if (activeSeq !== speakSeqRef.current) {
              try {
                audio.pause();
              } catch {}
              return;
            }
            lastBoundaryRef.current = performance.now();
            setIsSpeaking(true);
          };
          audio.onended = () => {
            if (activeSeq === speakSeqRef.current) {
              stopSpeaking();
            }
          };
          audio.onerror = () => {
            if (activeSeq !== speakSeqRef.current || controller.signal.aborted) return;
            stopSpeaking();
            speakBrowserFallback(primaryText, alternatives);
          };

          if (activeSeq !== speakSeqRef.current || controller.signal.aborted) return;
          await audio.play();
        } catch (err: any) {
          if (err?.name === "AbortError" || activeSeq !== speakSeqRef.current || controller.signal.aborted) {
            return;
          }
          // Cleanly fall back to browser Web Speech when offline
          speakBrowserFallback(primaryText, alternatives);
        }
      };

      speakTimerRef.current = setTimeout(() => {
        if (seq === speakSeqRef.current) {
          void performSpeak(seq);
        }
      }, 120);
    },
    [stopSpeaking, speakBrowserFallback]
  );

  // Field extractors using Response Language
  const getClarifyQuestion = (inc: GuidanceResponse | null) => {
    if (!inc) return t.clarifySubtitle;
    if (responseLang === "mr") return inc.question_mr || inc.question_hi || inc.question || t.clarifySubtitle;
    if (responseLang === "hi") return inc.question_hi || inc.question || t.clarifySubtitle;
    if (responseLang === "hinglish") return inc.question_hinglish || inc.question_hi || inc.question || t.clarifySubtitle;
    if (responseLang === "bn") return inc.question_bn || inc.question_hi || inc.question || t.clarifySubtitle;
    if (responseLang === "ta") return inc.question_ta || inc.question || t.clarifySubtitle;
    if (responseLang === "gu") return inc.question_gu || inc.question_hi || inc.question || t.clarifySubtitle;
    return inc.question || t.clarifySubtitle;
  };

  const getFollowUpQuestion = (inc: GuidanceResponse | null) => {
    if (!inc || !inc.question) return null;
    if (responseLang === "mr") return inc.question_mr || inc.question_hi || inc.question;
    if (responseLang === "hi") return inc.question_hi || inc.question;
    if (responseLang === "hinglish") return inc.question_hinglish || inc.question_hi || inc.question;
    if (responseLang === "bn") return inc.question_bn || inc.question_hi || inc.question;
    if (responseLang === "ta") return inc.question_ta || inc.question;
    if (responseLang === "gu") return inc.question_gu || inc.question_hi || inc.question;
    return inc.question;
  };

  const getStepText = (step: PlaybookStep | undefined, inc: GuidanceResponse | null) => {
    const rLang = responseLangRef.current;
    if (rLang === "mr") {
      return step?.instruction_mr || inc?.message_mr || step?.instruction_hi || step?.instruction || inc?.message || "";
    }
    if (rLang === "hi") {
      return step?.instruction_hi || inc?.message_hi || step?.instruction || inc?.message || "";
    }
    if (rLang === "hinglish") {
      return step?.instruction_hinglish || inc?.message_hinglish || step?.instruction_hi || step?.instruction || inc?.message || "";
    }
    if (rLang === "bn") {
      return step?.instruction_bn || inc?.message_bn || step?.instruction_hi || step?.instruction || inc?.message || "";
    }
    if (rLang === "ta") {
      return step?.instruction_ta || inc?.message_ta || step?.instruction || inc?.message || "";
    }
    if (rLang === "gu") {
      return step?.instruction_gu || inc?.message_gu || step?.instruction_hi || step?.instruction || inc?.message || "";
    }
    return step?.instruction || inc?.message || "";
  };

  const getStepSpeechAlternatives = (step: PlaybookStep | undefined, inc: GuidanceResponse | null) => ({
    hi: step?.instruction_hi || inc?.message_hi,
    hinglish: step?.instruction_hinglish || inc?.message_hinglish,
    en: step?.instruction || inc?.message,
  });

  const getStepTitle = (step: PlaybookStep | undefined) => {
    if (!step) return "";
    if (responseLang === "mr") return step.title_mr || step.title_hi || step.title;
    if (responseLang === "hi") return step.title_hi || step.title;
    if (responseLang === "hinglish") return step.title_hinglish || step.title_hi || step.title;
    if (responseLang === "bn") return step.title_bn || step.title_hi || step.title;
    if (responseLang === "ta") return step.title_ta || step.title;
    if (responseLang === "gu") return step.title_gu || step.title_hi || step.title;
    return step.title;
  };

  const getStepWarning = (step: PlaybookStep | undefined) => {
    if (!step) return null;
    if (responseLang === "mr") return step.safety_warning_mr || step.safety_warning_hi || step.safety_warning;
    if (responseLang === "hi") return step.safety_warning_hi || step.safety_warning;
    if (responseLang === "hinglish") return step.safety_warning_hinglish || step.safety_warning_hi || step.safety_warning;
    if (responseLang === "bn") return step.safety_warning_bn || step.safety_warning_hi || step.safety_warning;
    if (responseLang === "ta") return step.safety_warning_ta || step.safety_warning;
    if (responseLang === "gu") return step.safety_warning_gu || step.safety_warning_hi || step.safety_warning;
    return step.safety_warning;
  };

  const getStepStuckAlternative = (step: PlaybookStep | undefined) => {
    if (!step) return t.stuckPrompt;
    if (responseLang === "mr") return step.stuck_alternative_mr || step.stuck_alternative_hi || step.stuck_alternative;
    if (responseLang === "hi") return step.stuck_alternative_hi || step.stuck_alternative;
    if (responseLang === "hinglish") return step.stuck_alternative_hinglish || step.stuck_alternative_hi || step.stuck_alternative;
    if (responseLang === "bn") return step.stuck_alternative_bn || step.stuck_alternative_hi || step.stuck_alternative;
    if (responseLang === "ta") return step.stuck_alternative_ta || step.stuck_alternative;
    if (responseLang === "gu") return step.stuck_alternative_gu || step.stuck_alternative_hi || step.stuck_alternative;
    return step.stuck_alternative || step.stuck_alternative_hi;
  };

  const getTimelineDescription = (evt: TimelineEvent) => {
    if (responseLang === "mr") return evt.description_mr || evt.description_hi || evt.description;
    if (responseLang === "hi") return evt.description_hi || evt.description;
    if (responseLang === "hinglish") return evt.description_hinglish || evt.description_hi || evt.description;
    if (responseLang === "bn") return evt.description_bn || evt.description_hi || evt.description;
    if (responseLang === "ta") return evt.description_ta || evt.description;
    if (responseLang === "gu") return evt.description_gu || evt.description_hi || evt.description;
    return evt.description;
  };

  // Start Incident (online backend with automatic offline core-playbook fallback)
  const handleStartIncident = useCallback(
    async (phrase: string) => {
      const clean = phrase.trim();
      if (!clean || isLoadingRef.current) return;
      stopSpeaking();
      unlockMobileAudio();
      setIsLoading(true);
      setVoiceError(null);
      setInputText("");
      setIsEditingHeard(false);
      currentTranscriptRef.current = "";

      const applyStartedData = (data: GuidanceResponse, offline: boolean) => {
        setIsOfflineMode(offline);
        setIncident(data);
        upsertBrowserHistory(data);
        setHeardDraftText(String(data.confirmed_facts?.initial_statement || clean));

        if (data.incident_type === "general_guidance") {
          setScreen("guidance");
          const textToRead = data.spoken_message || getStepText(data.current_step_data, data);
          speak(
            textToRead,
            getStepSpeechAlternatives(data.current_step_data, data),
            data.speech_style || "calm"
          );
          return;
        }

        // Always confirm what was heard & detected category before showing steps
        setScreen("clarify");
        if (data.clarification_needed) {
          const qText =
            responseLangRef.current === "hi"
              ? data.question_hi || data.question || ""
              : responseLangRef.current === "hinglish"
              ? data.question_hinglish || data.question_hi || data.question || ""
              : data.question || "";
          if (qText) {
            speak(
              qText,
              {
                hi: data.question_hi,
                hinglish: data.question_hinglish,
                en: data.question,
              },
              data.speech_style || "calm"
            );
          }
        }
      };

      try {
        const postStart = async () => {
          const ctrl = new AbortController();
          const tid = setTimeout(() => ctrl.abort(), 20000);
          try {
            return await fetch("/api/v1/incidents/start", {
              method: "POST",
              headers: sessionHeaders(true),
              signal: ctrl.signal,
              body: JSON.stringify({
                text: clean,
                preferred_language:
                  responseLangRef.current === "hinglish"
                    ? "hinglish"
                    : TRANSLATIONS[responseLangRef.current].speechCode,
              }),
            });
          } finally {
            clearTimeout(tid);
          }
        };

        let res = await postStart();
        if (res.status >= 502 && res.status <= 504) {
          res = await postStart();
        }

        if (!res.ok) {
          const offlineResp = buildOfflineIncidentStart(clean, responseLangRef.current);
          applyStartedData(offlineResp, true);
          return;
        }

        const data: GuidanceResponse = await res.json();
        applyStartedData(data, false);
      } catch {
        const offlineResp = buildOfflineIncidentStart(clean, responseLangRef.current);
        applyStartedData(offlineResp, true);
      } finally {
        setIsLoading(false);
      }
    },
    [speak, stopSpeaking]
  );

  // Answer Clarification / Confirm Incident
  const handleAnswerClarification = useCallback(
    async (answer: string) => {
      const activeInc = incidentRef.current;
      const clean = answer.trim();
      if (!activeInc || !clean || isLoadingRef.current) return;

      setIsLoading(true);
      setVoiceError(null);
      setInputText("");
      setIsEditingHeard(false);
      currentTranscriptRef.current = "";
      stopSpeaking();

      const applyConfirmed = (data: GuidanceResponse, offline: boolean) => {
        setIsOfflineMode(offline);
        setIncident(data);
        upsertBrowserHistory(data);
        setScreen("guidance");
        const textToRead = data.spoken_message || getStepText(data.current_step_data, data);
        speak(
          textToRead,
          getStepSpeechAlternatives(data.current_step_data, data),
          data.speech_style || "calm"
        );
      };

      if (isOfflineIncident(activeInc)) {
        const offlineNext = buildOfflineClarification(activeInc, clean, responseLangRef.current);
        applyConfirmed(offlineNext, true);
        setIsLoading(false);
        return;
      }

      try {
        const res = await fetch(`/api/v1/incidents/${activeInc.incident_id}/clarify`, {
          method: "POST",
          headers: sessionHeaders(true),
          body: JSON.stringify({ answer: clean }),
        });

        if (!res.ok) {
          const offlineNext = buildOfflineClarification(activeInc, clean, responseLangRef.current);
          applyConfirmed(offlineNext, true);
          return;
        }

        const data: GuidanceResponse = await res.json();
        applyConfirmed(data, false);
      } catch {
        const offlineNext = buildOfflineClarification(activeInc, clean, responseLangRef.current);
        applyConfirmed(offlineNext, true);
      } finally {
        setIsLoading(false);
      }
    },
    [speak, stopSpeaking]
  );

  const handleConfirmDetectedIncident = useCallback(() => {
    const activeInc = incidentRef.current;
    if (!activeInc) return;
    stopSpeaking();
    setIsEditingHeard(false);
    setScreen("guidance");
    const textToRead =
      activeInc.spoken_message || getStepText(activeInc.current_step_data, activeInc);
    speak(
      textToRead,
      getStepSpeechAlternatives(activeInc.current_step_data, activeInc),
      activeInc.speech_style || "calm"
    );
  }, [speak, stopSpeaking]);

  const handleAddDetail = useCallback(async (detail: string) => {
    const activeInc = incidentRef.current;
    if (!activeInc || !detail.trim()) return;
    setIsLoading(true);
    const cleanDetail = detail.trim();

    if (isOfflineIncident(activeInc)) {
      const updated = {
        ...activeInc,
        confirmed_facts: {
          ...activeInc.confirmed_facts,
          [`detail_step_${activeInc.current_step}`]: cleanDetail,
        },
        timeline_events: [
          ...activeInc.timeline_events,
          {
            timestamp_formatted: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
            description: `Added detail: ${cleanDetail}`,
            description_hi: `विवरण जोड़ा: ${cleanDetail}`,
            step_number: activeInc.current_step,
          },
        ],
      };
      setIncident(updated);
      setIsLoading(false);
      return;
    }

    try {
      const res = await fetch(`/api/v1/incidents/${activeInc.incident_id}/detail`, {
        method: "POST",
        headers: sessionHeaders(true),
        body: JSON.stringify({ detail: cleanDetail }),
      });
      if (res.ok) {
        const data: GuidanceResponse = await res.json();
        setIncident(data);
        upsertBrowserHistory(data);
        if (data.spoken_message) {
          speak(
            data.spoken_message,
            getStepSpeechAlternatives(data.current_step_data, data),
            data.speech_style || "calm"
          );
        }
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  }, [speak]);

  // Fresh submission router for SpeechRecognition callbacks
  const submitPhraseRef = useRef<(phrase: string) => void>(() => {});
  submitPhraseRef.current = (phrase: string) => {
    const clean = phrase.trim();
    if (!clean || isLoadingRef.current || hasSubmittedSessionRef.current) return;
    hasSubmittedSessionRef.current = true;
    currentTranscriptRef.current = "";
    if (silenceTimerRef.current) {
      clearTimeout(silenceTimerRef.current);
      silenceTimerRef.current = null;
    }

    if (screenRef.current === "clarify" && incidentRef.current) {
      handleAnswerClarification(clean);
    } else if (
      screenRef.current === "guidance" &&
      incidentRef.current &&
      incidentRef.current.incident_type !== "general_guidance"
    ) {
      handleAddDetail(clean);
      setInputText("");
    } else {
      handleStartIncident(clean);
    }
  };

  // Detect SpeechRecognition support once on mount & clean up on unmount (never abort on language change)
  const micMsgsRef = useRef({
    denied: t.micPermissionError,
    unsupported: t.micUnsupportedError,
  });
  micMsgsRef.current = {
    denied: t.micPermissionError,
    unsupported: t.micUnsupportedError,
  };

  useEffect(() => {
    if (typeof window === "undefined") return;
    const SpeechRec =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRec) {
      setSpeechSupported(false);
      setShowTypeInput(true);
      setVoiceError(micMsgsRef.current.unsupported);
      return;
    }

    setSpeechSupported(true);
    if (navigator.permissions?.query) {
      navigator.permissions
        .query({ name: "microphone" as PermissionName })
        .then((perm) => {
          if (perm.state === "denied") {
            setShowTypeInput(true);
            setVoiceError(micMsgsRef.current.denied);
          }
        })
        .catch(() => {});
    }

    return () => {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort();
        } catch {}
        recognitionRef.current = null;
      }
    };
  }, []);

  const toggleListening = () => {
    setVoiceError(null);
    unlockMobileAudio();
    if (isSpeaking) {
      stopSpeaking();
      return;
    }

    if (typeof window === "undefined") return;
    const SpeechRec =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;

    if (!SpeechRec || !speechSupported) {
      setShowTypeInput(true);
      setVoiceError(t.micUnsupportedError);
      return;
    }

    if (isListening) {
      const activeRecog = recognitionRef.current;
      if (activeRecog) {
        try {
          activeRecog.stop();
        } catch {}
      }
      setIsListening(false);
      const spoken = currentTranscriptRef.current.trim() || inputText.trim();
      if (spoken) {
        submitPhraseRef.current(spoken);
      }
      return;
    }

    // Abort any stale recognizer instance first (crucial for Android Chrome multi-turn reliability)
    if (recognitionRef.current) {
      try {
        recognitionRef.current.abort();
      } catch {}
      recognitionRef.current = null;
    }

    setInputText("");
    currentTranscriptRef.current = "";
    hasSubmittedSessionRef.current = false;

    const recog = new SpeechRec();
    recog.continuous = false;
    recog.interimResults = true;
    recog.maxAlternatives = 1;
    recog.lang = speechLang || "hi-IN";
    recognitionRef.current = recog;

    let finalBuffer = "";

    recog.onresult = (event: any) => {
      let interim = "";
      for (let i = event.resultIndex || 0; i < event.results.length; i++) {
        const piece = event.results[i][0]?.transcript || "";
        if (event.results[i].isFinal) {
          finalBuffer += `${piece} `;
        } else {
          interim += piece;
        }
      }
      const spoken = `${finalBuffer}${interim}`.trim();
      if (spoken) {
        setInputText(spoken);
        currentTranscriptRef.current = spoken;

        if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);
        silenceTimerRef.current = setTimeout(() => {
          try {
            recog.stop();
          } catch {}
          setIsListening(false);
          submitPhraseRef.current(spoken);
        }, 1900);
      }
    };

    recog.onend = () => {
      setIsListening(false);
      if (recognitionRef.current === recog) {
        recognitionRef.current = null;
      }
      if (silenceTimerRef.current) {
        clearTimeout(silenceTimerRef.current);
        silenceTimerRef.current = null;
      }
      const pending = currentTranscriptRef.current.trim();
      if (pending && !hasSubmittedSessionRef.current) {
        submitPhraseRef.current(pending);
      }
    };

    recog.onerror = (event: any) => {
      setIsListening(false);
      if (recognitionRef.current === recog) {
        recognitionRef.current = null;
      }
      if (silenceTimerRef.current) {
        clearTimeout(silenceTimerRef.current);
        silenceTimerRef.current = null;
      }
      const errType = event?.error;
      if (errType === "not-allowed" || errType === "service-not-allowed") {
        setVoiceError(micMsgsRef.current.denied);
        setShowTypeInput(true);
      } else if (errType === "audio-capture") {
        setVoiceError("Mic kisi aur app me busy hai — neeche type karein ya retry karein.");
        setShowTypeInput(true);
      } else if (errType === "network") {
        setVoiceError(null);
        setShowTypeInput(true);
      } else if (errType === "no-speech") {
        setVoiceError(null);
        setShowTypeInput(true);
      } else if (errType === "language-not-supported") {
        recog.lang = "hi-IN";
      } else if (errType && errType !== "aborted") {
        setShowTypeInput(true);
      }
    };

    try {
      recog.start();
      setIsListening(true);
    } catch {
      recognitionRef.current = null;
      setIsListening(false);
      setShowTypeInput(true);
    }
  };

  // Next Step (with offline fallback support)
  const handleNextStep = async () => {
    if (!incident || isLoadingRef.current) return;
    unlockMobileAudio();
    setIsLoading(true);
    stopSpeaking();

    const applyNext = (data: GuidanceResponse, offline: boolean) => {
      setIsOfflineMode(offline);
      setIncident(data);
      upsertBrowserHistory(data);
      setCompletedFlash(true);
      setTimeout(() => setCompletedFlash(false), 1200);

      if (data.current_step > data.total_steps) {
        setScreen("record");
      } else {
        const nextText = data.spoken_message || getStepText(data.current_step_data, data);
        speak(
          nextText,
          getStepSpeechAlternatives(data.current_step_data, data),
          data.speech_style || "calm"
        );
      }
    };

    if (isOfflineIncident(incident)) {
      applyNext(buildOfflineNextStep(incident, responseLangRef.current), true);
      setIsLoading(false);
      return;
    }

    try {
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/next`, {
        method: "POST",
        headers: sessionHeaders(true),
        body: JSON.stringify({ confirmed_step: incident.current_step }),
      });
      if (!res.ok) {
        applyNext(buildOfflineNextStep(incident, responseLangRef.current), true);
        return;
      }

      const data: GuidanceResponse = await res.json();
      applyNext(data, false);
    } catch {
      applyNext(buildOfflineNextStep(incident, responseLangRef.current), true);
    } finally {
      setIsLoading(false);
    }
  };

  const fetchIncident = async (id: string) => {
    const localMatch = readBrowserHistory().find((item) => item.incident_id === id);
    if (id.startsWith("offline-") && localMatch?.snapshot) {
      setIsOfflineMode(true);
      setIncident(localMatch.snapshot);
      setScreen("guidance");
      return;
    }
    try {
      const res = await fetch(`/api/v1/incidents/${id}`, {
        headers: sessionHeaders(false),
      });
      if (res.ok) {
        const data: GuidanceResponse = await res.json();
        setIsOfflineMode(false);
        setIncident(data);
        upsertBrowserHistory(data);
        setScreen("guidance");
        return;
      }
    } catch (err) {
      console.error(err);
    }
    if (localMatch?.snapshot) {
      setIncident(localMatch.snapshot);
      setScreen("guidance");
    }
  };

  const handleUploadPhoto = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!incident || !e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/photo`, {
        method: "POST",
        headers: sessionHeaders(false),
        body: formData,
      });
      if (res.ok) {
        await fetchIncident(incident.incident_id);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleCreateDraft = async () => {
    if (!incident) return;
    try {
      const draftType =
        incident.incident_type === "lost_phone" ? "police_report" : "bank_dispute";
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/draft/${draftType}`, {
        headers: sessionHeaders(false),
      });
      if (res.ok) {
        const data: DocumentDraft = await res.json();
        setDraftData(data);
        setShowDraftModal(true);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleOpenBriefing = async () => {
    if (!incident) return;
    try {
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/briefing`, {
        headers: sessionHeaders(false),
      });
      if (res.ok) {
        const data: EmergencyCallBriefing = await res.json();
        setBriefingData(data);
        setShowBriefingModal(true);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleDeleteRecord = async () => {
    if (!incident) return;
    if (confirm("Delete this record permanently?")) {
      const deletedId = incident.incident_id;
      removeFromBrowserHistory(deletedId);
      setHistoryList(readBrowserHistory());
      try {
        if (!deletedId.startsWith("offline-")) {
          await fetch(`/api/v1/incidents/${deletedId}`, {
            method: "DELETE",
            headers: sessionHeaders(false),
          });
        }
      } catch (err) {
        console.error(err);
      } finally {
        setIncident(null);
        setScreen("home");
      }
    }
  };

  const loadHistory = async () => {
    // History stays in this browser; never fetch a shared server history list.
    setHistoryList(readBrowserHistory());
    setShowHistory(true);
  };

  const handleClearAllHistory = async () => {
    clearBrowserHistory();
    setHistoryList([]);
    try {
      await fetch("/api/v1/incidents/history/clear", {
        method: "DELETE",
        headers: sessionHeaders(false),
      });
    } catch (err) {
      console.error(err);
    }
  };

  const getIncidentHeaderTitle = () => {
    if (!incident) return "";
    switch (incident.incident_type) {
      case "road_accident":
        return t.incidentAccident;
      case "lost_phone":
        return t.incidentPhone;
      case "financial_fraud":
        return t.incidentUpi;
      case "device_lockout":
        return "Phone Lock / Password";
      case "cyber_harassment":
        return "Account Security / Cyber";
      case "lost_documents":
        return "Lost Wallet / Documents";
      case "medical_emergency":
        return "Medical Emergency";
      case "general_guidance":
        return t.casualHeader;
      default:
        return t.incidentOther;
    }
  };

  const getTopCallAction = () => {
    if (!incident) return null;
    if (incident.incident_type === "road_accident" || incident.incident_type === "medical_emergency") {
      return { label: "Call 112", tel: "112" };
    }
    if (incident.incident_type === "financial_fraud" && (incident.current_step === 1 || incident.current_step === 2)) {
      return { label: "Call 1930", tel: "1930" };
    }
    if (incident.incident_type === "cyber_harassment" && incident.current_step === 3) {
      return { label: "Call 1930", tel: "1930" };
    }
    return null;
  };

  const getClarificationOptions = () => {
    if (!incident) return [];
    if (
      incident.clarification_options_localized &&
      incident.clarification_options_localized[responseLang]
    ) {
      return incident.clarification_options_localized[responseLang];
    }
    return incident.clarification_options || [];
  };

  const startCardFlow = (type: "accident" | "phone" | "fraud" | "other") => {
    if (type === "other") {
      setScreen("home");
      setVoiceError(null);
      setShowTypeInput(true);
      if (typeof window !== "undefined") {
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
      return;
    }
    const prompts: Record<"accident" | "phone" | "fraud", Record<LangKey, string>> = {
      accident: {
        en: "Road accident emergency",
        mr: "रस्त्यावर अपघात झाला आहे, तातडीने मदत हवी आहे",
        hi: "सड़क पर दुर्घटना हो गई है, तुरंत मदद चाहिए",
        hinglish: "Road par accident ho gaya hai, madad chahiye",
        bn: "রাস্তায় দুর্ঘটনা ঘটেছে, জরুরি সাহায্য চাই",
        ta: "சாலையில் விபத்து ஏற்பட்டுள்ளது, உடனடி உதவி தேவை",
        gu: "રસ્તા પર અકસ્માત થયો છે, તાત્કાલિક મદદ જોઈએ છે",
      },
      phone: {
        en: "My phone was stolen, block SIM and UPI",
        mr: "माझा फोन चोरीला गेला आहे किंवा हरवला आहे",
        hi: "मेरा फोन चोरी या गुम हो गया है",
        hinglish: "Mera phone chori ya gum ho gaya hai",
        bn: "আমার ফোন চুরি হয়েছে বা হারিয়ে গেছে",
        ta: "என் போன் திருடப்பட்டது அல்லது தொலைந்துவிட்டது",
        gu: "મારો ફોન ચોરાઈ કે ખોવાઈ ગયો છે",
      },
      fraud: {
        en: "Unauthorized money debited from bank account",
        mr: "माझ्या बँक खात्यातून अनधिकृतपणे पैसे कापले गेले आहेत",
        hi: "मेरे खाते से अनधिकृत पैसे कट गए हैं",
        hinglish: "Mere account se paise cut gaye hain, fraud hua hai",
        bn: "আমার ব্যাংক অ্যাকাউন্ট থেকে অবৈধভাবে টাকা কেটে গেছে",
        ta: "என் வங்கிக் கணக்கிலிருந்து அனுமதியின்றி பணம் எடுக்கப்பட்டது",
        gu: "મારા બેંક ખાતામાંથી અનધિકૃત રીતે પૈસા કપાઈ ગયા છે",
      },
    };
    handleStartIncident(prompts[type][responseLang] || prompts[type].en);
  };

  // True application-driven VoiceOrbState
  const currentOrbState: VoiceOrbState = voiceError
    ? "error"
    : isLoading
    ? "processing"
    : isListening
    ? "listening"
    : isSpeaking
    ? "speaking"
    : completedFlash
    ? "completed"
    : screen === "clarify"
    ? "clarification"
    : "idle";

  const orbStatusLabel =
    currentOrbState === "error"
      ? t.errorStatusLabel
      : currentOrbState === "processing"
      ? t.processingLabel
      : currentOrbState === "listening"
      ? t.listeningLabel
      : currentOrbState === "speaking"
      ? t.speakingStatusLabel
      : currentOrbState === "completed"
      ? t.completedStatusLabel
      : currentOrbState === "clarification"
      ? t.clarifyStatusLabel
      : "";

  const orbAudioLevel = isListening ? audioLevel : isSpeaking ? speakingLevel : 0;
  const orbBandLevels = isListening ? bandLevels : isSpeaking ? speakingBands : ZERO_BANDS;

  return (
    <MainLayout
      htmlLang={t.htmlLang}
      scriptAttr={t.scriptAttr}
      header={
        <Header
          uiLang={interfaceLang}
          langOptions={LANG_OPTIONS}
          onChangeUiLang={handleSelectInterfaceLang}
          onOpenSettings={() => setShowSettings(true)}
          onOpenHistory={loadHistory}
          historyLabel={t.historyLabel}
          settingsLabel={t.settingsLabel}
          isEmergencyActive={Boolean(
            incident &&
              (incident.requires_emergency_escalation || incident.urgency === "emergency")
          )}
          showBack={screen !== "home"}
          onBack={() => {
            stopSpeaking();
            setVoiceError(null);
            setInputText("");
            setIsEditingHeard(false);
            if (screen === "record") {
              setScreen("guidance");
            } else {
              setScreen("home");
            }
          }}
          backLabel={screen === "record" ? t.stepsBtn : t.homeBtn}
          title={
            screen === "clarify"
              ? t.clarifyTitle
              : screen === "record"
              ? t.recordTitle
              : screen === "guidance"
              ? getIncidentHeaderTitle()
              : undefined
          }
        />
      }
    >
      {isOfflineMode && (
        <div
          role="status"
          className="mb-3 px-3 py-1.5 rounded-xl bg-[#FDF6E7] border border-[#D99A2B]/40 text-xs font-medium text-[#7A500B] inline-flex items-center gap-1.5 self-start"
        >
          <WifiOff className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
          <span>Offline fallback guidance active · Dial 112 directly if urgent</span>
        </div>
      )}

      {/* ============================================================== */}
      {/* SCREEN 1: HOME — Large Centre Mic Circle & Compact Layout      */}
      {/* ============================================================== */}
      {screen === "home" && (
        <div className="flex-1 flex flex-col justify-start gap-4 sm:gap-6">
          {/* Hero: Headline, Subtitle & Large Centre Logo Mic Circle */}
          <section
            aria-label="Voice Assistant Hero"
            className="flex flex-col items-center text-center space-y-3 pt-0 sm:pt-1"
          >
            <div className="space-y-1 max-w-xl">
              <h1 className="nirnay-h1">{t.homeHeadline}</h1>
              <p className="nirnay-subtitle">{t.homeSupporting}</p>
            </div>

            <div className="flex flex-col items-center gap-2.5 w-full">
              <NIRNAYVoiceOrb
                state={currentOrbState}
                audioLevel={orbAudioLevel}
                bandLevels={orbBandLevels}
                isListening={isListening}
                isSpeaking={isSpeaking}
                disabled={isLoading}
                size="lg"
                onClick={toggleListening}
              />

              <AudioVisualizer
                isListening={isListening}
                audioLevel={audioLevel}
                bandLevels={bandLevels}
              />

              <VoiceStatus
                orbState={currentOrbState}
                statusLabel={orbStatusLabel}
                transcript={inputText}
                onChangeTranscript={setInputText}
                onSubmitTranscript={handleStartIncident}
                errorMessage={voiceError}
                onRetryMic={toggleListening}
                onOpenTextFallback={() => {
                  setVoiceError(null);
                  setShowTypeInput(true);
                }}
                showTranscriptEditor={isListening || showTypeInput || Boolean(inputText)}
                isLoading={isLoading}
                labels={{
                  editTranscript: t.editTranscript,
                  sendTranscript: t.sendTranscript,
                  retryMic: t.retryMic,
                  typeInstead: t.typeInstead,
                  autoProceedHint: t.autoProceedHint,
                  transcriptPlaceholder: t.transcriptPlaceholder,
                }}
              />

              <VoiceControls
                orbState={currentOrbState}
                onPrimaryAction={toggleListening}
                onToggleTypeInstead={() => setShowTypeInput((v) => !v)}
                onInterruptSpeaking={stopSpeaking}
                isTypeOpen={showTypeInput}
                labels={{
                  tapToSpeak: t.tapToSpeak,
                  tapToStop: t.tapToStop,
                  tapToInterrupt: t.tapToInterrupt,
                  typeInstead: t.typeInstead,
                  privacyShort: t.privacyShort,
                  privacyDetailsLabel: t.privacyDetailsLabel,
                  privacySummary: t.privacySummary,
                }}
              />
            </div>
          </section>

          {/* Subordinate Uniform Incident Category Cards */}
          <QuickIncidentGrid
            labels={{
              cardsTitle: t.cardsTitle,
              accidentTitle: t.accidentTitle,
              accidentDesc: t.accidentDesc,
              phoneTitle: t.phoneTitle,
              phoneDesc: t.phoneDesc,
              upiTitle: t.upiTitle,
              upiDesc: t.upiDesc,
              otherTitle: t.otherTitle,
              otherDesc: t.otherDesc,
            }}
            disabled={isLoading}
            onSelect={startCardFlow}
          />
        </div>
      )}

      {/* ============================================================== */}
      {/* SCREEN 2: CONFIRM WHAT WAS HEARD & INCIDENT BEFORE STEPS       */}
      {/* ============================================================== */}
      {screen === "clarify" && incident && (
        <div className="flex-1 flex flex-col justify-start gap-3">
          {/* Compact What was heard strip with Edit */}
          <div className="px-3.5 py-2.5 rounded-xl bg-white border border-[#E2DFD7] space-y-1.5">
            <div className="flex items-center justify-between gap-2">
              <span className="text-[11px] font-semibold uppercase tracking-wide text-[#0F4C4A]">
                {getIncidentHeaderTitle()}
              </span>
              {!isEditingHeard && (
                <button
                  type="button"
                  onClick={() => {
                    setHeardDraftText(
                      String(incident.confirmed_facts?.initial_statement || heardDraftText || "")
                    );
                    setIsEditingHeard(true);
                  }}
                  className="text-xs font-semibold text-[#0F4C4A] hover:underline inline-flex items-center gap-1"
                >
                  <Edit3 className="w-3 h-3" aria-hidden="true" />
                  <span>Edit</span>
                </button>
              )}
            </div>

            {isEditingHeard ? (
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  if (!heardDraftText.trim()) return;
                  handleStartIncident(heardDraftText.trim());
                }}
                className="flex items-center gap-2"
              >
                <input
                  type="text"
                  value={heardDraftText}
                  onChange={(e) => setHeardDraftText(e.target.value)}
                  aria-label={t.editTranscript}
                  className="flex-1 min-w-0 text-sm px-2.5 py-1.5 rounded-lg border border-[#E2DFD7] bg-[#F6F5F1] text-[#161A19]"
                  autoFocus
                />
                <button
                  type="submit"
                  disabled={!heardDraftText.trim() || isLoading}
                  className="min-h-[36px] px-3 py-1 rounded-lg bg-[#0F4C4A] text-white text-xs font-semibold shrink-0 disabled:opacity-50"
                >
                  Update
                </button>
                <button
                  type="button"
                  onClick={() => setIsEditingHeard(false)}
                  className="text-xs text-[#5A625F] hover:text-[#161A19] shrink-0"
                >
                  Cancel
                </button>
              </form>
            ) : (
              <p className="text-sm sm:text-base font-medium text-[#161A19] break-words">
                &ldquo;{String(incident.confirmed_facts?.initial_statement || heardDraftText)}&rdquo;
              </p>
            )}
          </div>

          {/* Clarification options OR Confirm Detected Incident CTA */}
          {getClarificationOptions().length > 0 && incident.clarification_needed ? (
            <div className="rounded-xl bg-white border border-[#E2DFD7] overflow-hidden">
              <div className="p-4 border-b border-[#ECEAE3] flex items-start justify-between gap-3">
                <div className="space-y-1">
                  <span className="text-[11px] font-semibold text-[#5A625F] uppercase tracking-wide block">
                    {t.clarifySubtitle}
                  </span>
                  <h2 className="text-lg sm:text-xl font-semibold text-[#161A19] leading-snug">
                    {getClarifyQuestion(incident)}
                  </h2>
                </div>
                {isSpeaking ? (
                  <button
                    type="button"
                    onClick={stopSpeaking}
                    className="min-h-[36px] px-2.5 py-1 rounded-lg bg-[#FEF7EC] border border-[#C85A2B]/35 text-[#C85A2B] text-xs font-semibold inline-flex items-center gap-1 shrink-0"
                  >
                    <VolumeX className="w-3.5 h-3.5" aria-hidden="true" />
                    <span>{t.speakingLabel}</span>
                  </button>
                ) : (
                  <button
                    type="button"
                    onClick={() =>
                      speak(
                        incident.spoken_message || getClarifyQuestion(incident),
                        {
                          hi: incident.question_hi,
                          hinglish: incident.question_hinglish,
                          en: incident.question,
                        },
                        incident.speech_style || "calm"
                      )
                    }
                    className="min-h-[38px] min-w-[38px] p-2 rounded-lg bg-[#EAF1F0] text-[#0F4C4A] hover:bg-[#0F4C4A] hover:text-white transition-colors inline-flex items-center justify-center shrink-0"
                    aria-label={t.repeat}
                  >
                    <Volume2 className="w-4 h-4" aria-hidden="true" />
                  </button>
                )}
              </div>

              <div className="divide-y divide-[#ECEAE3]">
                {getClarificationOptions().map((opt, i) => (
                  <button
                    key={i}
                    type="button"
                    onClick={() => handleAnswerClarification(opt)}
                    disabled={isLoading}
                    className="w-full min-h-[48px] px-4 py-3 hover:bg-[#F6F5F1] text-left text-sm sm:text-base font-medium text-[#161A19] transition-colors flex items-center justify-between gap-2 group"
                  >
                    <span>{opt}</span>
                    <ChevronRight
                      className="w-4 h-4 text-[#8E9592] group-hover:text-[#0F4C4A] shrink-0"
                      aria-hidden="true"
                    />
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="p-4 rounded-xl bg-white border border-[#E2DFD7] space-y-3">
              <p className="text-sm sm:text-base text-[#161A19] font-medium leading-snug">
                {interfaceLang === "hi"
                  ? `क्या यह "${getIncidentHeaderTitle()}" है? पुष्टि करके अगले कदम देखें।`
                  : interfaceLang === "en"
                  ? `Is this "${getIncidentHeaderTitle()}"? Confirm to see step-by-step guidance.`
                  : `Kya yeh "${getIncidentHeaderTitle()}" hai? Confirm karke aage ke steps dekhein.`}
              </p>

              <button
                type="button"
                onClick={handleConfirmDetectedIncident}
                disabled={isLoading}
                className="w-full min-h-[46px] py-2.5 px-4 rounded-xl bg-[#0F4C4A] hover:bg-[#0B3A38] text-white text-sm sm:text-base font-semibold inline-flex items-center justify-center gap-2 transition-colors"
              >
                <CheckCircle2 className="w-4 h-4 shrink-0" aria-hidden="true" />
                <span>
                  {interfaceLang === "hi"
                    ? "हाँ, कदम शुरू करें"
                    : interfaceLang === "en"
                    ? "Confirm & Start Steps"
                    : "Haan, steps shuru karein"}
                </span>
                <ChevronRight className="w-4 h-4 shrink-0" aria-hidden="true" />
              </button>

              <div className="flex flex-wrap items-center justify-center gap-1.5 pt-0.5">
                <span className="text-xs text-[#5A625F]">
                  {interfaceLang === "en" ? "Wrong category?" : "Galat category?"}
                </span>
                {(
                  [
                    { key: "accident", label: t.incidentAccident },
                    { key: "phone", label: t.incidentPhone },
                    { key: "fraud", label: t.incidentUpi },
                  ] as const
                ).map((alt) => (
                  <button
                    key={alt.key}
                    type="button"
                    onClick={() => startCardFlow(alt.key)}
                    className="text-xs font-semibold text-[#0F4C4A] hover:underline px-2 py-1 rounded-md bg-[#F6F5F1]"
                  >
                    {alt.label}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Sleek Compact Voice / Text Reply Bar */}
          <div className="px-3.5 py-2.5 rounded-xl bg-white border border-[#E2DFD7] space-y-2">
            <div className="flex items-center gap-3">
              <NIRNAYVoiceOrb
                state={currentOrbState}
                audioLevel={orbAudioLevel}
                bandLevels={orbBandLevels}
                isListening={isListening}
                isSpeaking={isSpeaking}
                disabled={isLoading}
                size="sm"
                onClick={toggleListening}
              />
              <span className="text-xs sm:text-sm font-medium text-[#5A625F] flex-1 min-w-0 truncate">
                {orbStatusLabel || t.tapToSpeak}
              </span>
              <button
                type="button"
                onClick={() => {
                  setVoiceError(null);
                  setShowTypeInput((v) => !v);
                }}
                className="text-xs font-semibold text-[#0F4C4A] hover:underline shrink-0"
              >
                {t.typeInstead}
              </button>
            </div>
            {(isListening || showTypeInput || Boolean(inputText) || Boolean(voiceError)) && (
              <VoiceStatus
                orbState={currentOrbState}
                statusLabel=""
                transcript={inputText}
                onChangeTranscript={setInputText}
                onSubmitTranscript={handleAnswerClarification}
                errorMessage={voiceError}
                onRetryMic={toggleListening}
                onOpenTextFallback={() => {
                  setVoiceError(null);
                  setShowTypeInput(true);
                }}
                showTranscriptEditor={isListening || showTypeInput || Boolean(inputText)}
                isLoading={isLoading}
                labels={{
                  editTranscript: t.editTranscript,
                  sendTranscript: t.sendTranscript,
                  retryMic: t.retryMic,
                  typeInstead: t.typeInstead,
                  autoProceedHint: t.autoProceedHint,
                  transcriptPlaceholder: t.transcriptPlaceholder,
                }}
              />
            )}
          </div>
        </div>
      )}

      {/* ============================================================== */}
      {/* SCREEN 3A: CALM GENERAL / CONVERSATIONAL RESPONSE              */}
      {/* ============================================================== */}
      {screen === "guidance" &&
        incident &&
        incident.incident_type === "general_guidance" && (
          <div className="flex-1 flex flex-col justify-between gap-4">
            <div className="space-y-4">
              {/* Compact Spoken Quote Strip */}
              {Boolean(incident.confirmed_facts?.initial_statement) && (
                <div className="px-3.5 py-2 rounded-xl bg-white/80 border border-[#E2DFD7] flex items-center justify-between gap-2 text-xs text-[#5A625F]">
                  <span className="truncate">
                    &ldquo;{String(incident.confirmed_facts.initial_statement)}&rdquo;
                  </span>
                  <button
                    type="button"
                    onClick={() => {
                      setScreen("home");
                      setShowTypeInput(true);
                      setInputText(String(incident.confirmed_facts.initial_statement || ""));
                    }}
                    className="font-semibold text-[#0F4C4A] hover:underline shrink-0"
                  >
                    Edit
                  </button>
                </div>
              )}

              <div className="p-4 sm:p-5 rounded-xl bg-white border border-[#E2DFD7] space-y-3">
                <div className="flex items-start justify-between gap-3">
                  <h2 className="text-lg sm:text-xl font-semibold text-[#0F4C4A] leading-snug">
                    {getStepTitle(incident.current_step_data)}
                  </h2>
                  {isSpeaking ? (
                    <button
                      type="button"
                      onClick={stopSpeaking}
                      className="min-h-[36px] px-2.5 py-1 rounded-lg bg-[#FEF7EC] border border-[#C85A2B]/35 text-[#C85A2B] text-xs font-semibold inline-flex items-center gap-1 shrink-0"
                    >
                      <VolumeX className="w-3.5 h-3.5" aria-hidden="true" />
                      <span>{t.speakingLabel}</span>
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={() =>
                        speak(
                          getStepText(incident.current_step_data, incident),
                          getStepSpeechAlternatives(incident.current_step_data, incident)
                        )
                      }
                      className="min-h-[38px] min-w-[38px] p-2 rounded-lg bg-[#EAF1F0] text-[#0F4C4A] hover:bg-[#0F4C4A] hover:text-white transition-colors shrink-0 inline-flex items-center justify-center"
                      aria-label={t.repeat}
                    >
                      <Volume2 className="w-4 h-4" aria-hidden="true" />
                    </button>
                  )}
                </div>

                <p className="text-[15px] sm:text-base text-[#161A19] leading-relaxed">
                  {getStepText(incident.current_step_data, incident)}
                </p>

                {(incident.intent_category === "wellbeing_support" ||
                  incident.current_step_data?.call_number === "14416") && (
                  <div className="flex flex-wrap items-center gap-2 pt-1">
                    <a
                      href="tel:14416"
                      className="min-h-[42px] px-4 py-2 rounded-xl bg-[#0F4C4A] hover:bg-[#0B3A38] text-white text-sm font-semibold inline-flex items-center gap-1.5 transition-colors"
                    >
                      <Phone className="w-4 h-4 shrink-0" aria-hidden="true" />
                      <span>Call 14416 · Tele-MANAS</span>
                    </a>
                    <a
                      href="tel:112"
                      className="min-h-[42px] px-4 py-2 rounded-xl bg-[#B91C1C] hover:bg-[#991B1B] text-white text-sm font-semibold inline-flex items-center gap-1.5 transition-colors"
                    >
                      <Phone className="w-4 h-4 shrink-0" aria-hidden="true" />
                      <span>Call 112</span>
                    </a>
                  </div>
                )}

                {voiceFallbackUsed && (
                  <p className="text-xs text-[#5A625F]">{t.voiceFallbackNote}</p>
                )}
              </div>
            </div>

            {/* Clean Continue Talking Composer */}
            <div className="pt-2 border-t border-[#E2DFD7] flex flex-col items-center gap-2.5">
              <NIRNAYVoiceOrb
                state={currentOrbState}
                audioLevel={orbAudioLevel}
                bandLevels={orbBandLevels}
                isListening={isListening}
                isSpeaking={isSpeaking}
                disabled={isLoading}
                size="md"
                onClick={toggleListening}
              />
              <VoiceStatus
                orbState={currentOrbState}
                statusLabel={orbStatusLabel}
                transcript={inputText}
                onChangeTranscript={setInputText}
                onSubmitTranscript={handleStartIncident}
                errorMessage={voiceError}
                onRetryMic={toggleListening}
                onOpenTextFallback={() => {
                  setVoiceError(null);
                  setShowTypeInput(true);
                }}
                showTranscriptEditor={isListening || showTypeInput || Boolean(inputText)}
                isLoading={isLoading}
                labels={{
                  editTranscript: t.editTranscript,
                  sendTranscript: t.sendTranscript,
                  retryMic: t.retryMic,
                  typeInstead: t.typeInstead,
                  autoProceedHint: t.autoProceedHint,
                  transcriptPlaceholder: t.transcriptPlaceholder,
                }}
              />
              <button
                type="button"
                onClick={() => {
                  setVoiceError(null);
                  setShowTypeInput((v) => !v);
                }}
                className="text-xs font-semibold text-[#5A625F] hover:text-[#0F4C4A] underline underline-offset-4"
              >
                {t.typeInstead}
              </button>
            </div>
          </div>
        )}

      {/* ============================================================== */}
      {/* SCREEN 3B: STRUCTURED ONE-STEP GUIDANCE VIEW                   */}
      {/* ============================================================== */}
      {screen === "guidance" &&
        incident &&
        incident.incident_type !== "general_guidance" && (
          <GuidanceStep
            incident={incident}
            categoryLabel={getIncidentHeaderTitle()}
            stepTitle={getStepTitle(incident.current_step_data)}
            stepText={getStepText(incident.current_step_data, incident)}
            stepWarning={getStepWarning(incident.current_step_data)}
            followUpQuestion={getFollowUpQuestion(incident)}
            topCallAction={getTopCallAction()}
            orbState={currentOrbState}
            orbAudioLevel={orbAudioLevel}
            orbBandLevels={orbBandLevels}
            isListening={isListening}
            isSpeaking={isSpeaking}
            isLoading={isLoading}
            voiceFallbackUsed={voiceFallbackUsed}
            transcript={inputText}
            onOrbClick={toggleListening}
            onSpeakStep={() =>
              speak(
                incident.spoken_message || getStepText(incident.current_step_data, incident),
                getStepSpeechAlternatives(incident.current_step_data, incident),
                incident.speech_style || "calm"
              )
            }
            onStopSpeaking={stopSpeaking}
            onNextStep={handleNextStep}
            onOpenStuckModal={() => setShowStuckModal(true)}
            onAddDetail={handleAddDetail}
            onEditStatement={handleStartIncident}
            onOpenRecord={() => setScreen("record")}
            onOpenBriefing={
              incident.incident_type === "road_accident" ||
              incident.urgency === "emergency"
                ? handleOpenBriefing
                : undefined
            }
            labels={{
              stepWord: t.stepWord,
              ofWord: t.ofWord,
              doneNext: t.doneNext,
              repeat: t.repeat,
              speakingLabel: t.speakingLabel,
              listeningLabel: t.listeningLabel,
              cantDoThis: t.cantDoThis,
              askDetails: t.askDetails,
              viewRecord: t.viewRecord,
              voiceFallbackNote: t.voiceFallbackNote,
              emergencyHeading: t.emergencyHeading,
              emergencyPrompt: t.emergencyPrompt,
              emergencyDisclaimer: t.emergencyDisclaimer,
              dial112: t.dial112,
              callBriefing: t.callBriefing,
              followUpLabel: t.followUpLabel,
              understoodLabel: t.understoodLabel,
              confirmedLabel: t.confirmedLabel,
              uncertainLabel: t.uncertainLabel,
              urgencyEmergency: t.urgencyEmergency,
              urgencyUrgent: t.urgencyUrgent,
              urgencyNormal: t.urgencyNormal,
              sourcesHeading: t.sourcesHeading,
              voiceDetailHint: t.voiceDetailHint,
            }}
          />
        )}

      {/* ============================================================== */}
      {/* SCREEN 4: INCIDENT TIMELINE & DOCUMENT RECORD                  */}
      {/* ============================================================== */}
      {screen === "record" && incident && (
        <div className="bg-white border border-[#E4DED3] rounded-2xl overflow-hidden">
          <IncidentTimeline
            incident={incident}
            getEventText={getTimelineDescription}
            onUploadPhoto={handleUploadPhoto}
            onOpenEditFacts={() => setShowEditFactsModal(true)}
            onCreateDraft={handleCreateDraft}
            onDeleteRecord={handleDeleteRecord}
            labels={{
              recordTitle: t.recordTitle,
              addPhoto: t.addPhoto,
              edit: t.edit,
              createDraft: t.createDraft,
              deleteRecord: t.deleteRecord,
              emptyTimeline: t.emptyTimeline,
              photosLabel: t.photosLabel,
            }}
          />
        </div>
      )}

      {/* ============================================================== */}
      {/* MODALS & DRAWERS                                               */}
      {/* ============================================================== */}
      <SettingsModal
        isOpen={showSettings}
        onClose={() => setShowSettings(false)}
        interfaceLang={interfaceLang}
        onSelectInterfaceLang={handleSelectInterfaceLang}
        speechLang={speechLang}
        onSelectSpeechLang={handleSelectSpeechLang}
        responseLang={responseLang}
        onSelectResponseLang={handleSelectResponseLang}
        voiceGender={voiceGender}
        onSelectVoiceGender={handleSelectVoiceGender}
        enableTTS={enableTTS}
        onToggleTTS={(enabled) => {
          setEnableTTS(enabled);
          if (!enabled) stopSpeaking();
        }}
        onClearHistory={handleClearAllHistory}
      />

      <HistoryDrawer
        isOpen={showHistory}
        onClose={() => setShowHistory(false)}
        incidents={historyList}
        onSelectIncident={fetchIncident}
        onDeleteIncident={async (id) => {
          const next = removeFromBrowserHistory(id);
          setHistoryList(next);
          if (!id.startsWith("offline-")) {
            await fetch(`/api/v1/incidents/${id}`, {
              method: "DELETE",
              headers: sessionHeaders(false),
            }).catch(() => {});
          }
        }}
        onClearAll={handleClearAllHistory}
      />

      <EmergencyBriefingModal
        briefing={briefingData}
        isOpen={showBriefingModal}
        onClose={() => setShowBriefingModal(false)}
      />

      {/* Stuck Alternative Modal */}
      {showStuckModal && incident && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={t.stuckTitle}
          className="fixed inset-0 z-50 bg-[#202522]/55 flex items-end sm:items-center justify-center p-4"
        >
          <div className="bg-white rounded-2xl border border-[#E4DED3] p-5 w-full max-w-sm shadow-xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-[#E4DED3]">
              <span className="font-semibold text-base text-[#145B57] inline-flex items-center gap-1.5">
                <HelpCircle className="w-4 h-4 text-[#D97745]" aria-hidden="true" />
                <span>{t.stuckTitle}</span>
              </span>
              <button
                type="button"
                onClick={() => setShowStuckModal(false)}
                aria-label="Close modal"
                className="min-h-[40px] min-w-[40px] p-1 rounded-lg text-[#737B78] hover:text-[#202522] inline-flex items-center justify-center"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="space-y-2 text-sm text-[#202522]">
              <p className="font-medium">{t.stuckPrompt}</p>
              <p className="p-3.5 rounded-xl bg-[#FDF6E7] border border-[#D99A2B]/40 text-[#202522] leading-relaxed">
                {getStepStuckAlternative(incident.current_step_data)}
              </p>
            </div>

            <button
              type="button"
              onClick={() => setShowStuckModal(false)}
              className="w-full min-h-[44px] py-2.5 rounded-xl bg-[#145B57] hover:bg-[#0F4744] text-white text-sm font-semibold"
            >
              {t.understood}
            </button>
          </div>
        </div>
      )}

      {/* Official Complaint Draft Modal */}
      {showDraftModal && draftData && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={draftData.title}
          className="fixed inset-0 z-50 bg-[#202522]/55 flex items-center justify-center p-4"
        >
          <div className="bg-white rounded-2xl border border-[#E4DED3] p-5 w-full max-w-md shadow-xl flex flex-col max-h-[85vh]">
            <div className="flex items-center justify-between pb-3 border-b border-[#E4DED3]">
              <span className="font-semibold text-sm text-[#145B57] truncate">
                {draftData.title}
              </span>
              <button
                type="button"
                onClick={() => setShowDraftModal(false)}
                aria-label="Close draft"
                className="min-h-[40px] min-w-[40px] p-1 rounded-lg text-[#737B78] hover:text-[#202522] shrink-0 inline-flex items-center justify-center"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <p className="mt-2 text-xs font-semibold text-[#9A6914] bg-[#FDF6E7] border border-[#D99A2B]/35 px-2.5 py-1.5 rounded-lg inline-flex items-center gap-1.5">
              <AlertCircle className="w-3.5 h-3.5 shrink-0" aria-hidden="true" />
              <span>{draftData.watermark}</span>
            </p>

            <div className="flex-1 overflow-y-auto my-3 text-xs text-[#202522] font-mono bg-[#F7F5F0] p-3.5 rounded-xl border border-[#E4DED3] whitespace-pre-wrap leading-relaxed select-text">
              {draftData.body}
            </div>

            <div className="pt-2 border-t border-[#E4DED3] flex items-center gap-2">
              <button
                type="button"
                onClick={() => navigator.clipboard.writeText(draftData.body)}
                className="flex-1 min-h-[44px] py-2 rounded-xl bg-[#145B57] hover:bg-[#0F4744] text-white text-sm font-semibold"
              >
                Copy Draft
              </button>
              <button
                type="button"
                onClick={() => setShowDraftModal(false)}
                className="min-h-[44px] py-2 px-4 rounded-xl border border-[#E4DED3] text-[#202522] text-sm font-semibold"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Edit Facts Modal */}
      {showEditFactsModal && incident && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Edit Incident Details"
          className="fixed inset-0 z-50 bg-[#202522]/55 flex items-center justify-center p-4"
        >
          <div className="bg-white rounded-2xl border border-[#E4DED3] p-5 w-full max-w-sm shadow-xl space-y-4">
            <div className="flex items-center justify-between pb-2 border-b border-[#E4DED3]">
              <span className="font-semibold text-base text-[#145B57]">
                Edit Incident Details
              </span>
              <button
                type="button"
                onClick={() => setShowEditFactsModal(false)}
                aria-label="Close modal"
                className="min-h-[40px] min-w-[40px] p-1 rounded-lg text-[#737B78] hover:text-[#202522] inline-flex items-center justify-center"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="text-sm text-[#202522]">
              <label htmlFor="nirnay-edit-fact" className="block font-semibold mb-1.5">
                Add or correct any recorded detail:
              </label>
              <textarea
                id="nirnay-edit-fact"
                rows={3}
                value={editFactText}
                onChange={(e) => setEditFactText(e.target.value)}
                placeholder="Exact time, vehicle number, bank name..."
                className="w-full text-base p-2.5 rounded-xl border border-[#E4DED3] bg-white"
              />
            </div>

            <div className="flex items-center gap-2 pt-1">
              <button
                type="button"
                onClick={async () => {
                  if (!editFactText.trim()) return;
                  await fetch(`/api/v1/incidents/${incident.incident_id}/facts`, {
                    method: "PATCH",
                    headers: sessionHeaders(true),
                    body: JSON.stringify({
                      facts: { user_correction: editFactText.trim() },
                    }),
                  });
                  setEditFactText("");
                  setShowEditFactsModal(false);
                  fetchIncident(incident.incident_id);
                }}
                className="flex-1 min-h-[44px] py-2 rounded-xl bg-[#145B57] hover:bg-[#0F4744] text-white text-sm font-semibold"
              >
                Save Corrections
              </button>
              <button
                type="button"
                onClick={() => setShowEditFactsModal(false)}
                className="min-h-[44px] py-2 px-4 rounded-xl border border-[#E4DED3] text-[#202522] text-sm font-semibold"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}
    </MainLayout>
  );
}
