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
  ShieldAlert,
  Smartphone,
  CreditCard,
  LifeBuoy,
  Sparkles,
  MessageCircle,
  CheckCircle2
} from "lucide-react";
import {
  GuidanceResponse,
  EmergencyCallBriefing,
  DocumentDraft,
  TimelineEvent,
  PlaybookStep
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
}

const TRANSLATIONS: Record<LangKey, TranslationBundle> = {
  hinglish: {
    name: "Hinglish",
    badge: "Hinglish",
    speechCode: "hi-IN",
    greetingGreeting: "Namaste! Main NIRNAY hoon.",
    greetingComfort: "Ghabraiye mat, main aapke saath hoon. Bas bataiye kya hua hai...",
    homeTitle: "Kya hua? Boliye, main sun raha hoon",
    homeSubtitle: "Mic dabakar boliye, app khud samajh lega",
    listeningText: "Sun raha hoon... Boliye",
    processingText: "Samajh raha hoon, bas ek second...",
    orType: "ya yahan type karke batayein",
    cardsTitle: "Ya inme se kisi par tap karein:",
    accidentTitle: "Road Accident",
    accidentDesc: "Ambulance, 112 police aur Good Samaritan safety",
    phoneTitle: "Phone Chori ya Gum",
    phoneDesc: "SIM block, UPI freeze aur CEIR IMEI block",
    upiTitle: "Bank / UPI Fraud",
    upiDesc: "RBI Zero Liability, 1930 helpline aur chargeback",
    otherTitle: "Kuchh Aur Madad",
    otherDesc: "Situation batayein, sahi kadam jaanein",
    clarifyTitle: "Situation Samajhna (Triage)",
    clarifySubtitle: "Sahi aur turant madad ke liye kripya yeh confirm karein:",
    clarifyVoiceHint: "Mic dabakar boliye ya neeche diye option par tap karein",
    doneNext: "Ho gaya, agla kadam",
    repeat: "Dobara sunein",
    cantDoThis: "Yeh mujhse nahi ho raha",
    askDetails: "🎤 Aur jankari batayein",
    viewRecord: "Aapka record dekhein",
    recordTitle: "Aapka Incident Record",
    addPhoto: "Photo jodein",
    edit: "Badlein",
    createDraft: "Official complaint draft banayein",
    deleteRecord: "Record delete karein",
    stuckTitle: "Vaikalpik Sahayata",
    stuckPrompt: "Agar aap yeh step poora nahi kar pa rahe hain:",
    understood: "Samajh gaya",
    stepWord: "Step",
    ofWord: "of",
    incidentAccident: "Road Accident",
    incidentPhone: "Phone Stolen",
    incidentUpi: "UPI Fraud",
    incidentOther: "Emergency Guidance"
  },
  hi: {
    name: "हिन्दी",
    badge: "हिंदी",
    speechCode: "hi-IN",
    greetingGreeting: "नमस्ते! मैं निर्णय हूँ।",
    greetingComfort: "घबराइए मत, मैं आपके साथ हूँ। बस बताइए क्या हुआ है...",
    homeTitle: "क्या हुआ? बोलिए, मैं सुन रहा हूँ",
    homeSubtitle: "माइक दबाकर बोलिए, ऐप खुद समझ लेगा",
    listeningText: "सुन रहा हूँ... बोलिए",
    processingText: "समझ रहा हूँ, बस एक क्षण...",
    orType: "या यहाँ लिखकर बताएं",
    cardsTitle: "या इनमें से किसी पर टैप करें:",
    accidentTitle: "सड़क दुर्घटना / हादसा",
    accidentDesc: "एम्बुलेंस, 112 पुलिस एवं गुड सेमेरिटन सुरक्षा",
    phoneTitle: "फोन चोरी या गुम हुआ",
    phoneDesc: "सिम बंद, UPI फ्रीज एवं CEIR पोर्टल पर ब्लॉक",
    upiTitle: "ऑनलाइन / बैंक फ्रॉड",
    upiDesc: "RBI शून्य देनदारी, 1930 हेल्पलाइन और रिफंड",
    otherTitle: "अन्य आपातकाल / समस्या",
    otherDesc: "समस्या बताएं, सही कदम तुरंत जानें",
    clarifyTitle: "स्थिति स्पष्ट करें (जाँच)",
    clarifySubtitle: "सटीक और तुरंत मार्गदर्शन के लिए कृपया पुष्टि करें:",
    clarifyVoiceHint: "बोलकर बताएं या नीचे दिए विकल्प पर टैप करें",
    doneNext: "हो गया, अगला कदम",
    repeat: "दोबारा सुनें",
    cantDoThis: "यह मुझसे नहीं हो रहा",
    askDetails: "🎤 और जानकारी बताएं",
    viewRecord: "अपना रिकॉर्ड देखें",
    recordTitle: "आपका घटना रिकॉर्ड",
    addPhoto: "तस्वीर जोड़ें",
    edit: "संपादित करें",
    createDraft: "औपचारिक शिकायत पत्र तैयार करें",
    deleteRecord: "रिकॉर्ड हटाएं",
    stuckTitle: "वैकल्पिक सहायता",
    stuckPrompt: "यदि आप यह चरण पूरा नहीं कर पा रहे हैं:",
    understood: "समझ गया",
    stepWord: "चरण",
    ofWord: "का",
    incidentAccident: "सड़क दुर्घटना",
    incidentPhone: "फोन चोरी",
    incidentUpi: "वित्तीय धोखाधड़ी",
    incidentOther: "आपातकाल"
  },
  en: {
    name: "English",
    badge: "EN",
    speechCode: "en-IN",
    greetingGreeting: "Hello! I am NIRNAY.",
    greetingComfort: "Take a deep breath, I'm right here with you. Tell me what happened...",
    homeTitle: "What happened? Speak, I am listening",
    homeSubtitle: "Tap mic and speak, no typing required",
    listeningText: "Listening... speak freely",
    processingText: "Understanding your situation...",
    orType: "or type your situation here",
    cardsTitle: "Or tap what matches your situation:",
    accidentTitle: "Road Accident",
    accidentDesc: "Ambulance, 112 dispatch & Good Samaritan law",
    phoneTitle: "Lost or Stolen Phone",
    phoneDesc: "Deactivate SIM, freeze UPI & block CEIR IMEI",
    upiTitle: "UPI / Banking Fraud",
    upiDesc: "RBI Zero Liability, 1930 helpline & chargeback",
    otherTitle: "Other Emergency",
    otherDesc: "Describe situation for instant verified guidance",
    clarifyTitle: "Clarify Situation (Triage)",
    clarifySubtitle: "To guide you accurately, please confirm this key detail:",
    clarifyVoiceHint: "Speak naturally or tap an answer chip below",
    doneNext: "Done, next step",
    repeat: "Listen again",
    cantDoThis: "I can't do this",
    askDetails: "🎤 Add more details",
    viewRecord: "View your incident record",
    recordTitle: "Your Incident Record",
    addPhoto: "Add photo",
    edit: "Edit",
    createDraft: "Generate official complaint draft",
    deleteRecord: "Delete record",
    stuckTitle: "Alternative Assistance",
    stuckPrompt: "If you cannot complete this step right now:",
    understood: "Understood",
    stepWord: "Step",
    ofWord: "of",
    incidentAccident: "Road Accident",
    incidentPhone: "Phone Stolen",
    incidentUpi: "UPI Fraud",
    incidentOther: "Emergency Guidance"
  },
  mr: {
    name: "मराठी",
    badge: "मराठी",
    speechCode: "mr-IN",
    greetingGreeting: "नमस्कार! मी निर्णय आहे.",
    greetingComfort: "काळजी करू नका, मी सोबत आहे. नक्की काय घडलंय ते सांगा...",
    homeTitle: "काय झाले? बोला, मी ऐकत आहे",
    homeSubtitle: "माइक दाबा आणि बोला, ऐप स्वतः समजेल",
    listeningText: "ऐकत आहे... बोला",
    processingText: "समजून घेत आहे, एक क्षण...",
    orType: "किंवा येथे लिहून सांगा",
    cardsTitle: "किंवा यापैकी एकावर टॅप करा:",
    accidentTitle: "रस्ता अपघात / मदत",
    accidentDesc: "रुग्णवाहिका, 112 पोलिस आणि कायदेशीर संरक्षण",
    phoneTitle: "फोन चोरी किंवा गहाळ",
    phoneDesc: "सिम ब्लॉक, UPI सुरक्षितता आणि CEIR ब्लॉक",
    upiTitle: "बँक / UPI फसवणूक",
    upiDesc: "RBI नियम, 1930 हेल्पलाइन आणि तक्रार",
    otherTitle: "इतर अडचण / समस्या",
    otherDesc: "परिस्थिती सांगा, योग्य मार्ग समजून घ्या",
    clarifyTitle: "परिस्थिती स्पष्ट करा (तपासणी)",
    clarifySubtitle: "योग्य आणि तात्काळ मार्गदर्शनासाठी कृपया खात्री करा:",
    clarifyVoiceHint: "बोला किंवा खालील पर्यायावर टॅप करा",
    doneNext: "झाले, पुढचे पाऊल",
    repeat: "पुन्हा ऐका",
    cantDoThis: "हे मला जमत नाहीये",
    askDetails: "🎤 अधिक माहिती सांगा",
    viewRecord: "तुमची नोंद पहा",
    recordTitle: "तुमची घटना नोंद",
    addPhoto: "फोटो जोडा",
    edit: "बदला",
    createDraft: "अधिकृत तक्रार पत्र तयार करा",
    deleteRecord: "नोंद हटवा",
    stuckTitle: "पर्यायी मदत",
    stuckPrompt: "जर तुम्ही हे पाऊल पूर्ण करू शकत नसाल:",
    understood: "समजले",
    stepWord: "पाऊल",
    ofWord: "पैकी",
    incidentAccident: "रस्ता अपघात",
    incidentPhone: "फोन चोरी",
    incidentUpi: "बँक फसवणूक",
    incidentOther: "आणीबाणी मदत"
  },
  bn: {
    name: "বাংলা",
    badge: "বাংলা",
    speechCode: "bn-IN",
    greetingGreeting: "নমস্কার! আমি নির্ণয়।",
    greetingComfort: "ভয় পাবেন না, আমি আপনার পাশে আছি। কী হয়েছে বলুন...",
    homeTitle: "কী হয়েছে? বলুন, আমি শুনছি",
    homeSubtitle: "মাইক চেপে কথা বলুন, অ্যাপ বুঝে নেবে",
    listeningText: "শুনছি... বলুন",
    processingText: "বুঝে নিচ্ছি, এক মুহূর্ত...",
    orType: "অথবা এখানে লিখে জানান",
    cardsTitle: "অথবা এর মধ্যে একটিতে স্পর্শ করুন:",
    accidentTitle: "সড়ক দুর্ঘটনা",
    accidentDesc: "অ্যাম্বুলেন্স, 112 পুলিশ ও আইনি সুরক্ষা",
    phoneTitle: "ফোন চুরি বা হারিয়েছে",
    phoneDesc: "সিম বন্ধ, UPI সুরক্ষা ও CEIR আইএমইআই লক",
    upiTitle: "ব্যাংক বা UPI জালিয়াতি",
    upiDesc: "আরবিআই সুরক্ষা, 1930 হেল্পলাইন ও রিফান্ড",
    otherTitle: "অন্যান্য জরুরি অবস্থা",
    otherDesc: "পরিস্থিতি বলুন, সঠিক পদক্ষেপ জানুন",
    clarifyTitle: "পরিস্থিতি স্পষ্ট করুন (তদন্ত)",
    clarifySubtitle: "সঠিক ও দ্রুত নির্দেশনার জন্য অনুগ্রহ করে নিশ্চিত করুন:",
    clarifyVoiceHint: "কথা বলুন অথবা নিচের বিকল্পে স্পর্শ করুন",
    doneNext: "হয়ে গেছে, পরবর্তী পদক্ষেপ",
    repeat: "আবার শুনুন",
    cantDoThis: "আমি এটা করতে পারছি না",
    askDetails: "🎤 আরও তথ্য বলুন",
    viewRecord: "আপনার রেকর্ড দেখুন",
    recordTitle: "আপনার ঘটনার রেকর্ড",
    addPhoto: "ছবি যুক্ত করুন",
    edit: "সম্পাদনা",
    createDraft: "অফিসিয়াল অভিযোগ তৈরি করুন",
    deleteRecord: "রেকর্ড মুছুন",
    stuckTitle: "বিকল্প সহায়তা",
    stuckPrompt: "আপনি যদি এই পদক্ষেপটি করতে না পারেন:",
    understood: "বুঝেছি",
    stepWord: "পদক্ষেপ",
    ofWord: "এর",
    incidentAccident: "সড়ক দুর্ঘটনা",
    incidentPhone: "ফোন চুরি",
    incidentUpi: "আর্থিক জালিয়াতি",
    incidentOther: "জরুরি নির্দেশিকা"
  },
  ta: {
    name: "தமிழ்",
    badge: "தமிழ்",
    speechCode: "ta-IN",
    greetingGreeting: "வணக்கம்! நான் நிர்ணய்.",
    greetingComfort: "பயப்பட வேண்டாம், நான் உங்களுடன் இருக்கிறேன். என்ன நடந்தது என்று கூறுங்கள்...",
    homeTitle: "என்ன நடந்தது? சொல்லுங்கள், நான் கேட்கிறேன்",
    homeSubtitle: "மைக் அழுத்தி பேசுங்கள், ஆப் தானாக புரிந்து கொள்ளும்",
    listeningText: "கேட்கிறேன்... பேசுங்கள்",
    processingText: "புரிந்து கொள்கிறேன், ஒரு வினாடி...",
    orType: "அல்லது இங்கே தட்டச்சு செய்யவும்",
    cardsTitle: "அல்லது இவற்றில் ஒன்றைத் தொடவும்:",
    accidentTitle: "சாலை விபத்து",
    accidentDesc: "ஆம்புலன்ஸ், 112 போலீஸ் மற்றும் பாதுகாப்பு",
    phoneTitle: "போன் திருடு அல்லது தொலைந்தது",
    phoneDesc: "சிம் முடக்கம், UPI பாதுகாப்பு மற்றும் CEIR",
    upiTitle: "வங்கி / UPI மோசடி",
    upiDesc: "RBI சட்டம், 1930 உதவி எண் மற்றும் பணம் மீட்பு",
    otherTitle: "வேறு அவசர உதவி",
    otherDesc: "நிலையைக் கூறி வழிகாட்டுதலைப் பெறுங்கள்",
    clarifyTitle: "நிலையை தெளிவுபடுத்துங்கள் (விசாரணை)",
    clarifySubtitle: "துல்லியமான வழிகாட்டுதலுக்கு தயவுசெய்து உறுதிப்படுத்தவும்:",
    clarifyVoiceHint: "பேசுங்கள் அல்லது கீழே உள்ள விருப்பத்தைத் தொடவும்",
    doneNext: "முடிந்தது, அடுத்த படி",
    repeat: "மீண்டும் கேளுங்கள்",
    cantDoThis: "என்னால் இதை செய்ய முடியவில்லை",
    askDetails: "🎤 கூடுதல் விவரம் கூறவும்",
    viewRecord: "உங்கள் பதிவைக் காண்க",
    recordTitle: "உங்கள் பதிவு விவரம்",
    addPhoto: "படம் சேர்க்கவும்",
    edit: "திருத்தவும்",
    createDraft: "புகார் வரைவு தயாரிக்கவும்",
    deleteRecord: "பதிவை நீக்கு",
    stuckTitle: "மாற்று உதவி",
    stuckPrompt: "இந்த படியை உங்களால் முடிக்க முடியாவிட்டால்:",
    understood: "புரிந்தது",
    stepWord: "படி",
    ofWord: "இல்",
    incidentAccident: "சாலை விபத்து",
    incidentPhone: "போன் திருடு",
    incidentUpi: "வங்கி மோசடி",
    incidentOther: "அவசர உதவி"
  }
};

