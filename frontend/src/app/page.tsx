"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import {
  Phone,
  Mic,
  MicOff,
  Volume2,
  HelpCircle,
  FileText,
  Camera,
  Edit2,
  Check,
  AlertTriangle,
  ArrowLeft,
  X,
  Globe,
  ChevronRight,
  Smartphone,
  CreditCard,
  LifeBuoy,
  MessageCircle,
  HeartHandshake,
} from "lucide-react";
import {
  GuidanceResponse,
  DocumentDraft,
  PlaybookStep,
  TimelineEvent,
} from "@/types/incident";

export type LangKey = "hinglish" | "hi" | "en" | "mr" | "bn" | "ta";

interface TranslationBundle {
  name: string;
  badge: string;
  speechCode: string;
  greetingGreeting: string;
  greetingComfort: string;
  homeTitle: string;
  homeSubtitle: string;
  listeningText: string;
  processingText: string;
  orType: string;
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
  clarifyVoiceHint: string;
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
  stepWord: string;
  ofWord: string;
  incidentAccident: string;
  incidentPhone: string;
  incidentUpi: string;
  incidentOther: string;
  casualHeader: string;
  casualPrompt: string;
  voiceFallbackNote: string;
  micPermissionHint: string;
  homeBtn: string;
  stepsBtn: string;
  speakingLabel: string;
  autoProceedHint: string;
}