export default function Home() {
  const [screen, setScreen] = useState<"home" | "clarify" | "guidance" | "record">("home");
  const [lang, setLang] = useState<LangKey>("hinglish");
  const [showLangMenu, setShowLangMenu] = useState<boolean>(false);

  const [incident, setIncident] = useState<GuidanceResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  // Home inputs & live voice recognition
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

  // Auto-submit silence detector ref
  const silenceTimerRef = useRef<NodeJS.Timeout | null>(null);
  const currentTranscriptRef = useRef<string>("");

  const t = TRANSLATIONS[lang] || TRANSLATIONS.hinglish;

  // Load language preference from localStorage once on mount
  useEffect(() => {
    if (typeof window !== "undefined") {
      const savedLang = localStorage.getItem("nirnay_lang") as LangKey;
      if (savedLang && TRANSLATIONS[savedLang]) {
        setLang(savedLang);
      }
    }
  }, []);

  const changeLanguage = (newLang: LangKey) => {
    setLang(newLang);
    setShowLangMenu(false);
    if (typeof window !== "undefined") {
      localStorage.setItem("nirnay_lang", newLang);
    }
  };

  // Web Speech Recognition Setup with Auto-Silence Trigger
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
          const spoken = transcript.trim();
          if (spoken) {
            setInputText(spoken);
            currentTranscriptRef.current = spoken;

            if (silenceTimerRef.current) clearTimeout(silenceTimerRef.current);

            // Auto-submit after 1.3s pause
            silenceTimerRef.current = setTimeout(() => {
              try {
                recog.stop();
              } catch (_) {}
              setIsListening(false);
              triggerAutoSubmission(spoken);
            }, 1300);
          }
        };

        recog.onend = () => {
          setIsListening(false);
          if (currentTranscriptRef.current.trim() && !isLoading) {
            triggerAutoSubmission(currentTranscriptRef.current.trim());
          }
        };

        recog.onerror = () => {
          setIsListening(false);
        };

        setSpeechRecognition(recog);
      }
    }
  }, [lang, t.speechCode]);

  // Exact localized speech engine matching language
  const speak = (textToSpeak: string) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window) || !textToSpeak) return;
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(textToSpeak);
    utterance.lang = t.speechCode;
    utterance.rate = 0.90;
    utterance.pitch = 1.0;

    const voices = window.speechSynthesis.getVoices();
    if (voices && voices.length > 0) {
      const langPrefix = t.speechCode.split("-")[0];
      const match =
        voices.find((v) => v.lang.toLowerCase() === t.speechCode.toLowerCase()) ||
        voices.find((v) => v.lang.toLowerCase().startsWith(langPrefix)) ||
        voices.find((v) => v.name.toLowerCase().includes(langPrefix)) ||
        voices.find((v) => v.lang.includes("hi-IN") || v.lang.includes("en-IN"));
      if (match) utterance.voice = match;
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

  // Helper to extract localized question for clarification
  const getClarifyQuestion = (inc: GuidanceResponse | null) => {
    if (!inc) return t.clarifySubtitle;
    if (lang === "mr") return inc.question_mr || inc.question_hi || inc.question || t.clarifySubtitle;
    if (lang === "hi") return inc.question_hi || inc.question || t.clarifySubtitle;
    if (lang === "hinglish") return inc.question_hinglish || inc.question_hi || inc.question || t.clarifySubtitle;
    if (lang === "bn") return inc.question_bn || inc.question_hi || inc.question || t.clarifySubtitle;
    if (lang === "ta") return inc.question_ta || inc.question || t.clarifySubtitle;
    return inc.question || t.clarifySubtitle;
  };

  // Helper to extract localized text from PlaybookStep respecting current UI display language
  const getStepText = (step: PlaybookStep | undefined, fallback: string) => {
    if (lang === "mr") {
      if (step?.instruction_mr) return step.instruction_mr;
      if (incident?.message_mr) return incident.message_mr;
      if (step?.instruction_hi) return step.instruction_hi;
      return step?.instruction || incident?.message || fallback;
    }
    if (lang === "hi") {
      if (step?.instruction_hi) return step.instruction_hi;
      if (incident?.message_hi) return incident.message_hi;
      return step?.instruction || incident?.message || fallback;
    }
    if (lang === "hinglish") {
      if (step?.instruction_hinglish) return step.instruction_hinglish;
      if (incident?.message_hinglish) return incident.message_hinglish;
      if (step?.instruction_hi) return step.instruction_hi;
      return step?.instruction || incident?.message || fallback;
    }
    if (lang === "bn") {
      if (step?.instruction_bn) return step.instruction_bn;
      if (incident?.message_bn) return incident.message_bn;
      if (step?.instruction_hi) return step.instruction_hi;
      return step?.instruction || incident?.message || fallback;
    }
    if (lang === "ta") {
      if (step?.instruction_ta) return step.instruction_ta;
      if (incident?.message_ta) return incident.message_ta;
      return step?.instruction || incident?.message || fallback;
    }
    return step?.instruction || incident?.message || fallback;
  };

  const getStepTitle = (step: PlaybookStep | undefined, fallback: string) => {
    if (lang === "mr") return step?.title_mr || step?.title_hi || step?.title || fallback;
    if (lang === "hi") return step?.title_hi || step?.title || fallback;
    if (lang === "hinglish") return step?.title_hinglish || step?.title_hi || step?.title || fallback;
    if (lang === "bn") return step?.title_bn || step?.title_hi || step?.title || fallback;
    if (lang === "ta") return step?.title_ta || step?.title || fallback;
    return step?.title || fallback;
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

  // Start Incident — Handles auto clarification
  const triggerAutoSubmission = (phrase: string) => {
    if (!phrase || !phrase.trim() || isLoading) return;
    currentTranscriptRef.current = "";

    if (screen === "clarify") {
      handleAnswerClarification(phrase.trim());
    } else {
      handleStartIncident(phrase.trim());
    }
  };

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

      // If clarifying triage question needed, show clarify screen
      if (data.clarification_needed) {
        setScreen("clarify");
        const questionToRead = getClarifyQuestion(data);
        setTimeout(() => speak(questionToRead), 200);
      } else {
        setScreen("guidance");
        const textToRead = getStepText(data.current_step_data, data.message);
        setTimeout(() => speak(textToRead), 200);
      }
    } catch (err) {
      alert("Network error connecting to NIRNAY backend.");
    } finally {
      setIsLoading(false);
    }
  };

  // Handle Clarification Answer (Voice or Chip Click)
  const handleAnswerClarification = async (answer: string) => {
    if (!incident || !answer.trim()) return;
    setIsLoading(true);
    stopSpeaking();
    try {
      const res = await fetch(`/api/v1/incidents/${incident.incident_id}/clarify`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answer: answer.trim() }),
      });

      if (!res.ok) {
        alert("Failed to confirm answer.");
        return;
      }

      const data: GuidanceResponse = await res.json();
      setIncident(data);
      setScreen("guidance");

      const textToRead = getStepText(data.current_step_data, data.message);
      setTimeout(() => speak(textToRead), 200);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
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
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ confirmed_step: incident.current_step }),
      });

      if (!res.ok) {
        alert("Could not advance to next step.");
        return;
      }

      const data: GuidanceResponse = await res.json();
      setIncident(data);

      if (data.current_step > data.total_steps) {
        setScreen("record");
      } else {
        const nextText = getStepText(data.current_step_data, data.message);
        setTimeout(() => speak(nextText), 200);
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
      const draftType = incident.incident_type === "lost_phone" ? "police_report" : "bank_dispute";
      const res = await fetch(
        `/api/v1/incidents/${incident.incident_id}/draft/${draftType}`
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
        triggerAutoSubmission(inputText.trim());
      }
    } else {
      setInputText("");
      currentTranscriptRef.current = "";
      try {
        speechRecognition.start();
        setIsListening(true);
      } catch (e) {
        console.error(e);
      }
    }
  };

  // Incident specific Top Call Action on Guidance Screen
  const getTopCallAction = () => {
    if (!incident) return null;

    if (incident.incident_type === "road_accident") {
      return { label: "Call 112", tel: "112", bg: "bg-red-50 text-red-600 border border-red-200" };
    }
    if (incident.incident_type === "financial_fraud") {
      if (incident.current_step === 2) {
        return { label: "Call 1930", tel: "1930", bg: "bg-blue-50 text-blue-700 border border-blue-200" };
      }
      return { label: "Call Bank", tel: "", bg: "bg-amber-50 text-amber-800 border border-amber-200" };
    }
    if (incident.incident_type === "lost_phone") {
      return { label: "Call Operator (198)", tel: "198", bg: "bg-purple-50 text-purple-800 border border-purple-200" };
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
      default:
        return t.incidentOther;
    }
  };

  // Extract localized clarification options
  const getClarificationOptions = () => {
    if (!incident) return [];
    if (incident.clarification_options_localized && incident.clarification_options_localized[lang]) {
      return incident.clarification_options_localized[lang];
    }
    return incident.clarification_options || [];
  };

  return (
    <div className="min-h-screen bg-[#F0EFEB] md:py-6 flex justify-center items-start text-neutral-900 font-sans selection:bg-blue-100">
      {/* Mobile Frame Container */}
      <div className="w-full max-w-[420px] min-h-screen md:min-h-[790px] bg-white md:rounded-3xl shadow-xl border border-neutral-200/90 flex flex-col justify-between overflow-hidden relative">

        {/* ============================================================== */}
        {/* SCREEN 1: HOME (Emotional, Reassuring, Visual Media Cards)    */}
        {/* ============================================================== */}
        {screen === "home" && (
          <div className="p-5 flex-1 flex flex-col justify-between">
            {/* Top Bar: NIRNAY brand + AI Active status + Language Pill */}
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <div className="flex items-center gap-2">
                  <div className="w-7 h-7 rounded-lg bg-blue-600 flex items-center justify-center text-white font-black text-xs shadow-sm">
                    N
                  </div>
                  <div>
                    <span className="font-extrabold text-sm tracking-tight text-neutral-900 block leading-none">
                      NIRNAY
                    </span>
                    <span className="text-[10px] text-emerald-600 font-medium flex items-center gap-1 mt-0.5">
                      <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
                      Voice AI Ready
                    </span>
                  </div>
                </div>

                {/* 6-Language Selector Dropdown (Hinglish, Hindi, English, Marathi, Bengali, Tamil) */}
                <div className="relative">
                  <button
                    onClick={() => setShowLangMenu(!showLangMenu)}
                    className="text-xs px-2.5 py-1.5 rounded-xl border border-neutral-200 font-bold text-neutral-800 hover:bg-neutral-50 flex items-center gap-1.5 shadow-2xs transition-colors"
                  >
                    <Globe className="w-3.5 h-3.5 text-blue-600" />
                    <span>{t.badge}</span>
                  </button>

                  {showLangMenu && (
                    <div className="absolute right-0 top-9 bg-white border border-neutral-200 rounded-2xl shadow-xl p-1.5 z-40 w-36 space-y-1 animate-in fade-in zoom-in-95">
                      {(Object.keys(TRANSLATIONS) as LangKey[]).map((k) => (
                        <button
                          key={k}
                          onClick={() => changeLanguage(k)}
                          className={`w-full text-left px-3 py-2 text-xs rounded-xl font-medium transition-colors flex items-center justify-between ${
                            lang === k
                              ? "bg-blue-50 text-blue-700 font-bold"
                              : "text-neutral-700 hover:bg-neutral-100"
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

              {/* Welcoming empathetic tone banner */}
              <div className="mt-3 p-3 rounded-2xl bg-blue-50/70 border border-blue-100/80 flex items-start gap-2.5">
                <Sparkles className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
                <div className="text-xs text-blue-950 leading-relaxed">
                  <p className="font-bold text-blue-900">{t.greetingGreeting}</p>
                  <p className="text-blue-800/90 text-[11px] mt-0.5">{t.greetingComfort}</p>
                </div>
              </div>
            </div>

            {/* Central Hero: Emotional Voice Mic & Real-time Auto Speech */}
            <div className="flex flex-col items-center justify-center my-4 text-center">
              <h1 className="text-xl md:text-2xl font-black text-neutral-900 mb-2 leading-tight px-2">
                {t.homeTitle}
              </h1>

              <p className="text-xs text-neutral-500 mb-5 font-medium px-4">
                {isListening ? t.listeningText : t.homeSubtitle}
              </p>

              {/* Huge Circular Blue Voice Mic with Audio Waves */}
              <div className="relative flex items-center justify-center">
                {isListening && (
                  <>
                    <div className="absolute w-32 h-32 rounded-full bg-blue-400/20 animate-ping pointer-events-none"></div>
                    <div className="absolute w-28 h-28 rounded-full bg-blue-500/30 animate-pulse pointer-events-none"></div>
                  </>
                )}

                <button
                  onClick={toggleListening}
                  className={`w-24 h-24 rounded-full flex items-center justify-center shadow-xl transition-all duration-300 active:scale-95 z-10 ${
                    isListening
                      ? "bg-red-500 text-white shadow-red-200 ring-8 ring-red-100"
                      : "bg-[#2563EB] hover:bg-[#1D4ED8] text-white shadow-blue-200 hover:shadow-2xl"
                  }`}
                  title="Tap to speak"
                >
                  {isListening ? (
                    <MicOff className="w-10 h-10 animate-bounce" />
                  ) : (
                    <Mic className="w-10 h-10" />
                  )}
                </button>
              </div>

              {/* Real-time transcribed text with auto-submit prompt */}
              {(isListening || inputText) && (
                <div className="w-full mt-4 p-3 rounded-2xl bg-neutral-50 border border-neutral-200 text-left animate-in fade-in">
                  <div className="flex items-center justify-between text-[11px] text-neutral-500 font-medium mb-1">
                    <span className="flex items-center gap-1.5 text-blue-600 font-semibold">
                      <span className="w-2 h-2 rounded-full bg-blue-600 animate-ping"></span>
                      {isListening ? t.listeningText : t.processingText}
                    </span>
                    <span className="text-[10px] text-neutral-400">Auto-proceeds on silence</span>
                  </div>
                  <p className="text-xs font-semibold text-neutral-900 leading-relaxed min-h-[20px]">
                    {inputText || "..."}
                  </p>
                </div>
              )}

              {/* Fallback Type Option */}
              {showTypeInput && !isListening && (
                <div className="w-full mt-3 flex items-center gap-2 animate-in fade-in">
                  <input
                    type="text"
                    value={inputText}
                    onChange={(e) => setInputText(e.target.value)}
                    placeholder={t.orType}
                    className="w-full text-xs p-2.5 rounded-xl border border-neutral-300 bg-white text-neutral-900 focus:outline-none focus:ring-2 focus:ring-blue-500 shadow-2xs"
                    onKeyDown={(e) => {
                      if (e.key === "Enter") handleStartIncident(inputText);
                    }}
                    autoFocus
                  />
                  <button
                    onClick={() => handleStartIncident(inputText)}
                    disabled={isLoading || !inputText.trim()}
                    className="px-3 py-2.5 rounded-xl bg-blue-600 text-white text-xs font-bold hover:bg-blue-700 disabled:opacity-40 shrink-0"
                  >
                    Go
                  </button>
                </div>
              )}

              {!showTypeInput && !inputText && !isListening && (
                <button
                  onClick={() => setShowTypeInput(true)}
                  className="text-[11px] text-neutral-400 hover:text-neutral-700 underline mt-3 font-medium transition-colors"
                >
                  {t.orType}
                </button>
              )}
            </div>

            {/* Visual Media Cards */}
            <div>
              <p className="text-[11px] font-bold text-neutral-400 uppercase tracking-wider mb-2 text-center">
                {t.cardsTitle}
              </p>

              <div className="grid grid-cols-2 gap-2.5">
                {/* 1. Road Accident Card */}
                <button
                  onClick={() =>
                    handleStartIncident(
                      lang === "en"
                        ? "Road accident emergency"
                        : lang === "mr"
                        ? "रस्त्यावर अपघात झाला आहे, तातडीने मदत हवी आहे"
                        : "सड़क पर एक्सीडेंट हो गया है, तुरंत मदद चाहिए"
                    )
                  }
                  className="p-3 rounded-2xl border border-red-100 bg-gradient-to-br from-red-50/60 to-white hover:border-red-300 text-left transition-all hover:shadow-md group flex flex-col justify-between"
                >
                  <div>
                    <div className="w-8 h-8 rounded-xl bg-red-100 text-red-600 flex items-center justify-center mb-2 group-hover:scale-105 transition-transform">
                      <ShieldAlert className="w-4 h-4" />
                    </div>
                    <span className="font-bold text-xs text-neutral-900 block leading-snug">
                      {t.accidentTitle}
                    </span>
                  </div>
                  <span className="text-[10px] text-neutral-500 mt-1 line-clamp-2 leading-tight">
                    {t.accidentDesc}
                  </span>
                </button>

                {/* 2. Phone Stolen Card */}
                <button
                  onClick={() =>
                    handleStartIncident(
                      lang === "en"
                        ? "My phone was stolen, block SIM and UPI"
                        : lang === "mr"
                        ? "माझा फोन चोरीला गेला आहे किंवा हरवला आहे"
                        : "मेरा फोन चोरी या गुम हो गया है, सिम और यूपीआई बंद करना है"
                    )
                  }
                  className="p-3 rounded-2xl border border-purple-100 bg-gradient-to-br from-purple-50/60 to-white hover:border-purple-300 text-left transition-all hover:shadow-md group flex flex-col justify-between"
                >
                  <div>
                    <div className="w-8 h-8 rounded-xl bg-purple-100 text-purple-600 flex items-center justify-center mb-2 group-hover:scale-105 transition-transform">
                      <Smartphone className="w-4 h-4" />
                    </div>
                    <span className="font-bold text-xs text-neutral-900 block leading-snug">
                      {t.phoneTitle}
                    </span>
                  </div>
                  <span className="text-[10px] text-neutral-500 mt-1 line-clamp-2 leading-tight">
                    {t.phoneDesc}
                  </span>
                </button>

                {/* 3. UPI / Bank Fraud Card */}
                <button
                  onClick={() =>
                    handleStartIncident(
                      lang === "en"
                        ? "Unauthorized money debited from bank account"
                        : lang === "mr"
                        ? "माझ्या बँक खात्यातून अनधिकृतपणे पैसे कापले गेले आहेत"
                        : "मेरे खाते से पैसे कट गए हैं, बिना मेरी अनुमति के फ्रॉड हुआ है"
                    )
                  }
                  className="p-3 rounded-2xl border border-emerald-100 bg-gradient-to-br from-emerald-50/60 to-white hover:border-emerald-300 text-left transition-all hover:shadow-md group flex flex-col justify-between"
                >
                  <div>
                    <div className="w-8 h-8 rounded-xl bg-emerald-100 text-emerald-600 flex items-center justify-center mb-2 group-hover:scale-105 transition-transform">
                      <CreditCard className="w-4 h-4" />
                    </div>
                    <span className="font-bold text-xs text-neutral-900 block leading-snug">
                      {t.upiTitle}
                    </span>
                  </div>
                  <span className="text-[10px] text-neutral-500 mt-1 line-clamp-2 leading-tight">
                    {t.upiDesc}
                  </span>
                </button>

                {/* 4. Other Emergency Card */}
                <button
                  onClick={() =>
                    handleStartIncident(
                      lang === "en"
                        ? "Need emergency guidance for unexpected situation"
                        : lang === "mr"
                        ? "मला तातडीची मदत आणि मार्गदर्शन हवे आहे"
                        : "मुझे किसी आपातकालीन स्थिति में तुरंत मार्गदर्शन चाहिए"
                    )
                  }
                  className="p-3 rounded-2xl border border-blue-100 bg-gradient-to-br from-blue-50/60 to-white hover:border-blue-300 text-left transition-all hover:shadow-md group flex flex-col justify-between"
                >
                  <div>
                    <div className="w-8 h-8 rounded-xl bg-blue-100 text-blue-600 flex items-center justify-center mb-2 group-hover:scale-105 transition-transform">
                      <LifeBuoy className="w-4 h-4" />
                    </div>
                    <span className="font-bold text-xs text-neutral-900 block leading-snug">
                      {t.otherTitle}
                    </span>
                  </div>
                  <span className="text-[10px] text-neutral-500 mt-1 line-clamp-2 leading-tight">
                    {t.otherDesc}
                  </span>
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN: CLARIFICATION TRIAGE (Feel the Human Touch!)           */}
        {/* ============================================================== */}
        {screen === "clarify" && incident && (
          <div className="p-6 flex-1 flex flex-col justify-between animate-in fade-in">
            <div>
              {/* Header */}
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <button
                  onClick={() => setScreen("home")}
                  className="flex items-center gap-1 text-xs font-semibold text-neutral-500 hover:text-neutral-800"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Home</span>
                </button>
                <span className="text-xs font-bold text-neutral-700">
                  {t.clarifyTitle}
                </span>
                <div className="w-10"></div>
              </div>

              {/* Empathetic AI Reassurance */}
              <div className="mt-5 p-3.5 rounded-2xl bg-blue-50/80 border border-blue-100 flex items-start gap-2.5">
                <MessageCircle className="w-4 h-4 text-blue-600 shrink-0 mt-0.5" />
                <p className="text-xs text-blue-950 font-medium leading-relaxed">
                  {t.greetingComfort}
                </p>
              </div>

              {/* The Key Clarifying Question */}
              <div className="mt-6 mb-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-[11px] font-bold text-blue-600 uppercase tracking-wider">
                    {t.clarifySubtitle}
                  </span>
                  {isSpeaking ? (
                    <button
                      onClick={stopSpeaking}
                      className="text-[10px] text-blue-600 font-bold flex items-center gap-1 animate-pulse"
                    >
                      <Volume2 className="w-3 h-3" />
                      <span>Speaking...</span>
                    </button>
                  ) : (
                    <button
                      onClick={() => speak(getClarifyQuestion(incident))}
                      className="p-1 rounded-full text-neutral-400 hover:text-neutral-700"
                    >
                      <Volume2 className="w-3.5 h-3.5" />
                    </button>
                  )}
                </div>

                <h2 className="text-xl md:text-2xl font-black text-neutral-900 leading-snug">
                  {getClarifyQuestion(incident)}
                </h2>
              </div>

              {/* One-Tap Response Chips */}
              <div className="mt-5 space-y-2">
                <span className="text-[11px] font-bold text-neutral-400 uppercase tracking-wider block">
                  Tap to confirm:
                </span>
                <div className="flex flex-col gap-2">
                  {getClarificationOptions().map((opt, i) => (
                    <button
                      key={i}
                      onClick={() => handleAnswerClarification(opt)}
                      disabled={isLoading}
                      className="w-full p-3.5 rounded-2xl border border-neutral-200 bg-white hover:bg-neutral-50 hover:border-blue-400 text-left text-xs font-bold text-neutral-900 shadow-2xs transition-all active:scale-[0.99] flex items-center justify-between group"
                    >
                      <span>{opt}</span>
                      <ChevronRight className="w-4 h-4 text-neutral-400 group-hover:text-blue-600 transition-colors" />
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Voice Input for Hands-free Answer */}
            <div className="pt-6 border-t border-neutral-100 flex flex-col items-center">
              <button
                onClick={toggleListening}
                className={`w-16 h-16 rounded-full flex items-center justify-center shadow-lg transition-all active:scale-95 ${
                  isListening
                    ? "bg-red-500 text-white animate-pulse ring-4 ring-red-200"
                    : "bg-blue-600 hover:bg-blue-700 text-white"
                }`}
                title="Speak answer"
              >
                {isListening ? (
                  <MicOff className="w-7 h-7" />
                ) : (
                  <Mic className="w-7 h-7" />
                )}
              </button>
              <p className="text-[11px] text-neutral-500 font-medium mt-2 text-center">
                {isListening ? t.listeningText : t.clarifyVoiceHint}
              </p>

              {inputText && (
                <p className="text-xs font-semibold text-blue-700 mt-2 bg-blue-50 px-3 py-1.5 rounded-xl border border-blue-200">
                  &ldquo;{inputText}&rdquo;
                </p>
              )}
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 2: GUIDANCE (One Screen, One Step, Minimal Text)        */}
        {/* ============================================================== */}
        {screen === "guidance" && incident && (
          <div className="p-6 flex-1 flex flex-col justify-between animate-in fade-in">
            {/* Header: Incident Type + Step Indicator + Context Call Pill */}
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <button
                  onClick={() => setScreen("home")}
                  className="flex items-center gap-1 text-xs font-semibold text-neutral-500 hover:text-neutral-800"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Home</span>
                </button>

                <div className="text-center">
                  <span className="text-xs font-bold text-neutral-700">
                    {incident.total_steps <= 1
                      ? getIncidentHeaderTitle()
                      : `${getIncidentHeaderTitle()} — ${t.stepWord} ${incident.current_step} ${t.ofWord} ${incident.total_steps}`}
                  </span>
                </div>

                {/* Dynamic Incident Helpline button */}
                {getTopCallAction() ? (
                  <a
                    href={`tel:${getTopCallAction()?.tel}`}
                    className={`text-[11px] font-bold px-2.5 py-1 rounded-full flex items-center gap-1 shadow-2xs ${getTopCallAction()?.bg}`}
                  >
                    <Phone className="w-3 h-3 fill-current" />
                    <span>{getTopCallAction()?.label}</span>
                  </a>
                ) : (
                  <div className="w-12"></div>
                )}
              </div>

              {/* Large Step Instruction */}
              <div className="mt-6 mb-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-blue-600 uppercase tracking-wide">
                    {t.stepWord} {incident.current_step}
                  </span>

                  {/* Active Voice Playing Indicator with One-Tap Mute */}
                  {isSpeaking ? (
                    <button
                      onClick={stopSpeaking}
                      className="px-2.5 py-1 rounded-full bg-blue-100 text-blue-700 font-bold text-[11px] flex items-center gap-1.5 animate-pulse"
                      title="Mute voice"
                    >
                      <Volume2 className="w-3.5 h-3.5" />
                      <span>Speaking...</span>
                    </button>
                  ) : (
                    <button
                      onClick={() =>
                        speak(
                          getStepText(
                            incident.current_step_data,
                            incident.message
                          )
                        )
                      }
                      className="p-1.5 rounded-full text-neutral-400 hover:text-neutral-700"
                      title="Replay voice"
                    >
                      <Volume2 className="w-4 h-4" />
                    </button>
                  )}
                </div>

                <h2 className="text-xl md:text-2xl font-black text-neutral-900 leading-tight">
                  {getStepTitle(
                    incident.current_step_data,
                    incident.current_step_data?.title || ""
                  )}
                </h2>

                <p className="text-sm text-neutral-700 font-medium mt-3 leading-relaxed">
                  {getStepText(
                    incident.current_step_data,
                    incident.message
                  )}
                </p>
              </div>

              {/* Safety Warning Note (Soft Yellow/Amber Box) */}
              {getStepWarning(incident.current_step_data) && (
                <div className="my-4 p-3.5 rounded-2xl bg-amber-50 border border-amber-200/90 text-amber-950 flex items-start gap-2.5 shadow-2xs">
                  <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
                  <p className="text-xs font-semibold leading-relaxed">
                    {getStepWarning(incident.current_step_data)}
                  </p>
                </div>
              )}

              {/* Subtle Source Line */}
              <div className="text-[11px] text-neutral-400 font-medium flex items-center gap-1 mt-1">
                <span>{incident.current_step_data?.source_info || "Source: Verified Regulatory Protocol"}</span>
              </div>
            </div>

            {/* Guidance Action Controls */}
            <div className="space-y-2.5 pt-6">
              {/* Primary Action Button: "हो गया, अगला" */}
              <button
                onClick={handleNextStep}
                disabled={isLoading}
                className="w-full py-3.5 px-4 rounded-2xl bg-neutral-900 hover:bg-neutral-800 text-white font-black text-sm flex items-center justify-center gap-2 shadow-lg transition-transform active:scale-[0.99] disabled:opacity-50"
              >
                <span>{t.doneNext}</span>
                <ChevronRight className="w-4 h-4" />
              </button>

              {/* Row 2: Secondary Buttons (Repeat | I can't do this) */}
              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() =>
                    speak(
                      getStepText(
                        incident.current_step_data,
                        incident.message
                      )
                    )
                  }
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-bold flex items-center justify-center gap-1.5 shadow-2xs transition-colors"
                >
                  <Volume2 className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.repeat}</span>
                </button>

                <button
                  onClick={() => setShowStuckModal(true)}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-bold flex items-center justify-center gap-1.5 shadow-2xs transition-colors"
                >
                  <HelpCircle className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.cantDoThis}</span>
                </button>
              </div>

              {/* Row 3: Tertiary Voice/Detail Button */}
              <button
                onClick={() => setShowDetailInput(!showDetailInput)}
                className="w-full py-2.5 px-4 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-700 text-xs font-semibold flex items-center justify-center gap-1.5 shadow-2xs transition-colors"
              >
                <Mic className="w-3.5 h-3.5 text-neutral-600" />
                <span>{t.askDetails}</span>
              </button>

              {/* Expandable detail speech / text box */}
              {showDetailInput && (
                <form
                  onSubmit={handleAddDetail}
                  className="mt-2 p-3 rounded-xl bg-neutral-50 border border-neutral-200 flex items-center gap-2 animate-in fade-in"
                >
                  <input
                    type="text"
                    value={detailText}
                    onChange={(e) => setDetailText(e.target.value)}
                    placeholder="E.g., Vehicle number, bank name, location..."
                    className="flex-1 text-xs p-2 rounded-lg border border-neutral-300 bg-white text-neutral-900 focus:outline-none focus:ring-1 focus:ring-blue-500"
                    autoFocus
                  />
                  <button
                    type="submit"
                    disabled={!detailText.trim()}
                    className="px-3 py-2 rounded-lg bg-neutral-900 text-white text-xs font-bold disabled:opacity-40"
                  >
                    Save
                  </button>
                </form>
              )}

              {/* Link to View Record anytime */}
              <div className="text-center pt-1">
                <button
                  onClick={() => setScreen("record")}
                  className="text-[11px] text-neutral-400 hover:text-neutral-700 underline font-medium"
                >
                  {t.viewRecord}
                </button>
              </div>
            </div>
          </div>
        )}

        {/* ============================================================== */}
        {/* SCREEN 3: INCIDENT RECORD (Kept Out of Way During Emergency)   */}
        {/* ============================================================== */}
        {screen === "record" && incident && (
          <div className="p-6 flex-1 flex flex-col justify-between animate-in fade-in">
            {/* Top Heading & Timeline */}
            <div>
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <button
                  onClick={() => setScreen("guidance")}
                  className="flex items-center gap-1 text-xs font-semibold text-neutral-500 hover:text-neutral-800"
                >
                  <ArrowLeft className="w-3.5 h-3.5" />
                  <span>Steps</span>
                </button>
                <h2 className="font-black text-sm text-neutral-900">
                  {t.recordTitle}
                </h2>
                <div className="w-8"></div>
              </div>

              {/* Time-stamped Timeline Events */}
              <div className="my-5 space-y-2.5">
                {incident.timeline_events && incident.timeline_events.length > 0 ? (
                  incident.timeline_events.map((evt, idx) => (
                    <div
                      key={idx}
                      className="p-3 rounded-xl border border-neutral-200/90 bg-neutral-50/50 flex items-start gap-2.5"
                    >
                      <span className="font-bold text-[11px] text-neutral-400 whitespace-nowrap mt-0.5">
                        {evt.timestamp_formatted}
                      </span>
                      <span className="text-xs font-medium text-neutral-800 leading-snug">
                        {lang === "hi" || lang === "hinglish"
                          ? evt.description_hi || evt.description
                          : evt.description}
                      </span>
                    </div>
                  ))
                ) : (
                  <div className="p-4 rounded-xl border border-neutral-200 text-xs text-neutral-500 text-center">
                    No timeline events recorded yet.
                  </div>
                )}
              </div>

              {/* Photos Gallery */}
              {incident.photos && incident.photos.length > 0 && (
                <div className="mb-4">
                  <span className="text-[11px] font-bold text-neutral-400 uppercase tracking-wider block mb-1.5">
                    Attached Evidence Photos
                  </span>
                  <div className="flex gap-2 overflow-x-auto pb-1">
                    {incident.photos.map((photo, i) => (
                      <div
                        key={i}
                        className="w-16 h-16 rounded-xl border border-neutral-200 bg-neutral-100 flex items-center justify-center shrink-0 overflow-hidden text-[10px] text-neutral-500 font-bold"
                      >
                        Photo {i + 1}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Bottom Actions */}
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
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-bold flex items-center justify-center gap-1.5 transition-colors shadow-2xs"
                >
                  <Camera className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.addPhoto}</span>
                </button>

                <button
                  onClick={() => setShowEditFactsModal(true)}
                  className="py-2.5 px-3 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-800 text-xs font-bold flex items-center justify-center gap-1.5 transition-colors shadow-2xs"
                >
                  <Edit2 className="w-3.5 h-3.5 text-neutral-600" />
                  <span>{t.edit}</span>
                </button>
              </div>

              <button
                onClick={handleCreateDraft}
                className="w-full py-3 px-4 rounded-xl border border-neutral-200 bg-white hover:bg-neutral-50 text-neutral-900 font-black text-xs flex items-center justify-center gap-1.5 shadow-2xs transition-colors"
              >
                <FileText className="w-3.5 h-3.5 text-neutral-600" />
                <span>{t.createDraft}</span>
              </button>

              <button
                onClick={handleDeleteRecord}
                className="w-full py-2.5 px-4 rounded-xl border border-red-200 bg-white hover:bg-red-50 text-red-600 font-bold text-xs text-center transition-colors"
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
            <div className="bg-white rounded-3xl p-5 w-full max-w-sm shadow-2xl space-y-4">
              <div className="flex items-center justify-between pb-2 border-b border-neutral-100">
                <span className="font-bold text-sm text-neutral-900 flex items-center gap-1.5">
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
                <p className="font-semibold text-neutral-900">{t.stuckPrompt}</p>
                <p className="p-3 rounded-2xl bg-amber-50 border border-amber-200 text-amber-900 leading-relaxed font-medium">
                  {getStepStuckAlternative(incident.current_step_data)}
                </p>
              </div>

              <div className="flex items-center gap-2 pt-2">
                <button
                  onClick={() => setShowStuckModal(false)}
                  className="flex-1 py-2.5 rounded-xl border border-neutral-300 bg-white text-neutral-800 text-xs font-bold"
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
          <div className="absolute inset-0 bg-neutral-950/50 backdrop-blur-2xs flex items-center justify-center p-4 z-40 animate-in fade-in">
            <div className="bg-white rounded-3xl p-5 w-full max-w-sm shadow-2xl flex flex-col max-h-[85vh]">
              <div className="flex items-center justify-between pb-3 border-b border-neutral-100">
                <span className="font-bold text-xs text-neutral-900 truncate">
                  {draftData.title}
                </span>
                <button
                  onClick={() => setShowDraftModal(false)}
                  className="p-1 rounded-full text-neutral-400 hover:text-neutral-700 shrink-0"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>

              <div className="flex-1 overflow-y-auto my-3 text-xs text-neutral-700 space-y-3 font-mono bg-neutral-50 p-3 rounded-xl border border-neutral-200 whitespace-pre-wrap leading-relaxed select-text">
                {draftData.body}
              </div>

              <div className="pt-2 border-t border-neutral-100 flex items-center gap-2">
                <button
                  onClick={() => {
                    navigator.clipboard.writeText(draftData.body);
                    alert("Draft copied to clipboard!");
                  }}
                  className="flex-1 py-2.5 rounded-xl bg-neutral-900 text-white text-xs font-bold hover:bg-neutral-800"
                >
                  Copy Text
                </button>
                <button
                  onClick={() => setShowDraftModal(false)}
                  className="py-2.5 px-4 rounded-xl border border-neutral-200 text-neutral-700 text-xs font-semibold"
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
          <div className="absolute inset-0 bg-neutral-950/50 backdrop-blur-2xs flex items-center justify-center p-4 z-40 animate-in fade-in">
            <div className="bg-white rounded-3xl p-5 w-full max-w-sm shadow-2xl space-y-4">
              <div className="flex items-center justify-between pb-2 border-b border-neutral-100">
                <span className="font-bold text-sm text-neutral-900">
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
                  placeholder="E.g., Exact time was 2:15 PM, suspect number was..."
                  className="w-full text-xs p-2.5 rounded-xl border border-neutral-300 bg-white focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
              </div>

              <div className="flex items-center gap-2 pt-2">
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
                  className="flex-1 py-2.5 rounded-xl bg-neutral-900 text-white text-xs font-bold"
                >
                  Save Corrections
                </button>
                <button
                  onClick={() => setShowEditFactsModal(false)}
                  className="py-2.5 px-4 rounded-xl border border-neutral-200 text-neutral-700 text-xs font-semibold"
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