const TRANSLATIONS: Record<LangKey, TranslationBundle> = {
  hinglish: {
    name: "Hinglish",
    badge: "Hinglish",
    speechCode: "hi-IN",
    greetingGreeting: "Namaste, main NIRNAY hoon.",
    greetingComfort: "Ghabraiye mat, main saath hoon. Jo hua hai aaram se batayein.",
    homeTitle: "Kya hua? Boliye, main sun raha hoon",
    homeSubtitle: "Mic dabakar boliye — rukne par khud aage badhega",
    listeningText: "Sun raha hoon... Boliye",
    processingText: "Samajh raha hoon...",
    orType: "ya yahan type karke batayein",
    cardsTitle: "Ya seedhe yahan se chunein",
    accidentTitle: "Road Accident",
    accidentDesc: "Ambulance, 112 madad aur suraksha",
    phoneTitle: "Phone Chori ya Gum",
    phoneDesc: "SIM block, UPI suraksha aur CEIR",
    upiTitle: "Bank / UPI Fraud",
    upiDesc: "Bank freeze, 1930 helpline aur refund",
    otherTitle: "Kuchh Aur Madad",
    otherDesc: "Situation batayein, sahi kadam jaanein",
    clarifyTitle: "Ek chhota sa sawaal",
    clarifySubtitle: "Sahi madad ke liye confirm karein:",
    tapToConfirm: "Jawab chunein:",
    clarifyVoiceHint: "Mic dabakar bolein ya upar option chunein",
    doneNext: "Ho gaya, agla kadam",
    repeat: "Dobara sunein",
    cantDoThis: "Yeh nahi ho raha",
    askDetails: "Aur jankari jodein",
    viewRecord: "Aapka record dekhein",
    recordTitle: "Aapka Incident Record",
    addPhoto: "Photo jodein",
    edit: "Badlein",
    createDraft: "Complaint draft banayein",
    deleteRecord: "Record delete karein",
    stuckTitle: "Doosra Rasta",
    stuckPrompt: "Agar yeh step abhi mushkil lag raha hai:",
    understood: "Samajh gaya",
    stepWord: "Step",
    ofWord: "of",
    incidentAccident: "Road Accident",
    incidentPhone: "Phone Gum / Chori",
    incidentUpi: "Bank / UPI Fraud",
    incidentOther: "Suraksha Margdarshan",
    casualHeader: "NIRNAY Saathi",
    casualPrompt: "Kuchh aur poochhna ho ya kisi madad ki zaroorat ho toh bolein:",
    voiceFallbackNote: "Awaaz Hindi/English fallback me chal rahi hai",
    micPermissionHint: "Mic access nahi mila — aap neeche type kar sakte hain.",
    homeBtn: "Home",
    stepsBtn: "Steps",
    speakingLabel: "Bol raha hai...",
    autoProceedHint: "Chup hone par khud aage badhega",
  },
  hi: {
    name: "हिन्दी",
    badge: "हिन्दी",
    speechCode: "hi-IN",
    greetingGreeting: "नमस्ते, मैं निर्णय हूँ।",
    greetingComfort: "घबराइए मत, मैं आपके साथ हूँ। जो हुआ है आराम से बताइए।",
    homeTitle: "क्या हुआ? बोलिए, मैं सुन रहा हूँ",
    homeSubtitle: "माइक दबाकर बोलिए — रुकने पर अपने आप आगे बढ़ेगा",
    listeningText: "सुन रहा हूँ... बोलिए",
    processingText: "समझ रहा हूँ...",
    orType: "या यहाँ लिखकर बताएं",
    cardsTitle: "या सीधे यहाँ से चुनें",
    accidentTitle: "सड़क दुर्घटना",
    accidentDesc: "एम्बुलेंस, 112 पुलिस एवं सुरक्षा",
    phoneTitle: "फोन चोरी या गुम",
    phoneDesc: "सिम बंद, UPI सुरक्षा व CEIR ब्लॉक",
    upiTitle: "बैंक / UPI धोखाधड़ी",
    upiDesc: "खाता फ्रीज, 1930 हेल्पलाइन व रिफंड",
    otherTitle: "अन्य सहायता",
    otherDesc: "स्थिति बताएं, सही कदम जानें",
    clarifyTitle: "एक छोटा सा सवाल",
    clarifySubtitle: "सही मदद के लिए पुष्टि करें:",
    tapToConfirm: "उत्तर चुनें:",
    clarifyVoiceHint: "माइक दबाकर बोलें या ऊपर विकल्प चुनें",
    doneNext: "हो गया, अगला कदम",
    repeat: "दोबारा सुनें",
    cantDoThis: "यह नहीं हो पा रहा",
    askDetails: "और जानकारी जोड़ें",
    viewRecord: "अपना रिकॉर्ड देखें",
    recordTitle: "आपका घटना रिकॉर्ड",
    addPhoto: "तस्वीर जोड़ें",
    edit: "बदलें",
    createDraft: "शिकायत पत्र तैयार करें",
    deleteRecord: "रिकॉर्ड हटाएं",
    stuckTitle: "वैकल्पिक रास्ता",
    stuckPrompt: "यदि यह कदम अभी कठिन लग रहा है:",
    understood: "समझ गया",
    stepWord: "चरण",
    ofWord: "/",
    incidentAccident: "सड़क दुर्घटना",
    incidentPhone: "फोन चोरी / गुम",
    incidentUpi: "वित्तीय धोखाधड़ी",
    incidentOther: "सुरक्षा मार्गदर्शन",
    casualHeader: "निर्णय साथी",
    casualPrompt: "कुछ और पूछना हो या कोई मदद चाहिए तो बोलिए:",
    voiceFallbackNote: "आवाज़ सहायक भाषा में चल रही है",
    micPermissionHint: "माइक अनुमति नहीं मिली — आप नीचे लिखकर बता सकते हैं।",
    homeBtn: "होम",
    stepsBtn: "चरण",
    speakingLabel: "बोल रहा है...",
    autoProceedHint: "बोलना रुकने पर स्वतः आगे बढ़ेगा",
  },
  en: {
    name: "English",
    badge: "EN",
    speechCode: "en-IN",
    greetingGreeting: "Hello, I am NIRNAY.",
    greetingComfort: "Take a breath, I am right here with you. Tell me what happened.",
    homeTitle: "What happened? Speak, I am listening",
    homeSubtitle: "Tap mic and speak naturally — proceeds automatically",
    listeningText: "Listening... speak freely",
    processingText: "Understanding...",
    orType: "or type your situation here",
    cardsTitle: "Or choose what fits best",
    accidentTitle: "Road Accident",
    accidentDesc: "Ambulance, 112 help & Good Samaritan protection",
    phoneTitle: "Lost or Stolen Phone",
    phoneDesc: "Block SIM, freeze UPI & CEIR IMEI lock",
    upiTitle: "Bank / UPI Fraud",
    upiDesc: "Freeze account, 1930 helpline & RBI rules",
    otherTitle: "Other Situation",
    otherDesc: "Share what happened for calm step-by-step help",
    clarifyTitle: "Quick Check",
    clarifySubtitle: "Please confirm this one detail:",
    tapToConfirm: "Choose an answer:",
    clarifyVoiceHint: "Speak your answer or tap an option above",
    doneNext: "Done, next step",
    repeat: "Listen again",
    cantDoThis: "I can't do this",
    askDetails: "Add more details",
    viewRecord: "View incident record",
    recordTitle: "Your Incident Record",
    addPhoto: "Add photo",
    edit: "Edit",
    createDraft: "Create complaint draft",
    deleteRecord: "Delete record",
    stuckTitle: "Alternative Option",
    stuckPrompt: "If you cannot do this step right now:",
    understood: "Got it",
    stepWord: "Step",
    ofWord: "of",
    incidentAccident: "Road Accident",
    incidentPhone: "Lost / Stolen Phone",
    incidentUpi: "Bank / UPI Fraud",
    incidentOther: "Safety Guidance",
    casualHeader: "NIRNAY Companion",
    casualPrompt: "Feel free to keep talking or pick an option below:",
    voiceFallbackNote: "Playing audio in available fallback voice",
    micPermissionHint: "Microphone unavailable — please type below instead.",
    homeBtn: "Home",
    stepsBtn: "Steps",
    speakingLabel: "Speaking...",
    autoProceedHint: "Auto-proceeds on pause",
  },
  mr: {
    name: "मराठी",
    badge: "मराठी",
    speechCode: "mr-IN",
    greetingGreeting: "नमस्कार, मी निर्णय आहे.",
    greetingComfort: "काळजी करू नका, मी सोबत आहे. काय झालंय ते शांतपणे सांगा.",
    homeTitle: "काय झाले? बोला, मी ऐकत आहे",
    homeSubtitle: "माइक दाबा आणि बोला — बोलणे थांबल्यावर पुढे जाईल",
    listeningText: "ऐकत आहे... बोला",
    processingText: "समजून घेत आहे...",
    orType: "किंवा येथे लिहून सांगा",
    cardsTitle: "किंवा यापैकी एक निवडा",
    accidentTitle: "रस्ता अपघात",
    accidentDesc: "रुग्णवाहिका, 112 पोलिस आणि संरक्षण",
    phoneTitle: "फोन चोरी किंवा गहाळ",
    phoneDesc: "सिम ब्लॉक, UPI सुरक्षा आणि CEIR",
    upiTitle: "बँक / UPI फसवणूक",
    upiDesc: "खाते फ्रीज, 1930 हेल्पलाइन व तक्रार",
    otherTitle: "इतर मदत",
    otherDesc: "परिस्थिती सांगा, योग्य पाऊल जाणून घ्या",
    clarifyTitle: "एक छोटा प्रश्न",
    clarifySubtitle: "योग्य मदतीसाठी कृपया खात्री करा:",
    tapToConfirm: "पर्याय निवडा:",
    clarifyVoiceHint: "बोलून सांगा किंवा वरील पर्यायावर टॅप करा",
    doneNext: "झाले, पुढचे पाऊल",
    repeat: "पुन्हा ऐका",
    cantDoThis: "हे मला जमत नाहीये",
    askDetails: "अधिक माहिती जोडा",
    viewRecord: "तुमची नोंद पहा",
    recordTitle: "तुमची घटना नोंद",
    addPhoto: "फोटो जोडा",
    edit: "बदला",
    createDraft: "तक्रार पत्र तयार करा",
    deleteRecord: "नोंद हटवा",
    stuckTitle: "पर्यायी मार्ग",
    stuckPrompt: "जर हे पाऊल आत्ता शक्य नसेल तर:",
    understood: "समजले",
    stepWord: "पाऊल",
    ofWord: "/",
    incidentAccident: "रस्ता अपघात",
    incidentPhone: "फोन चोरी / गहाळ",
    incidentUpi: "बँक / UPI फसवणूक",
    incidentOther: "सुरक्षा मार्गदर्शन",
    casualHeader: "निर्णय सोबती",
    casualPrompt: "पुढे बोलायचे असल्यास माइक दाबा किंवा खालील पर्याय निवडा:",
    voiceFallbackNote: "या डिव्हाइसवर मराठी आवाज नसल्याने हिंदी आवाजात ऐकवत आहे",
    micPermissionHint: "माइक उपलब्ध नाही — कृपया खाली टाइप करा.",
    homeBtn: "होम",
    stepsBtn: "पावले",
    speakingLabel: "बोलत आहे...",
    autoProceedHint: "थांबल्यावर आपोआप पुढे जाईल",
  },
  bn: {
    name: "বাংলা",
    badge: "বাংলা",
    speechCode: "bn-IN",
    greetingGreeting: "নমস্কার, আমি নির্ণয়।",
    greetingComfort: "ভয় পাবেন না, আমি পাশে আছি। কী হয়েছে ধীরে বলুন।",
    homeTitle: "কী হয়েছে? বলুন, আমি শুনছি",
    homeSubtitle: "মাইক চেপে বলুন — থামলে নিজে থেকেই এগোবে",
    listeningText: "শুনছি... বলুন",
    processingText: "বুঝে নিচ্ছি...",
    orType: "অথবা এখানে লিখে জানান",
    cardsTitle: "অথবা এখান থেকে বেছে নিন",
    accidentTitle: "সড়ক দুর্ঘটনা",
    accidentDesc: "অ্যাম্বুলেন্স, 112 পুলিশ ও সুরক্ষা",
    phoneTitle: "ফোন চুরি বা হারানো",
    phoneDesc: "সিম বন্ধ, UPI সুরক্ষা ও CEIR লক",
    upiTitle: "ব্যাংক / UPI জালিয়াতি",
    upiDesc: "অ্যাকাউন্ট ব্লক, 1930 হেল্পলাইন",
    otherTitle: "অন্যান্য সহায়তা",
    otherDesc: "পরিস্থিতি বলুন, সঠিক পদক্ষেপ জানুন",
    clarifyTitle: "একটি ছোট প্রশ্ন",
    clarifySubtitle: "সঠিক সাহায্যের জন্য নিশ্চিত করুন:",
    tapToConfirm: "উত্তর বেছে নিন:",
    clarifyVoiceHint: "কথা বলুন বা ওপরের বিকল্পে ট্যাপ করুন",
    doneNext: "হয়ে গেছে, পরের ধাপ",
    repeat: "আবার শুনুন",
    cantDoThis: "এটা করতে পারছি না",
    askDetails: "আরও তথ্য যোগ করুন",
    viewRecord: "আপনার রেকর্ড দেখুন",
    recordTitle: "আপনার ঘটনার রেকর্ড",
    addPhoto: "ছবি যুক্ত করুন",
    edit: "সম্পাদনা",
    createDraft: "অভিযোগের খসড়া তৈরি করুন",
    deleteRecord: "রেকর্ড মুছুন",
    stuckTitle: "বিকল্প উপায়",
    stuckPrompt: "এখন এই ধাপটি করা সম্ভব না হলে:",
    understood: "বুঝেছি",
    stepWord: "ধাপ",
    ofWord: "/",
    incidentAccident: "সড়ক দুর্ঘটনা",
    incidentPhone: "ফোন চুরি / হারানো",
    incidentUpi: "ব্যাংক / UPI জালিয়াতি",
    incidentOther: "নিরাপত্তা নির্দেশিকা",
    casualHeader: "নির্ণয় সাথী",
    casualPrompt: "আরও কিছু বলতে মাইক চাপুন বা নিচে থেকে বেছে নিন:",
    voiceFallbackNote: "এই ডিভাইসে বাংলা ভয়েস না থাকায় বিকল্প ভাষায় শোনানো হচ্ছে",
    micPermissionHint: "মাইক্রোফোন পাওয়া যায়নি — নিচে লিখে জানান।",
    homeBtn: "হোম",
    stepsBtn: "ধাপসমূহ",
    speakingLabel: "বলছে...",
    autoProceedHint: "থামলে স্বয়ংক্রিয়ভাবে এগোবে",
  },
  ta: {
    name: "தமிழ்",
    badge: "தமிழ்",
    speechCode: "ta-IN",
    greetingGreeting: "வணக்கம், நான் நிர்ணய்.",
    greetingComfort: "பயப்பட வேண்டாம், நான் உடனிருக்கிறேன். என்ன நடந்தது என்று சொல்லுங்கள்.",
    homeTitle: "என்ன நடந்தது? சொல்லுங்கள், கேட்கிறேன்",
    homeSubtitle: "மைக் அழுத்தி பேசுங்கள் — நிறுத்தியதும் தானாக தொடரும்",
    listeningText: "கேட்கிறேன்... பேசுங்கள்",
    processingText: "புரிந்து கொள்கிறேன்...",
    orType: "அல்லது இங்கே தட்டச்சு செய்யவும்",
    cardsTitle: "அல்லது கீழே உள்ளதைத் தேர்ந்தெடுக்கவும்",
    accidentTitle: "சாலை விபத்து",
    accidentDesc: "ஆம்புலன்ஸ், 112 உதவி மற்றும் பாதுகாப்பு",
    phoneTitle: "போன் திருடு / தொலைந்தது",
    phoneDesc: "சிம் முடக்கம், UPI பாதுகாப்பு & CEIR",
    upiTitle: "வங்கி / UPI மோசடி",
    upiDesc: "கணக்கு முடக்கம், 1930 உதவி எண்",
    otherTitle: "பிற உதவி",
    otherDesc: "நிலையைக் கூறி சரியான வழியைப் பெறுங்கள்",
    clarifyTitle: "ஒரு சிறிய கேள்வி",
    clarifySubtitle: "சரியான வழிகாட்டுதலுக்கு உறுதிப்படுத்தவும்:",
    tapToConfirm: "பதிலைத் தேர்ந்தெடுக்கவும்:",
    clarifyVoiceHint: "பேசுங்கள் அல்லது மேலே உள்ளதைத் தொடவும்",
    doneNext: "முடிந்தது, அடுத்த படி",
    repeat: "மீண்டும் கேளுங்கள்",
    cantDoThis: "இதை செய்ய முடியவில்லை",
    askDetails: "கூடுதல் விவரம் சேர்க்கவும்",
    viewRecord: "பதிவைப் பார்க்கவும்",
    recordTitle: "உங்கள் நிகழ்வு பதிவு",
    addPhoto: "படம் சேர்க்கவும்",
    edit: "திருத்தவும்",
    createDraft: "புகார் வரைவு தயாரிக்கவும்",
    deleteRecord: "பதிவை நீக்கு",
    stuckTitle: "மாற்று வழி",
    stuckPrompt: "இப்போது இதைச் செய்ய முடியாவிட்டால்:",
    understood: "புரிந்தது",
    stepWord: "படி",
    ofWord: "/",
    incidentAccident: "சாலை விபத்து",
    incidentPhone: "போன் தொலைந்தது",
    incidentUpi: "வங்கி மோசடி",
    incidentOther: "பாதுகாப்பு வழிகாட்டி",
    casualHeader: "நிர்ணய் துணை",
    casualPrompt: "மேலும் பேச மைக்கை அழுத்தவும் அல்லது கீழே தேர்ந்தெடுக்கவும்:",
    voiceFallbackNote: "தமிழ் குரல் இல்லாததால் மாற்று குரலில் ஒலிக்கிறது",
    micPermissionHint: "மைக் அனுமதி இல்லை — கீழே தட்டச்சு செய்யவும்.",
    homeBtn: "முகப்பு",
    stepsBtn: "படிகள்",
    speakingLabel: "பேசுகிறது...",
    autoProceedHint: "பேசுவதை நிறுத்தியதும் தொடரும்",
  },
};

export default function Home() {
  const [screen, setScreen] = useState<"home" | "clarify" | "guidance" | "record">("home");
  const [lang, setLang] = useState<LangKey>("hinglish");
  const [showLangMenu, setShowLangMenu] = useState<boolean>(false);

  const [incident, setIncident] = useState<GuidanceResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  // Voice & text input state
  const [showTypeInput, setShowTypeInput] = useState<boolean>(false);
  const [inputText, setInputText] = useState<string>("");
  const [isListening, setIsListening] = useState<boolean>(false);
  const [micNotice, setMicNotice] = useState<string | null>(null);
  const [speechRecognition, setSpeechRecognition] = useState<any>(null);

  // Audio playback state
  const [isSpeaking, setIsSpeaking] = useState<boolean>(false);
  const [voiceFallbackUsed, setVoiceFallbackUsed] = useState<boolean>(false);
  const voicesRef = useRef<SpeechSynthesisVoice[]>([]);
  const speakTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Modals & details
  const [showStuckModal, setShowStuckModal] = useState<boolean>(false);
  const [showDetailInput, setShowDetailInput] = useState<boolean>(false);
  const [detailText, setDetailText] = useState<string>("");

  const [showDraftModal, setShowDraftModal] = useState<boolean>(false);
  const [draftData, setDraftData] = useState<DocumentDraft | null>(null);
  const [showEditFactsModal, setShowEditFactsModal] = useState<boolean>(false);
  const [editFactText, setEditFactText] = useState<string>("");
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  // Refs to prevent stale closures inside Web Speech callbacks
  const silenceTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const currentTranscriptRef = useRef<string>("");
  const hasSubmittedSessionRef = useRef<boolean>(false);
  const screenRef = useRef(screen);
  const incidentRef = useRef(incident);
  const isLoadingRef = useRef(isLoading);
  const langRef = useRef(lang);

  screenRef.current = screen;
  incidentRef.current = incident;
  isLoadingRef.current = isLoading;
  langRef.current = lang;

  const t = TRANSLATIONS[lang] || TRANSLATIONS.hinglish;

  // Load saved language on mount
  useEffect(() => {
    if (typeof window !== "undefined") {
      const savedLang = localStorage.getItem("nirnay_lang") as LangKey;
      if (savedLang && TRANSLATIONS[savedLang]) {
        setLang(savedLang);
      }
    }
  }, []);

  // Load & cache SpeechSynthesis voices asynchronously
  useEffect(() => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    const syncVoices = () => {
      const list = window.speechSynthesis.getVoices();
      if (list && list.length > 0) {
        voicesRef.current = list;
      }
    };
    syncVoices();
    window.speechSynthesis.onvoiceschanged = syncVoices;
    return () => {
      window.speechSynthesis.onvoiceschanged = null;
    };
  }, []);

  const changeLanguage = (newLang: LangKey) => {
    setLang(newLang);
    setShowLangMenu(false);
    setVoiceFallbackUsed(false);
    if (typeof window !== "undefined") {
      localStorage.setItem("nirnay_lang", newLang);
    }
  };

  const stopSpeaking = useCallback(() => {
    if (speakTimerRef.current) {
      clearTimeout(speakTimerRef.current);
      speakTimerRef.current = null;
    }
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
    }
  }, []);

  /**
   * Calm, glitch-free TTS with script-safe fallback.
   * Prevents Chrome's cancel()-then-speak() silence bug and ensures Devanagari/Indic
   * text is never fed into an English-only voice that silently drops non-ASCII words.
   */
  const speak = useCallback(
    (primaryText: string, alternatives?: { hi?: string; hinglish?: string; en?: string }) => {
      if (typeof window === "undefined" || !("speechSynthesis" in window) || !primaryText) return;

      stopSpeaking();

      const performSpeak = () => {
        const voices =
          voicesRef.current.length > 0
            ? voicesRef.current
            : window.speechSynthesis.getVoices();
        if (voices.length > 0) voicesRef.current = voices;

        const pickNaturalVoice = (candidates: SpeechSynthesisVoice[]) => {
          if (candidates.length === 0) return undefined;
          return (
            candidates.find((v) => /natural|google|swara|madhur|kalpana|lekha|rishi/i.test(v.name)) ||
            candidates[0]
          );
        };

        const byPrefix = (prefix: string) =>
          voices.filter((v) => v.lang.toLowerCase().startsWith(prefix.toLowerCase()));

        const activeKey = langRef.current;
        let targetText = primaryText;
        let chosenVoice: SpeechSynthesisVoice | undefined;
        let chosenLang = TRANSLATIONS[activeKey].speechCode;
        let fallback = false;

        if (activeKey === "en") {
          chosenVoice = pickNaturalVoice([...byPrefix("en-IN"), ...byPrefix("en")]);
          chosenLang = chosenVoice?.lang || "en-IN";
        } else if (activeKey === "hinglish") {
          // Hinglish mixes Roman Hindi & English; hi-IN or en-IN reads it clearly
          const hiVoices = byPrefix("hi");
          const enInVoices = byPrefix("en-IN");
          if (hiVoices.length > 0) {
            chosenVoice = pickNaturalVoice(hiVoices);
            chosenLang = chosenVoice?.lang || "hi-IN";
          } else {
            chosenVoice = pickNaturalVoice([...enInVoices, ...byPrefix("en")]);
            chosenLang = chosenVoice?.lang || "en-IN";
          }
        } else if (activeKey === "hi") {
          const hiVoices = byPrefix("hi");
          if (hiVoices.length > 0) {
            chosenVoice = pickNaturalVoice(hiVoices);
            chosenLang = chosenVoice?.lang || "hi-IN";
          } else {
            // Avoid feeding Devanagari to an English voice (causes silent/broken playback)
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
            // Hindi voice reads Devanagari Marathi script clearly and calmly
            chosenVoice = pickNaturalVoice(hiVoices);
            chosenLang = chosenVoice?.lang || "hi-IN";
            fallback = true;
          } else {
            targetText = alternatives?.hinglish || alternatives?.en || primaryText;
            chosenVoice = pickNaturalVoice([...byPrefix("en-IN"), ...byPrefix("en")]);
            chosenLang = chosenVoice?.lang || "en-IN";
            fallback = true;
          }
        } else if (activeKey === "bn" || activeKey === "ta") {
          const prefix = activeKey;
          const nativeVoices = byPrefix(prefix);
          if (nativeVoices.length > 0) {
            chosenVoice = pickNaturalVoice(nativeVoices);
            chosenLang = chosenVoice?.lang || `${prefix}-IN`;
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
        utterance.rate = 0.92;
        utterance.pitch = 0.98;
        utterance.volume = 1.0;
        if (chosenVoice) utterance.voice = chosenVoice;

        utterance.onstart = () => setIsSpeaking(true);
        utterance.onend = () => setIsSpeaking(false);
        utterance.onerror = () => setIsSpeaking(false);

        window.speechSynthesis.speak(utterance);
      };

      // Small delay after cancel() prevents Chrome from dropping the new utterance
      speakTimerRef.current = setTimeout(performSpeak, 70);
    },
    [stopSpeaking]
  );

  // Localized helpers
  const getClarifyQuestion = (inc: GuidanceResponse | null) => {
    if (!inc) return t.clarifySubtitle;
    if (lang === "mr") return inc.question_mr || inc.question_hi || inc.question || t.clarifySubtitle;
    if (lang === "hi") return inc.question_hi || inc.question || t.clarifySubtitle;
    if (lang === "hinglish") return inc.question_hinglish || inc.question_hi || inc.question || t.clarifySubtitle;
    if (lang === "bn") return inc.question_bn || inc.question_hi || inc.question || t.clarifySubtitle;
    if (lang === "ta") return inc.question_ta || inc.question || t.clarifySubtitle;
    return inc.question || t.clarifySubtitle;
  };

  const getStepText = (step: PlaybookStep | undefined, inc: GuidanceResponse | null) => {
    const activeLang = langRef.current;
    if (activeLang === "mr") {
      return step?.instruction_mr || inc?.message_mr || step?.instruction_hi || step?.instruction || inc?.message || "";
    }
    if (activeLang === "hi") {
      return step?.instruction_hi || inc?.message_hi || step?.instruction || inc?.message || "";
    }
    if (activeLang === "hinglish") {
      return step?.instruction_hinglish || inc?.message_hinglish || step?.instruction_hi || step?.instruction || inc?.message || "";
    }
    if (activeLang === "bn") {
      return step?.instruction_bn || inc?.message_bn || step?.instruction_hi || step?.instruction || inc?.message || "";
    }
    if (activeLang === "ta") {
      return step?.instruction_ta || inc?.message_ta || step?.instruction || inc?.message || "";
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
    if (lang === "mr") return step.title_mr || step.title_hi || step.title;
    if (lang === "hi") return step.title_hi || step.title;
    if (lang === "hinglish") return step.title_hinglish || step.title_hi || step.title;
    if (lang === "bn") return step.title_bn || step.title_hi || step.title;
    if (lang === "ta") return step.title_ta || step.title;
    return step.title;
  };

  const getStepWarning = (step: PlaybookStep | undefined) => {
    if (!step) return null;
    if (lang === "mr") return step.safety_warning_mr || step.safety_warning_hi || step.safety_warning;
    if (lang === "hi") return step.safety_warning_hi || step.safety_warning;
    if (lang === "hinglish") return step.safety_warning_hinglish || step.safety_warning_hi || step.safety_warning;
    if (lang === "bn") return step.safety_warning_bn || step.safety_warning_hi || step.safety_warning;
    if (lang === "ta") return step.safety_warning_ta || step.safety_warning;
    return step.safety_warning;
  };

  const getStepStuckAlternative = (step: PlaybookStep | undefined) => {
    if (!step) return t.stuckPrompt;
    if (lang === "mr") return step.stuck_alternative_mr || step.stuck_alternative_hi || step.stuck_alternative;
    if (lang === "hi") return step.stuck_alternative_hi || step.stuck_alternative;
    if (lang === "hinglish") return step.stuck_alternative_hinglish || step.stuck_alternative_hi || step.stuck_alternative;
    if (lang === "bn") return step.stuck_alternative_bn || step.stuck_alternative_hi || step.stuck_alternative;
    if (lang === "ta") return step.stuck_alternative_ta || step.stuck_alternative;
    return step.stuck_alternative || step.stuck_alternative_hi;
  };

  const getTimelineDescription = (evt: TimelineEvent) => {
    if (lang === "mr") return evt.description_mr || evt.description_hi || evt.description;
    if (lang === "hi") return evt.description_hi || evt.description;
    if (lang === "hinglish") return evt.description_hinglish || evt.description_hi || evt.description;
    return evt.description;
  };

  const handleStartIncident = useCallback(
    async (phrase: string) => {
      const clean = phrase.trim();
      if (!clean || isLoadingRef.current) return;
      setIsLoading(true);
      setInputText("");
      currentTranscriptRef.current = "";
      stopSpeaking();

      try {
        const res = await fetch("/api/v1/incidents/start", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            text: clean,
            preferred_language: langRef.current === "hinglish" ? "hinglish" : TRANSLATIONS[langRef.current].speechCode,
          }),
        });

        if (!res.ok) {
          setMicNotice("Server error. Please check that the NIRNAY backend is running.");
          return;
        }

        const data: GuidanceResponse = await res.json();
        setIncident(data);
        setMicNotice(null);

        if (data.clarification_needed) {
          setScreen("clarify");
          const qText =
            langRef.current === "mr"
              ? data.question_mr || data.question_hi || data.question || ""
              : langRef.current === "hi"
              ? data.question_hi || data.question || ""
              : langRef.current === "hinglish"
              ? data.question_hinglish || data.question_hi || data.question || ""
              : langRef.current === "bn"
              ? data.question_bn || data.question_hi || data.question || ""
              : langRef.current === "ta"
              ? data.question_ta || data.question || ""
              : data.question || "";

          speak(qText, {
            hi: data.question_hi,
            hinglish: data.question_hinglish,
            en: data.question,
          });
        } else {
          setScreen("guidance");
          const textToRead = getStepText(data.current_step_data, data);
          speak(textToRead, getStepSpeechAlternatives(data.current_step_data, data));
        }
      } catch {
        setMicNotice("Network error connecting to NIRNAY backend.");
      } finally {
        setIsLoading(false);
      }
    },
    [speak, stopSpeaking]
  );

  const handleAnswerClarification = useCallback(
    async (answer: string) => {
      const activeInc = incidentRef.current;
      const clean = answer.trim();
      if (!activeInc || !clean || isLoadingRef.current) return;

      setIsLoading(true);
      setInputText("");
      currentTranscriptRef.current = "";
      stopSpeaking();

      try {
        const res = await fetch(`/api/v1/incidents/${activeInc.incident_id}/clarify`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ answer: clean }),
        });

        if (!res.ok) {
          setMicNotice("Could not process answer. Please try tapping an option.");
          return;
        }

        const data: GuidanceResponse = await res.json();
        setIncident(data);
        setScreen("guidance");

        const textToRead = getStepText(data.current_step_data, data);
        speak(textToRead, getStepSpeechAlternatives(data.current_step_data, data));
      } catch {
        setMicNotice("Connection error while confirming detail.");
      } finally {
        setIsLoading(false);
      }
    },
    [speak, stopSpeaking]
  );

  // Latest router ref so Web Speech callbacks NEVER capture stale state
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
    } else {
      handleStartIncident(clean);
    }
  };

  // Web Speech Recognition setup with auto-silence VAD & clean error handling
  useEffect(() => {
    if (typeof window === "undefined") return;
    const SpeechRec =
      (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRec) return;

    const recog = new SpeechRec();
    recog.continuous = false;
    recog.interimResults = true;
    recog.lang = t.speechCode;

    recog.onresult = (event: any) => {
      let transcript = "";
      for (let i = 0; i < event.results.length; i++) {
        transcript += event.results[i][0].transcript;
      }
      const spoken = transcript.trim();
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
        }, 1300);
      }
    };

    recog.onend = () => {
      setIsListening(false);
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
      if (silenceTimerRef.current) {
        clearTimeout(silenceTimerRef.current);
        silenceTimerRef.current = null;
      }
      const errType = event?.error;
      if (errType === "not-allowed" || errType === "service-not-allowed") {
        setMicNotice(t.micPermissionHint);
        setShowTypeInput(true);
      } else if (errType === "language-not-supported" && recog.lang !== "hi-IN") {
        recog.lang = "hi-IN";
      }
    };

    setSpeechRecognition(recog);
    return () => {
      try {
        recog.abort();
      } catch {}
    };
  }, [lang, t.speechCode, t.micPermissionHint]);

  const handleNextStep = async () => {
    if (!incident) return;
    setIsLoading(true);
    stopSpeaking();
    try {
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/next`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ confirmed_step: incident.current_step }),
      });

      if (!res.ok) return;

      const data: GuidanceResponse = await res.json();
      setIncident(data);

      if (data.current_step > data.total_steps) {
        setScreen("record");
      } else {
        const nextText = getStepText(data.current_step_data, data);
        speak(nextText, getStepSpeechAlternatives(data.current_step_data, data));
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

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
        await fetchIncident(incident.incident_id);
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

  const handleCreateDraft = async () => {
    if (!incident) return;
    try {
      const draftType = incident.incident_type === "lost_phone" ? "police_report" : "bank_dispute";
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/draft/${draftType}`);
      if (res.ok) {
        const data = await res.json();
        setDraftData(data);
        setShowDraftModal(true);
      }
    } catch {
      setMicNotice("Could not generate complaint draft.");
    }
  };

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

  const toggleListening = () => {
    if (!speechRecognition) {
      setShowTypeInput(true);
      setMicNotice(t.micPermissionHint);
      return;
    }
    setMicNotice(null);
    stopSpeaking();

    if (isListening) {
      try {
        speechRecognition.stop();
      } catch {}
      setIsListening(false);
      const spoken = currentTranscriptRef.current.trim() || inputText.trim();
      if (spoken) {
        submitPhraseRef.current(spoken);
      }
    } else {
      setInputText("");
      currentTranscriptRef.current = "";
      hasSubmittedSessionRef.current = false;
      try {
        speechRecognition.start();
        setIsListening(true);
      } catch {
        setShowTypeInput(true);
      }
    }
  };

  const getTopCallAction = () => {
    if (!incident) return null;
    if (incident.incident_type === "road_accident") {
      return { label: "Call 112", tel: "112", bg: "bg-red-50 text-red-700 border border-red-200" };
    }
    if (incident.incident_type === "financial_fraud") {
      if (incident.current_step === 2) {
        return { label: "Call 1930", tel: "1930", bg: "bg-blue-50 text-blue-700 border border-blue-200" };
      }
      return null;
    }
    if (incident.incident_type === "lost_phone") {
      return { label: "Call 198", tel: "198", bg: "bg-purple-50 text-purple-800 border border-purple-200" };
    }
    return null;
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
      case "general_guidance":
        return t.casualHeader;
      default:
        return t.incidentOther;
    }
  };

  const getClarificationOptions = () => {
    if (!incident) return [];
    if (incident.clarification_options_localized && incident.clarification_options_localized[lang]) {
      return incident.clarification_options_localized[lang];
    }
    return incident.clarification_options || [];
  };

  const startCardFlow = (type: "accident" | "phone" | "fraud" | "other") => {
    const prompts: Record<typeof type, Record<LangKey, string>> = {
      accident: {
        en: "Road accident emergency",
        mr: "रस्त्यावर अपघात झाला आहे, तातडीने मदत हवी आहे",
        hi: "सड़क पर दुर्घटना हो गई है, तुरंत मदद चाहिए",
        hinglish: "Road par accident ho gaya hai, madad chahiye",
        bn: "রাস্তায় দুর্ঘটনা ঘটেছে, জরুরি সাহায্য চাই",
        ta: "சாலையில் விபத்து ஏற்பட்டுள்ளது, உடனடி உதவி தேவை",
      },
      phone: {
        en: "My phone was stolen, block SIM and UPI",
        mr: "माझा फोन चोरीला गेला आहे किंवा हरवला आहे",
        hi: "मेरा फोन चोरी या गुम हो गया है",
        hinglish: "Mera phone chori ya gum ho gaya hai",
        bn: "আমার ফোন চুরি হয়েছে বা হারিয়ে গেছে",
        ta: "என் போன் திருடப்பட்டது அல்லது தொலைந்துவிட்டது",
      },
      fraud: {
        en: "Unauthorized money debited from bank account",
        mr: "माझ्या बँक खात्यातून अनधिकृतपणे पैसे कापले गेले आहेत",
        hi: "मेरे खाते से अनधिकृत पैसे कट गए हैं",
        hinglish: "Mere account se paise cut gaye hain, fraud hua hai",
        bn: "আমার ব্যাংক অ্যাকাউন্ট থেকে অবৈধভাবে টাকা কেটে গেছে",
        ta: "என் வங்கிக் கணக்கிலிருந்து அனுமதியின்றி பணம் எடுக்கப்பட்டது",
      },
      other: {
        en: "Need emergency guidance for unexpected situation",
        mr: "मला तातडीची मदत आणि मार्गदर्शन हवे आहे",
        hi: "मुझे किसी आपातकालीन स्थिति में मार्गदर्शन चाहिए",
        hinglish: "Mujhe kisi emergency me turant guidance chahiye",
        bn: "জরুরি পরিস্থিতিতে আমার সঠিক নির্দেশনা প্রয়োজন",
        ta: "எனக்கு அவசர வழிகாட்டுதல் தேவை",
      },
    };
    handleStartIncident(prompts[type][lang] || prompts[type].en);
  };

  return (
    <div
      lang={lang === "hinglish" ? "en" : lang}
      className="min-h-screen bg-[#F3F2EE] md:py-6 flex justify-center items-start text-neutral-900 font-sans selection:bg-blue-100"
    >
      {/* Mobile-first App Frame */}
      <div className="w-full max-w-[430px] min-h-screen md:min-h-[780px] bg-white md:rounded-3xl shadow-lg border border-neutral-200/80 flex flex-col justify-between overflow-hidden relative">

        {/* ============================================================== */}
        {/* SCREEN 1: HOME                                                 */}
        {/* ============================================================== */}
        {screen === "home" && (
          <div className="p-5 flex-1 flex flex-col justify-between">
            <div>
              {/* Clean Header + Language Switcher */}
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <div className="flex items-center gap-2.5">
                  <div className="w-8 h-8 rounded-xl bg-neutral-900 flex items-center justify-center text-white font-bold text-sm">
                    N
                  </div>
                  <div>
                    <span className="font-semibold text-[15px] tracking-tight text-neutral-900 block leading-none">
                      NIRNAY
                    </span>
                    <span className="text-[11px] text-neutral-500 block mt-0.5">
                      From Confusion to Clarity
                    </span>
                  </div>
                </div>

                <div className="relative">
                  <button
                    onClick={() => setShowLangMenu(!showLangMenu)}
                    className="text-xs px-3 py-1.5 rounded-xl border border-neutral-200 font-medium text-neutral-800 hover:bg-neutral-50 flex items-center gap-1.5 transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
                  >
                    <Globe className="w-3.5 h-3.5 text-neutral-600" />
                    <span>{t.badge}</span>
                  </button>

                  {showLangMenu && (
                    <div className="absolute right-0 top-10 bg-white border border-neutral-200 rounded-2xl shadow-xl p-1.5 z-40 w-40 space-y-0.5">
                      {(Object.keys(TRANSLATIONS) as LangKey[]).map((k) => (
                        <button
                          key={k}
                          onClick={() => changeLanguage(k)}
                          className={`w-full text-left px-3 py-2 text-xs rounded-xl transition-colors flex items-center justify-between ${
                            lang === k
                              ? "bg-neutral-100 text-neutral-900 font-semibold"
                              : "text-neutral-700 hover:bg-neutral-50 font-normal"
                          }`}
                        >
                          <span>{TRANSLATIONS[k].name}</span>
                          {lang === k && <Check className="w-3.5 h-3.5 text-blue-600" />}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* Calm Personal Welcome */}
              <div className="mt-4 px-3.5 py-3 rounded-2xl bg-[#F8F7F4] border border-neutral-200/70 flex items-start gap-2.5">
                <HeartHandshake className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
                <div className="text-xs text-neutral-800 leading-relaxed">
                  <p className="font-semibold text-neutral-900">{t.greetingGreeting}</p>
                  <p className="text-neutral-600 mt-0.5">{t.greetingComfort}</p>
                </div>
              </div>
            </div>

            {/* Central Hero Mic */}
            <div className="flex flex-col items-center justify-center my-5 text-center">
              <h1 className="text-xl font-bold text-neutral-900 mb-1.5 leading-snug px-2">
                {t.homeTitle}
              </h1>

              <p className="text-xs text-neutral-500 mb-6 px-4">
                {isListening ? t.listeningText : t.homeSubtitle}
              </p>

              <div className="relative flex items-center justify-center">
                {isListening && (
                  <div className="absolute w-28 h-28 rounded-full bg-red-400/25 voice-ring pointer-events-none" />
                )}

                <button
                  onClick={toggleListening}
                  disabled={isLoading}
                  className={`w-24 h-24 rounded-full flex items-center justify-center shadow-lg transition-all duration-200 active:scale-95 z-10 focus:outline-none focus-visible:ring-4 focus-visible:ring-blue-300 ${
                    isListening
                      ? "bg-red-600 text-white ring-4 ring-red-100"
                      : "bg-[#2563EB] hover:bg-[#1D4ED8] text-white"
                  }`}
                  title="Tap to speak"
                >
                  {isListening ? (
                    <MicOff className="w-9 h-9" />
                  ) : (
                    <Mic className="w-9 h-9" />
                  )}
                </button>
              </div>

              {(isListening || inputText || isLoading) && (
                <div className="w-full mt-4 p-3 rounded-2xl bg-neutral-50 border border-neutral-200 text-left">
                  <div className="flex items-center justify-between text-[11px] text-neutral-500 mb-1">
                    <span className="font-medium text-blue-600">
                      {isLoading ? t.processingText : t.listeningText}
                    </span>
                    <span className="text-[10px] text-neutral-400">{t.autoProceedHint}</span>
                  </div>
                  <p className="text-xs font-medium text-neutral-900 leading-relaxed min-h-[18px]">
                    {inputText || "..."}
                  </p>
                </div>
              )}

              {micNotice && (
                <p className="mt-2.5 text-[11px] text-amber-700 bg-amber-50 border border-amber-200 px-3 py-1.5 rounded-xl">
                  {micNotice}
                </p>
              )}

              {showTypeInput && !isListening && (
                <div className="w-full mt-3 flex items-center gap-2">
                  <input
                    type="text"
                    value={inputText}
                    onChange={(e) => setInputText(e.target.value)}
                    placeholder={t.orType}
                    className="w-full text-xs p-2.5 rounded-xl border border-neutral-300 bg-white text-neutral-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
                    onKeyDown={(e) => {
                      if (e.key === "Enter") handleStartIncident(inputText);
                    }}
                    autoFocus
                  />
                  <button
                    onClick={() => handleStartIncident(inputText)}
                    disabled={isLoading || !inputText.trim()}
                    className="px-3.5 py-2.5 rounded-xl bg-neutral-900 text-white text-xs font-semibold hover:bg-neutral-800 disabled:opacity-40 shrink-0"
                  >
                    Go
                  </button>
                </div>
              )}

              {!showTypeInput && !inputText && !isListening && (
                <button
                  onClick={() => setShowTypeInput(true)}
                  className="text-xs text-neutral-500 hover:text-neutral-800 underline underline-offset-2 mt-4 transition-colors"
                >
                  {t.orType}
                </button>
              )}
            </div>

            {/* Clean Quick Action Cards */}
            <div>
              <p className="text-[11px] font-medium text-neutral-500 mb-2.5 text-center">
                {t.cardsTitle}
              </p>

              <div className="grid grid-cols-2 gap-2.5">
                <button
                  onClick={() => startCardFlow("accident")}
                  disabled={isLoading}
                  className="p-3 rounded-2xl border border-neutral-200 bg-[#FAF9F6] hover:border-red-300 hover:bg-red-50/40 text-left transition-colors flex flex-col justify-between focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
                >
                  <div>
                    <div className="w-8 h-8 rounded-xl bg-red-100 text-red-700 flex items-center justify-center mb-2">
                      <AlertTriangle className="w-4 h-4" />
                    </div>
                    <span className="font-semibold text-xs text-neutral-900 block leading-snug">
                      {t.accidentTitle}
                    </span>
                  </div>
                  <span className="text-[11px] text-neutral-500 mt-1 line-clamp-2 leading-snug">
                    {t.accidentDesc}
                  </span>
                </button>

                <button
                  onClick={() => startCardFlow("phone")}
                  disabled={isLoading}
                  className="p-3 rounded-2xl border border-neutral-200 bg-[#FAF9F6] hover:border-purple-300 hover:bg-purple-50/40 text-left transition-colors flex flex-col justify-between focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
                >
                  <div>
                    <div className="w-8 h-8 rounded-xl bg-purple-100 text-purple-700 flex items-center justify-center mb-2">
                      <Smartphone className="w-4 h-4" />
                    </div>
                    <span className="font-semibold text-xs text-neutral-900 block leading-snug">
                      {t.phoneTitle}
                    </span>
                  </div>
                  <span className="text-[11px] text-neutral-500 mt-1 line-clamp-2 leading-snug">
                    {t.phoneDesc}
                  </span>
                </button>

                <button
                  onClick={() => startCardFlow("fraud")}
                  disabled={isLoading}
                  className="p-3 rounded-2xl border border-neutral-200 bg-[#FAF9F6] hover:border-emerald-300 hover:bg-emerald-50/40 text-left transition-colors flex flex-col justify-between focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
                >
                  <div>
                    <div className="w-8 h-8 rounded-xl bg-emerald-100 text-emerald-700 flex items-center justify-center mb-2">
                      <CreditCard className="w-4 h-4" />
                    </div>
                    <span className="font-semibold text-xs text-neutral-900 block leading-snug">
                      {t.upiTitle}
                    </span>
                  </div>
                  <span className="text-[11px] text-neutral-500 mt-1 line-clamp-2 leading-snug">
                    {t.upiDesc}
                  </span>
                </button>

                <button
                  onClick={() => startCardFlow("other")}
                  disabled={isLoading}
                  className="p-3 rounded-2xl border border-neutral-200 bg-[#FAF9F6] hover:border-blue-300 hover:bg-blue-50/40 text-left transition-colors flex flex-col justify-between focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
                >
                  <div>
                    <div className="w-8 h-8 rounded-xl bg-blue-100 text-blue-700 flex items-center justify-center mb-2">
                      <LifeBuoy className="w-4 h-4" />
                    </div>
                    <span className="font-semibold text-xs text-neutral-900 block leading-snug">
                      {t.otherTitle}
                    </span>
                  </div>
                  <span className="text-[11px] text-neutral-500 mt-1 line-clamp-2 leading-snug">
                    {t.otherDesc}
                  </span>
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 2: CLARIFICATION TRIAGE                                 */}
        {/* ============================================================== */}
        {screen === "clarify" && incident && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <button
                  onClick={() => {
                    stopSpeaking();
                    setInputText("");
                    setScreen("home");
                  }}
                  className="flex items-center gap-1 text-xs font-medium text-neutral-600 hover:text-neutral-900"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>{t.homeBtn}</span>
                </button>
                <span className="text-xs font-semibold text-neutral-700">
                  {t.clarifyTitle}
                </span>
                <div className="w-10" />
              </div>

              <div className="mt-4 p-3 rounded-2xl bg-[#F8F7F4] border border-neutral-200/70 flex items-start gap-2.5">
                <MessageCircle className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
                <p className="text-xs text-neutral-700 leading-relaxed">
                  {t.greetingComfort}
                </p>
              </div>

              <div className="mt-6 mb-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-medium text-blue-700">
                    {t.clarifySubtitle}
                  </span>
                  {isSpeaking ? (
                    <button
                      onClick={stopSpeaking}
                      className="text-[11px] text-blue-700 font-medium flex items-center gap-1"
                    >
                      <Volume2 className="w-3.5 h-3.5" />
                      <span>{t.speakingLabel}</span>
                    </button>
                  ) : (
                    <button
                      onClick={() =>
                        speak(getClarifyQuestion(incident), {
                          hi: incident.question_hi,
                          hinglish: incident.question_hinglish,
                          en: incident.question,
                        })
                      }
                      className="p-1 rounded-full text-neutral-500 hover:text-neutral-800"
                      title={t.repeat}
                    >
                      <Volume2 className="w-4 h-4" />
                    </button>
                  )}
                </div>

                <h2 className="text-xl font-bold text-neutral-900 leading-snug">
                  {getClarifyQuestion(incident)}
                </h2>

                {voiceFallbackUsed && (
                  <p className="text-[10px] text-neutral-400 mt-1.5">{t.voiceFallbackNote}</p>
                )}
              </div>

              {/* Uniform neutral chips (zero misleading blue border) */}
              <div className="mt-5 space-y-2">
                <span className="text-xs font-medium text-neutral-500 block">
                  {t.tapToConfirm}
                </span>
                <div className="flex flex-col gap-2">
                  {getClarificationOptions().map((opt, i) => (
                    <button
                      key={i}
                      onClick={() => handleAnswerClarification(opt)}
                      disabled={isLoading}
                      className="w-full p-3.5 rounded-2xl border border-neutral-200 bg-white hover:bg-neutral-50 hover:border-neutral-400 text-left text-xs font-semibold text-neutral-900 transition-colors flex items-center justify-between group focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500"
                    >
                      <span>{opt}</span>
                      <ChevronRight className="w-4 h-4 text-neutral-400 group-hover:text-neutral-700 transition-colors" />
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <div className="pt-5 border-t border-neutral-100 flex flex-col items-center">
              <button
                onClick={toggleListening}
                className={`w-16 h-16 rounded-full flex items-center justify-center shadow-md transition-all active:scale-95 focus:outline-none focus-visible:ring-4 focus-visible:ring-blue-300 ${
                  isListening
                    ? "bg-red-600 text-white ring-4 ring-red-100"
                    : "bg-[#2563EB] hover:bg-[#1D4ED8] text-white"
                }`}
                title="Speak answer"
              >
                {isListening ? <MicOff className="w-7 h-7" /> : <Mic className="w-7 h-7" />}
              </button>
              <p className="text-[11px] text-neutral-500 mt-2 text-center">
                {isListening ? t.listeningText : t.clarifyVoiceHint}
              </p>

              {inputText && (
                <p className="text-xs font-medium text-neutral-800 mt-2 bg-neutral-100 px-3 py-1.5 rounded-xl border border-neutral-200">
                  &ldquo;{inputText}&rdquo;
                </p>
              )}
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 3A: CASUAL / FRIENDLY COMPANION VIEW (general_guidance) */}
        {/* ============================================================== */}
        {screen === "guidance" && incident && incident.incident_type === "general_guidance" && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <button
                  onClick={() => {
                    stopSpeaking();
                    setInputText("");
                    setScreen("home");
                  }}
                  className="flex items-center gap-1 text-xs font-medium text-neutral-600 hover:text-neutral-900"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>{t.homeBtn}</span>
                </button>
                <span className="text-xs font-semibold text-neutral-700">{t.casualHeader}</span>
                {isSpeaking ? (
                  <button
                    onClick={stopSpeaking}
                    className="px-2.5 py-1 rounded-full bg-blue-50 text-blue-700 font-medium text-[11px] flex items-center gap-1"
                  >
                    <Volume2 className="w-3.5 h-3.5" />
                    <span>{t.speakingLabel}</span>
                  </button>
                ) : (
                  <button
                    onClick={() =>
                      speak(
                        getStepText(incident.current_step_data, incident),
                        getStepSpeechAlternatives(incident.current_step_data, incident)
                      )
                    }
                    className="p-1.5 rounded-full text-neutral-500 hover:text-neutral-800"
                    title={t.repeat}
                  >
                    <Volume2 className="w-4 h-4" />
                  </button>
                )}
              </div>

              <div className="mt-6 p-4 rounded-2xl bg-[#F8F7F4] border border-neutral-200/80 space-y-2">
                <h2 className="text-base font-bold text-neutral-900">
                  {getStepTitle(incident.current_step_data)}
                </h2>
                <p className="text-sm text-neutral-800 leading-relaxed">
                  {getStepText(incident.current_step_data, incident)}
                </p>
                {voiceFallbackUsed && (
                  <p className="text-[10px] text-neutral-400">{t.voiceFallbackNote}</p>
                )}
              </div>

              {/* Talk again right here */}
              <div className="mt-6 flex flex-col items-center">
                <button
                  onClick={toggleListening}
                  disabled={isLoading}
                  className={`w-16 h-16 rounded-full flex items-center justify-center shadow-md transition-all active:scale-95 ${
                    isListening
                      ? "bg-red-600 text-white ring-4 ring-red-100"
                      : "bg-[#2563EB] hover:bg-[#1D4ED8] text-white"
                  }`}
                >
                  {isListening ? <MicOff className="w-7 h-7" /> : <Mic className="w-7 h-7" />}
                </button>
                <p className="text-xs text-neutral-500 mt-2 text-center">
                  {isListening ? t.listeningText : t.casualPrompt}
                </p>
                {inputText && (
                  <p className="text-xs font-medium text-neutral-800 mt-2 bg-neutral-100 px-3 py-1.5 rounded-xl border border-neutral-200">
                    &ldquo;{inputText}&rdquo;
                  </p>
                )}
              </div>
            </div>

            {/* Quick Emergency Cards in case user needs actual help */}
            <div className="pt-4 border-t border-neutral-100">
              <div className="grid grid-cols-3 gap-2">
                <button
                  onClick={() => startCardFlow("accident")}
                  className="p-2.5 rounded-xl border border-neutral-200 bg-white hover:bg-red-50/50 text-center text-[11px] font-medium text-neutral-800"
                >
                  {t.accidentTitle}
                </button>
                <button
                  onClick={() => startCardFlow("phone")}
                  className="p-2.5 rounded-xl border border-neutral-200 bg-white hover:bg-purple-50/50 text-center text-[11px] font-medium text-neutral-800"
                >
                  {t.phoneTitle}
                </button>
                <button
                  onClick={() => startCardFlow("fraud")}
                  className="p-2.5 rounded-xl border border-neutral-200 bg-white hover:bg-emerald-50/50 text-center text-[11px] font-medium text-neutral-800"
                >
                  {t.upiTitle}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 3B: ONE-STEP-AT-A-TIME EMERGENCY GUIDANCE               */}
        {/* ============================================================== */}
        {screen === "guidance" && incident && incident.incident_type !== "general_guidance" && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <button
                  onClick={() => {
                    stopSpeaking();
                    setInputText("");
                    setScreen("home");
                  }}
                  className="flex items-center gap-1 text-xs font-medium text-neutral-600 hover:text-neutral-900"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>{t.homeBtn}</span>
                </button>

                <div className="text-center">
                  <span className="text-xs font-semibold text-neutral-700">
                    {incident.total_steps <= 1
                      ? getIncidentHeaderTitle()
                      : `${getIncidentHeaderTitle()} · ${t.stepWord} ${incident.current_step} ${t.ofWord} ${incident.total_steps}`}
                  </span>
                </div>

                {getTopCallAction() ? (
                  <a
                    href={`tel:${getTopCallAction()?.tel}`}
                    className={`text-[11px] font-semibold px-2.5 py-1 rounded-full flex items-center gap-1 ${getTopCallAction()?.bg}`}
                  >
                    <Phone className="w-3 h-3 fill-current" />
                    <span>{getTopCallAction()?.label}</span>
                  </a>
                ) : (
                  <div className="w-12" />
                )}
              </div>

              <div className="mt-6 mb-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-semibold text-blue-700">
                    {t.stepWord} {incident.current_step}
                  </span>

                  {isSpeaking ? (
                    <button
                      onClick={stopSpeaking}
                      className="px-2.5 py-1 rounded-full bg-blue-50 text-blue-700 font-medium text-[11px] flex items-center gap-1.5"
                      title="Mute voice"
                    >
                      <Volume2 className="w-3.5 h-3.5" />
                      <span>{t.speakingLabel}</span>
                    </button>
                  ) : (
                    <button
                      onClick={() =>
                        speak(
                          getStepText(incident.current_step_data, incident),
                          getStepSpeechAlternatives(incident.current_step_data, incident)
                        )
                      }
                      className="p-1.5 rounded-full text-neutral-500 hover:text-neutral-800"
                      title={t.repeat}
                    >
                      <Volume2 className="w-4 h-4" />
                    </button>
                  )}
                </div>

                <h2 className="text-xl font-bold text-neutral-900 leading-snug">
                  {getStepTitle(incident.current_step_data)}
                </h2>

                <p className="text-[15px] text-neutral-800 mt-3 leading-relaxed">
                  {getStepText(incident.current_step_data, incident)}
                </p>

                {voiceFallbackUsed && (
                  <p className="text-[10px] text-neutral-400 mt-1.5">{t.voiceFallbackNote}</p>
                )}
              </div>

              {getStepWarning(incident.current_step_data) && (
                <div className="my-4 p-3.5 rounded-2xl bg-amber-50 border border-amber-200/80 text-amber-950 flex items-start gap-2.5">
                  <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                  <p className="text-xs font-medium leading-relaxed">
                    {getStepWarning(incident.current_step_data)}
                  </p>
                </div>
              )}

              <div className="text-[11px] text-neutral-400 mt-1">
                <span>
                  {incident.current_step_data?.source_info || "Source: Verified Regulatory Protocol"}
                </span>
              </div>
            </div>

            <div className="space-y-2.5 pt-6">
              <button
                onClick={handleNextStep}
                disabled={isLoading}
                className="w-full py-3.5 px-4 rounded-2xl bg-neutral-900 hover:bg-neutral-800 text-white font-semibold text-sm flex items-center justify-center gap-2 shadow-sm transition-colors disabled:opacity-50"
              >
                <span>{t.doneNext}</span>
                <ChevronRight className="w-4 h-4" />
              </button>

              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() =>
                    speak(
                      getStepText(incident.current_step_data, incident),
                      getStepSpeechAlternatives(incident.current_step_data, incident)
                    )
                  }
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-medium flex items-center justify-center gap-1.5 transition-colors"
                >
                  <Volume2 className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.repeat}</span>
                </button>

                <button
                  onClick={() => setShowStuckModal(true)}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-medium flex items-center justify-center gap-1.5 transition-colors"
                >
                  <HelpCircle className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.cantDoThis}</span>
                </button>
              </div>

              <button
                onClick={() => setShowDetailInput(!showDetailInput)}
                className="w-full py-2.5 px-4 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-700 text-xs font-medium flex items-center justify-center gap-1.5 transition-colors"
              >
                <Mic className="w-3.5 h-3.5 text-neutral-600" />
                <span>{t.askDetails}</span>
              </button>

              {showDetailInput && (
                <form
                  onSubmit={handleAddDetail}
                  className="mt-2 p-2.5 rounded-xl bg-neutral-50 border border-neutral-200 flex items-center gap-2"
                >
                  <input
                    type="text"
                    value={detailText}
                    onChange={(e) => setDetailText(e.target.value)}
                    placeholder="Vehicle number, bank name, location..."
                    className="flex-1 text-xs p-2 rounded-lg border border-neutral-300 bg-white text-neutral-900 focus:outline-none focus:ring-1 focus:ring-blue-500"
                    autoFocus
                  />
                  <button
                    type="submit"
                    disabled={!detailText.trim()}
                    className="px-3 py-2 rounded-lg bg-neutral-900 text-white text-xs font-semibold disabled:opacity-40"
                  >
                    Save
                  </button>
                </form>
              )}

              <div className="text-center pt-1">
                <button
                  onClick={() => setScreen("record")}
                  className="text-xs text-neutral-500 hover:text-neutral-800 underline underline-offset-2"
                >
                  {t.viewRecord}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 4: INCIDENT RECORD                                      */}
        {/* ============================================================== */}
        {screen === "record" && incident && (
          <div className="p-6 flex-1 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <button
                  onClick={() => setScreen("guidance")}
                  className="flex items-center gap-1 text-xs font-medium text-neutral-600 hover:text-neutral-900"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>{t.stepsBtn}</span>
                </button>
                <h2 className="font-semibold text-sm text-neutral-900">
                  {t.recordTitle}
                </h2>
                <button
                  onClick={() => {
                    setIncident(null);
                    setScreen("home");
                  }}
                  className="text-xs text-neutral-500 hover:text-neutral-800"
                >
                  {t.homeBtn}
                </button>
              </div>

              <div className="my-5 space-y-2.5">
                {incident.timeline_events && incident.timeline_events.length > 0 ? (
                  incident.timeline_events.map((evt, idx) => (
                    <div
                      key={idx}
                      className="p-3 rounded-xl border border-neutral-200/80 bg-[#FAF9F6] flex items-start gap-2.5"
                    >
                      <span className="font-medium text-[11px] text-neutral-400 whitespace-nowrap mt-0.5">
                        {evt.timestamp_formatted}
                      </span>
                      <span className="text-xs text-neutral-800 leading-snug">
                        {getTimelineDescription(evt)}
                      </span>
                    </div>
                  ))
                ) : (
                  <div className="p-4 rounded-xl border border-neutral-200 text-xs text-neutral-500 text-center">
                    No timeline events recorded yet.
                  </div>
                )}
              </div>

              {incident.photos && incident.photos.length > 0 && (
                <div className="mb-4">
                  <span className="text-xs font-medium text-neutral-500 block mb-1.5">
                    Attached Photos
                  </span>
                  <div className="flex gap-2 overflow-x-auto pb-1">
                    {incident.photos.map((_, i) => (
                      <div
                        key={i}
                        className="w-16 h-16 rounded-xl border border-neutral-200 bg-neutral-100 flex items-center justify-center shrink-0 text-[11px] text-neutral-600 font-medium"
                      >
                        Photo {i + 1}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="space-y-2.5 pt-4">
              <div className="grid grid-cols-2 gap-2">
                <input
                  type="file"
                  accept="image/*"
                  ref={fileInputRef}
                  className="hidden"
                  onChange={handlePhotoUpload}
                />
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-medium flex items-center justify-center gap-1.5 transition-colors"
                >
                  <Camera className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.addPhoto}</span>
                </button>

                <button
                  onClick={() => setShowEditFactsModal(true)}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-medium flex items-center justify-center gap-1.5 transition-colors"
                >
                  <Edit2 className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.edit}</span>
                </button>
              </div>

              <button
                onClick={handleCreateDraft}
                className="w-full py-3 px-4 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-900 font-semibold text-xs flex items-center justify-center gap-1.5 transition-colors"
              >
                <FileText className="w-3.5 h-3.5 text-neutral-600" />
                <span>{t.createDraft}</span>
              </button>

              <button
                onClick={handleDeleteRecord}
                className="w-full py-2.5 px-4 rounded-xl border border-red-200 bg-white hover:bg-red-50 text-red-600 font-medium text-xs text-center transition-colors"
              >
                {t.deleteRecord}
              </button>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL: ALTERNATIVE HELP                                        */}
        {/* ============================================================== */}
        {showStuckModal && incident && (
          <div className="absolute inset-0 bg-neutral-950/45 flex items-end sm:items-center justify-center p-4 z-40">
            <div className="bg-white rounded-3xl p-5 w-full max-w-sm shadow-xl space-y-4">
              <div className="flex items-center justify-between pb-2 border-b border-neutral-100">
                <span className="font-semibold text-sm text-neutral-900 flex items-center gap-1.5">
                  <HelpCircle className="w-4 h-4 text-amber-600" />
                  <span>{t.stuckTitle}</span>
                </span>
                <button
                  onClick={() => setShowStuckModal(false)}
                  className="p-1 rounded-full text-neutral-400 hover:text-neutral-700"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="space-y-2 text-xs text-neutral-700">
                <p className="font-medium text-neutral-900">{t.stuckPrompt}</p>
                <p className="p-3 rounded-2xl bg-amber-50 border border-amber-200 text-amber-950 leading-relaxed">
                  {getStepStuckAlternative(incident.current_step_data)}
                </p>
              </div>

              <div className="flex items-center gap-2 pt-1">
                <button
                  onClick={() => setShowStuckModal(false)}
                  className="flex-1 py-2.5 rounded-xl bg-neutral-900 text-white text-xs font-semibold"
                >
                  {t.understood}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL: COMPLAINT DRAFT VIEWER                                  */}
        {/* ============================================================== */}
        {showDraftModal && draftData && (
          <div className="absolute inset-0 bg-neutral-950/45 flex items-center justify-center p-4 z-40">
            <div className="bg-white rounded-3xl p-5 w-full max-w-sm shadow-xl flex flex-col max-h-[85vh]">
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <span className="font-semibold text-xs text-neutral-900 truncate">
                  {draftData.title}
                </span>
                <button
                  onClick={() => setShowDraftModal(false)}
                  className="p-1 rounded-full text-neutral-400 hover:text-neutral-700 shrink-0"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="flex-1 overflow-y-auto my-3 text-xs text-neutral-700 font-mono bg-neutral-50 p-3 rounded-xl border border-neutral-200 whitespace-pre-wrap leading-relaxed select-text">
                {draftData.body}
              </div>

              <div className="pt-2 border-t border-neutral-100 flex items-center gap-2">
                <button
                  onClick={() => {
                    navigator.clipboard.writeText(draftData.body);
                  }}
                  className="flex-1 py-2.5 rounded-xl bg-neutral-900 text-white text-xs font-semibold hover:bg-neutral-800"
                >
                  Copy Text
                </button>
                <button
                  onClick={() => setShowDraftModal(false)}
                  className="py-2.5 px-4 rounded-xl border border-neutral-200 text-neutral-700 text-xs font-medium"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* MODAL: EDIT FACTS                                              */}
        {/* ============================================================== */}
        {showEditFactsModal && incident && (
          <div className="absolute inset-0 bg-neutral-950/45 flex items-center justify-center p-4 z-40">
            <div className="bg-white rounded-3xl p-5 w-full max-w-sm shadow-xl space-y-4">
              <div className="flex items-center justify-between pb-2 border-b border-neutral-100">
                <span className="font-semibold text-sm text-neutral-900">
                  Edit Incident Details
                </span>
                <button
                  onClick={() => setShowEditFactsModal(false)}
                  className="p-1 rounded-full text-neutral-400 hover:text-neutral-700"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="text-xs text-neutral-600">
                <label className="block font-medium mb-1">
                  Add or correct any recorded statement:
                </label>
                <textarea
                  rows={3}
                  value={editFactText}
                  onChange={(e) => setEditFactText(e.target.value)}
                  placeholder="Exact time, vehicle number, bank name..."
                  className="w-full text-xs p-2.5 rounded-xl border border-neutral-300 bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
              </div>

              <div className="flex items-center gap-2 pt-1">
                <button
                  onClick={async () => {
                    if (!editFactText.trim()) return;
                    await fetch(`/api/v1/incidents/${incident.incident_id}/facts`, {
                      method: "PATCH",
                      headers: { "Content-Type": "application/json" },
                      body: JSON.stringify({
                        facts: { user_correction: editFactText.trim() },
                      }),
                    });
                    setEditFactText("");
                    setShowEditFactsModal(false);
                    fetchIncident(incident.incident_id);
                  }}
                  className="flex-1 py-2.5 rounded-xl bg-neutral-900 text-white text-xs font-semibold"
                >
                  Save Corrections
                </button>
                <button
                  onClick={() => setShowEditFactsModal(false)}
                  className="py-2.5 px-4 rounded-xl border border-neutral-200 text-neutral-700 text-xs font-medium"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
