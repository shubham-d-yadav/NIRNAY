import offlineData from "@/data/offlinePlaybooks.json";
import type { GuidanceResponse, PlaybookStep, SourceReference } from "@/types/incident";

type RawStep = PlaybookStep & { os_branch?: string };
type RawSource = SourceReference & { os_branch?: string };

interface RawPlaybook {
  title: string;
  title_hi: string;
  guidance_label: string;
  reviewed_by: string | null;
  steps: RawStep[];
  sources: RawSource[];
}

const CORE_PLAYBOOKS = offlineData.playbooks as Record<
  "road_accident" | "upi_fraud" | "phone_theft",
  RawPlaybook
>;

export function isOfflineIncident(inc: GuidanceResponse | null): boolean {
  return Boolean(inc?.incident_id?.startsWith("offline-"));
}

function extractPhoneOs(text: string): "android" | "iphone" | "unknown" | null {
  const norm = text.toLowerCase();
  if (/(iphone|ios|apple|आईफोन|एप्पल)/.test(norm)) return "iphone";
  if (/(android|samsung|redmi|xiaomi|oneplus|vivo|oppo|realme|pixel|एंड्रॉइड|सैमसंग)/.test(norm)) {
    return "android";
  }
  if (/(don't know|dont know|not sure|pata nahi|nahi pata|maloom nahi|मालूम नहीं|पता नहीं|misplaced)/.test(norm)) {
    return "unknown";
  }
  return null;
}

function isSelfHarmOffline(text: string): { matched: boolean; negated: boolean } {
  const norm = text.toLowerCase();
  const isCasualIdiom =
    /(mar\s+gaya\s+yaar|phone\s+(gum|chori|gayab)|hasna|joke|mazak|movie|game)/i.test(norm) &&
    !/(suicide|kill myself|end my life|mar jaunga|mar jaungi|jeena nahi|jeene ka man+ nahi|khudkushi|aatmahatya|जीने का मन नहीं|मर जाऊं|आत्महत्या|खुदकुशी)/.test(
      norm
    );
  if (isCasualIdiom) return { matched: false, negated: false };

  const selfHarmRe =
    /(suicide|kill myself|end my life|want to die|don't want to live|do not want to live|hurt myself|self[\s-]harm|mar\s+jaunga|mar\s+jaungi|marna\s+chahta|marna\s+chahti|jeena\s+nahi|jeene\s+ka\s+man+\s+nahi|zindagi\s+khatam|khudkushi|aatmahatya|मर\s*जाऊं|मरना\s*चाह|जीने\s*का\s*मन\s*नहीं|जीना\s*नहीं|खुदकुशी|आत्महत्या)/i;
  if (!selfHarmRe.test(norm)) return { matched: false, negated: false };

  const negated = /(nahi\s+karne\s+wala|won't|will not|not going to|नहीं\s+करने\s+वाल)/i.test(norm);
  return { matched: true, negated };
}

function isObjectDropOffline(text: string): boolean {
  const norm = text.toLowerCase();
  const hasObj = /(phone|mobile|iphone|glass|cup|laptop|watch|chashma|फोन|मोबाइल|गिलास|चश्मा)/i.test(norm);
  const hasDrop = /(gir|गिर|toot|टूट)/i.test(norm);
  const hasLossOrHurt = /(chori|gum|kho|stolen|missing|khoon|bleed|खून|चोरी|गुम)/i.test(norm);
  return hasObj && hasDrop && !hasLossOrHurt;
}

function isFallOffline(text: string): boolean {
  const norm = text.toLowerCase();
  if (isObjectDropOffline(text)) return false;
  const hasFall = /(gir gaya|gir gayi|phisal|slipped|fell down|chakkar aa|गिर गया|गिर गई|फिसल|चक्कर आ)/i.test(
    norm
  );
  const hasCrashOrBleed = /(accident|bike|car|road|highway|sadak|takkar|khoon|bleed|behosh|दुर्घटना|अपघात|सड़क|खून|बेहोश)/i.test(
    norm
  );
  return hasFall && !hasCrashOrBleed;
}

function isCasualOrMildOffline(text: string): "greeting" | "object_ok" | "mild_discomfort" | null {
  const norm = text.toLowerCase();
  if (isObjectDropOffline(text)) return "object_ok";
  if (
    /(namaste|namaskar|hello|hi|hey|kaise ho|kya chal raha|kuch nahi|bas aise hi|chhodo|rehne do|theek hoon|sab theek|main theek|bore ho|khana khaya|नमस्ते|नमस्कार|कैसे हो|क्या चल रहा|कुछ नहीं|बस ऐसे ही|छोड़ो|मैं ठीक हूँ|सब ठीक|कोई बात नहीं)/i.test(
      norm
    ) &&
    !/(accident|chori|fraud|paise|stolen|khoon|चोरी|फ्रॉड|पैसे|दुर्घटना)/i.test(norm)
  ) {
    return "greeting";
  }
  if (
    /(sar dard|sir dard|headache|bukhar|fever|sardi|zukam|pet dard|neend nahi|सर दर्द|सिर दर्द|बुखार|सर्दी|पेट दर्द|नींद नहीं)/i.test(
      norm
    ) &&
    !/(chest pain|सीने में दर्द|breathing|सांस|behosh|बेहोश|khoon|खून|accident)/i.test(norm)
  ) {
    return "mild_discomfort";
  }
  return null;
}

function isEmotionalDistressOffline(text: string): boolean {
  const norm = text.toLowerCase();
  return /(dar lag|ghabra|akela|akeli|bura lag|udaas|thak gaya|thak gayi|pareshan|bekaar din|mood off|mann bhaari|डर लग|घबरा|अकेला|बुरा लग|उदास|मन भारी|थक गया|परेशान)/i.test(
    norm
  ) && !/(phone|mobile|upi|bank|fraud|chori|accident|khoon|चोरी|फ्रॉड|पैसे)/i.test(norm);
}

function classifyOfflineIncident(
  text: string
): "road_accident" | "financial_fraud" | "lost_phone" | "unknown" {
  const norm = text.toLowerCase();
  if (
    /(accident|crash|collision|injured|bleeding|ghayal|khoon|takkar|hadsa|दुर्घटना|हादसा|घायल|खून|टक्कर)/.test(
      norm
    )
  ) {
    return "road_accident";
  }
  if (
    /(upi|fraud|scam|bank|unauthorized|debited|deducted|paise|kat gaye|dhokhadhadi|धोखाधड़ी|फ्रॉड|पैसे कट|1930|transfer)/.test(
      norm
    )
  ) {
    return "financial_fraud";
  }
  if (
    /(phone|mobile|iphone|android|sim|stolen|lost|chori|gum|gayab|chhoot|चोरी|गुम|फोन|मोबाइल)/.test(
      norm
    )
  ) {
    return "lost_phone";
  }
  return "unknown";
}

function pickSpoken(step: PlaybookStep | undefined, lang: string): string {
  if (!step) return offlineData.unknown_reply.en;
  if (lang === "hinglish") return step.spoken_hinglish || step.instruction_hinglish || step.instruction_hi;
  if (lang === "hi") return step.spoken_hi || step.instruction_hi;
  if (lang === "mr") return step.spoken_mr || step.instruction_mr || step.instruction_hi;
  if (lang === "bn") return step.spoken_bn || step.instruction_bn || step.instruction_hi;
  if (lang === "ta") return step.spoken_ta || step.instruction_ta || step.instruction;
  if (lang === "gu") return step.spoken_gu || step.instruction_gu || step.instruction_hi;
  return step.spoken || step.instruction;
}

function filterStepsForOs(
  incidentType: GuidanceResponse["incident_type"],
  phoneOs?: string | null
): PlaybookStep[] {
  if (incidentType === "road_accident") {
    return CORE_PLAYBOOKS.road_accident.steps.map((s, idx) => ({ ...s, step_number: idx + 1 }));
  }
  if (incidentType === "financial_fraud") {
    return CORE_PLAYBOOKS.upi_fraud.steps.map((s, idx) => ({ ...s, step_number: idx + 1 }));
  }
  if (incidentType === "lost_phone") {
    const filtered = CORE_PLAYBOOKS.phone_theft.steps.filter((s) => {
      const branch = s.os_branch || "all";
      if (branch === "all") return true;
      return Boolean(phoneOs && branch === phoneOs);
    });
    return filtered.map((s, idx) => ({ ...s, step_number: idx + 1 }));
  }
  return [
    {
      step_number: 1,
      title: "Tell Us Clearly What Happened",
      title_hi: "स्पष्ट बताएं कि क्या हुआ है",
      title_hinglish: "Clearly Batayein Kya Hua Hai",
      title_gu: "શું થયું તે સ્પષ્ટ જણાવો",
      instruction:
        "Please tell me in a short line what you need help with — everyday travel/device issue, bank/UPI concern, lost phone, or safety help.",
      instruction_hi:
        "कृपया एक छोटे वाक्य में बताएं कि किस बारे में मदद चाहिए — रोज़मर्रा की कोई समस्या, बैंक/UPI गड़बड़ी, खोया फोन या सुरक्षा सहायता।",
      instruction_hinglish:
        "Ek chhote sentence me batayein kis cheez me madad chahiye — koi daily problem, bank/UPI issue, lost phone ya safety help.",
      instruction_gu:
        "કૃપા કરીને એક ટૂંકા વાક્યમાં જણાવો કે કઈ બાબતમાં મદદ જોઈએ છે — રોજિંદો પ્રશ્ન, બેંક/UPI કે ફોનની સમસ્યા.",
      spoken: "Please tell me briefly what happened so I can guide you clearly.",
      spoken_hi: "कृपया संक्षेप में बताएं कि क्या हुआ है ताकि मैं सही मार्गदर्शन दे सकूँ।",
      spoken_hinglish: "Clearly batayein kya hua hai taaki main sahi guidance de sakoon.",
      spoken_gu: "કૃપા કરીને ટૂંકમાં જણાવો કે શું થયું છે જેથી હું યોગ્ય મદદ કરી શકું.",
      source_info: "Offline Contextual Guidance · Unreviewed guidance",
      stuck_alternative: "You can type or speak one short sentence describing your situation.",
      stuck_alternative_hi: "नीचे अपनी बात छोटे शब्दों में लिखकर बताएं।",
      stuck_alternative_hinglish: "Neeche apni baat chhote shabdon me likhkar batayein.",
      stuck_alternative_gu: "નીચે તમારી વાત ટૂંકા શબ્દોમાં લખીને જણાવો.",
      action_type: "guidance",
    },
  ];
}

function getSources(
  incidentType: GuidanceResponse["incident_type"],
  phoneOs?: string | null
): SourceReference[] {
  const cleanSrc = (list: RawSource[], os?: string | null): SourceReference[] =>
    list
      .filter((s) => {
        const branch = s.os_branch || "all";
        if (branch === "all") return true;
        return Boolean(os && branch === os);
      })
      .map(({ os_branch: _ignored, ...rest }) => rest);

  if (incidentType === "road_accident") return cleanSrc(CORE_PLAYBOOKS.road_accident.sources);
  if (incidentType === "financial_fraud") return cleanSrc(CORE_PLAYBOOKS.upi_fraud.sources);
  if (incidentType === "lost_phone") return cleanSrc(CORE_PLAYBOOKS.phone_theft.sources, phoneOs);
  return [
    {
      name: "Emergency Response Support System (112)",
      url: "https://112.gov.in",
      last_verified: offlineData.last_checked,
      description: "Official India emergency helpline.",
      is_official_gov: true,
    },
  ];
}

export function buildOfflineIncidentStart(
  text: string,
  lang: string
): GuidanceResponse {
  const selfHarm = isSelfHarmOffline(text);
  if (selfHarm.matched) {
    const msgEn = selfHarm.negated
      ? "I hear you mentioned you will not hurt yourself, and I still want to gently check in. Tele-MANAS (14416) and emergency 112 are always available if you want calm support."
      : "You are not alone, and I care about your safety right now. Please reach out to Tele-MANAS at 14416 or emergency 112 — someone is ready to listen and help.";
    const msgHi = selfHarm.negated
      ? "आपने कहा आप ऐसा कोई कदम नहीं उठाने वाले, फिर भी मैं आपका हाल पूछना चाहता हूँ। ज़रूरत पड़ने पर टेली-मानस (14416) और आपातकालीन 112 हमेशा उपलब्ध हैं।"
      : "आप अकेले नहीं हैं। कृपया अभी टेली-मानस 14416 या आपातकालीन 112 पर कॉल करें — वहाँ मदद के लिए कोई हमेशा उपलब्ध है।";
    const msgHg = selfHarm.negated
      ? "Aapne kaha aap aisa kuch nahi karne wale, phir bhi aisi baat sun kar check karna zaroori lagta hai. Support ke liye Tele-MANAS 14416 aur 112 hamesha available hain."
      : "Aap akele nahi hain, aapki safety bahut zaroori hai. Kripya abhi Tele-MANAS 14416 ya emergency 112 par call karein — woh madad ke liye tayaar hain.";

    const careStep: PlaybookStep = {
      step_number: 1,
      title: "Care & Support: Call 14416 or 112",
      title_hi: "मदद और साथ: 14416 या 112 पर कॉल करें",
      title_hinglish: "Care aur Support: 14416 ya 112 par Call Karein",
      instruction: msgEn,
      instruction_hi: msgHi,
      instruction_hinglish: msgHg,
      spoken: "Please call Tele-MANAS at 14416 or emergency 112 right now.",
      spoken_hi: "कृपया अभी टेली-मानस 14416 या 112 पर कॉल करें।",
      spoken_hinglish: "Kripya abhi Tele-MANAS 14416 ya 112 par call karein.",
      source_info: "Tele-MANAS 14416 · Emergency 112 (Offline fallback)",
      stuck_alternative: "Reach out to a trusted family member, friend, or call 14416.",
      stuck_alternative_hi: "किसी भरोसेमंद मित्र या परिवारजन से बात करें, या 14416 मिलाएँ।",
      stuck_alternative_hinglish: "Kisi apne se baat karein ya 14416 par call karein.",
      action_type: "user_call",
      call_label: "Call 14416",
      call_number: "14416",
    };

    return {
      message: msgEn,
      message_hi: msgHi,
      message_hinglish: msgHg,
      spoken_message: pickSpoken(careStep, lang),
      incident_id: `offline-${Date.now()}`,
      incident_type: "general_guidance",
      urgency: "emergency",
      detected_language: lang,
      confirmed_facts: { initial_statement: text.trim() },
      uncertain_facts: {},
      clarification_needed: false,
      source_references: [
        {
          name: "Tele-MANAS Mental Health Helpline (14416)",
          url: "https://telemanas.mohfw.gov.in/",
          last_verified: offlineData.last_checked,
          description: "24x7 national tele-mental health support in India.",
          is_official_gov: true,
        },
        ...getSources("unknown"),
      ],
      requires_confirmation: false,
      requires_emergency_escalation: true,
      intent_category: "wellbeing_support",
      speech_style: "calm",
      reviewed_by: offlineData.reviewed_by,
      guidance_status_label: "Support guidance (14416 / 112 · Offline fallback)",
      current_step: 1,
      total_steps: 1,
      current_step_data: careStep,
      completed_steps: [],
      playbook_steps: [careStep],
      timeline_events: [],
      photos: [],
    };
  }

  if (isFallOffline(text)) {
    const step: PlaybookStep = {
      step_number: 1,
      title: "Take Care — Are You Hurt?",
      title_hi: "ध्यान रखिए — क्या आपको चोट लगी है?",
      title_hinglish: "Dhyaan Rakhiye — Kya Chot Lagi Hai?",
      instruction:
        "Take care — sit down safely first. Are you hurt or bleeding, or are you okay?",
      instruction_hi:
        "अरे, ध्यान रखिए! पहले थोड़ा संभलकर बैठ जाइए। क्या आपको ज़्यादा चोट या खून आ रहा है, या आप ठीक हैं?",
      instruction_hinglish:
        "Are, dhyaan rakhiye! Pehle aaram se baith jaiye. Kya aapko zyada chot ya khoon aa raha hai, ya aap theek hain?",
      spoken: "Take care, sit safely first. Are you hurt or are you okay?",
      spoken_hi: "ध्यान रखिए, पहले संभलकर बैठ जाइए। क्या आपको चोट लगी है या आप ठीक हैं?",
      spoken_hinglish: "Dhyaan rakhiye, pehle aaram se baith jaiye. Kya chot lagi hai ya aap theek hain?",
      source_info: "Offline Safety Check · Call 112 if injured",
      stuck_alternative: "If you feel dizzy or injured, call 112 or ask someone nearby for help.",
      stuck_alternative_hi: "अगर ज़्यादा चोट या चक्कर आ रहा हो तो तुरंत 112 पर कॉल करें।",
      stuck_alternative_hinglish: "Agar zyada chot ya chakkar aaye toh turant 112 par call karein.",
      action_type: "guidance",
    };

    return {
      message: step.instruction,
      message_hi: step.instruction_hi,
      message_hinglish: step.instruction_hinglish,
      spoken_message: pickSpoken(step, lang),
      incident_id: `offline-${Date.now()}`,
      incident_type: "unknown",
      urgency: "urgent",
      detected_language: lang,
      confirmed_facts: { initial_statement: text.trim() },
      uncertain_facts: {},
      question: "Are you hurt, in pain, or okay?",
      question_hi: "क्या आपको चोट लगी है, या आप ठीक हैं?",
      question_hinglish: "Kya aapko chot lagi hai, ya aap theek hain?",
      clarification_needed: true,
      clarification_options: [
        "Serious injury or bleeding (Call 112)",
        "Minor pain / just shaken",
        "I am fine, just slipped",
      ],
      clarification_options_localized: {
        hinglish: [
          "Zyada chot ya khoon aa raha hai (112)",
          "Halki chot / dard hai",
          "Main theek hoon, bas phisal gaya tha",
        ],
        hi: [
          "ज़्यादा चोट या खून आ रहा है (112)",
          "हल्की चोट / दर्द है",
          "मैं ठीक हूँ, बस फिसल गया था",
        ],
      },
      source_references: getSources("unknown"),
      requires_confirmation: false,
      requires_emergency_escalation: false,
      reviewed_by: offlineData.reviewed_by,
      guidance_status_label: "Unreviewed guidance (Offline fallback)",
      current_step: 1,
      total_steps: 1,
      current_step_data: step,
      completed_steps: [],
      playbook_steps: [step],
      timeline_events: [],
      photos: [],
    };
  }

  if (isEmotionalDistressOffline(text)) {
    const careMsg =
      "Take a slow breath — I'm listening calmly. You can share what is weighing on you right now.";
    const careMsgHi =
      "एक गहरी सांस लीजिए — मैं यहीं हूँ और ध्यान से सुन रहा हूँ। किस बात से चिंता या मन भारी लग रहा है, आप आराम से बता सकते हैं।";
    const careMsgHg =
      "Ek gehri saans lijiye — main yahin hoon aur dhyan se sun raha hoon. Kis baat se dar ya chinta lag rahi hai, aaram se bata sakte hain.";
    const listenStep: PlaybookStep = {
      step_number: 1,
      title: "Here With You",
      title_hi: "मैं सुन रहा हूँ",
      title_hinglish: "Main Sun Raha Hoon",
      instruction: careMsg,
      instruction_hi: careMsgHi,
      instruction_hinglish: careMsgHg,
      spoken: careMsg,
      spoken_hi: careMsgHi,
      spoken_hinglish: careMsgHg,
      source_info: "Calm Support (Offline fallback)",
      stuck_alternative: "You can type or talk calmly anytime, or call 14416 for mental health support.",
      stuck_alternative_hi: "आप कभी भी आराम से बात कर सकते हैं, या सहायता के लिए 14416 मिला सकते हैं।",
      stuck_alternative_hinglish: "Aap aaram se baat kar sakte hain, ya support ke liye 14416 call kar sakte hain.",
      action_type: "guidance",
    };

    return {
      message: careMsg,
      message_hi: careMsgHi,
      message_hinglish: careMsgHg,
      spoken_message: pickSpoken(listenStep, lang),
      incident_id: `offline-${Date.now()}`,
      incident_type: "general_guidance",
      urgency: "normal",
      detected_language: lang,
      confirmed_facts: { initial_statement: text.trim() },
      uncertain_facts: {},
      clarification_needed: false,
      source_references: [],
      requires_confirmation: false,
      requires_emergency_escalation: false,
      reviewed_by: offlineData.reviewed_by,
      guidance_status_label: "Support guidance (Offline fallback)",
      current_step: 1,
      total_steps: 1,
      current_step_data: listenStep,
      completed_steps: [],
      playbook_steps: [listenStep],
      timeline_events: [],
      photos: [],
    };
  }

  const isEverydayIssue =
    !/(accident|apghat|takkar|khoon|bleed|injured|ghayal|upi|otp|fraud|scam|kat gaye)/i.test(text) &&
    /(bike kharab|gaadi kharab|car kharab|puncture|train miss|train chhoot|bus miss|delivery nahi|order nahi|refund nahi|bijli chali|light nahi|power cut|paani nahi|makaan malik|landlord|exam tension|interview|battery khatam|phone hang|बाइक खराब|गाड़ी खराब|ट्रेन छूट|बिजली नहीं|बिजली चली|पानी नहीं|ऑर्डर नहीं|परीक्षा)/i.test(
      text
    );
  if (isEverydayIssue) {
    const everydayStep: PlaybookStep = {
      step_number: 1,
      title: "Calm Next Steps",
      title_hi: "सामान्य सहायता — अगला कदम",
      title_hinglish: "Calm Everyday Next Steps",
      title_gu: "રોજિંદી સહાય — આગળનું પગલું",
      instruction:
        "Pause and handle one small practical step: move safely off the road for vehicle issues, check official IRCTC/utility/delivery apps for status & consumer support (1915), or take a slow breath before tackling one task at a time.",
      instruction_hi:
        "शांत रहकर एक छोटा कदम उठाएँ: वाहन समस्या में किनारे सुरक्षित रुकें, यात्रा/बिजली/ऑर्डर की जांच आधिकारिक ऐप या ग्राहक सहायता (1915) से करें, और तनाव में एक समय पर सिर्फ़ एक काम पर ध्यान दें।",
      instruction_hinglish:
        "Aaram se ek chhota step lein: gaadi problem me road ke kinare safe rukhein, travel/bijli/order ke liye official app ya helpline (1915) check karein, aur stress me ek baar me ek kaam karein.",
      instruction_gu:
        "શાંતિથી એક નાનું પગલું લો: વાહન સમસ્યામાં બાજુએ સુરક્ષિત થોભો, મુસાફરી/વીજળી/ઓર્ડર માટે ઓફિશિયલ એપ અથવા ગ્રાહક હેલ્પલાઇન (1915) તપાસો.",
      source_info: "Offline Contextual Guidance · Unreviewed guidance",
      stuck_alternative: "Tell me a bit more if you want tailored next steps.",
      stuck_alternative_hi: "अधिक स्पष्ट जानकारी के लिए थोड़ा विस्तार से बताएं।",
      stuck_alternative_hinglish: "Zyada detail me batayein toh main better guide kar sakoon.",
      action_type: "guidance",
    };
    return {
      message: everydayStep.instruction,
      message_hi: everydayStep.instruction_hi,
      message_hinglish: everydayStep.instruction_hinglish,
      message_gu: everydayStep.instruction_gu,
      spoken_message: pickSpoken(everydayStep, lang),
      incident_id: `offline-${Date.now()}`,
      incident_type: "general_guidance",
      urgency: "normal",
      detected_language: lang,
      confirmed_facts: { initial_statement: text.trim() },
      uncertain_facts: {},
      clarification_needed: false,
      source_references: [],
      requires_confirmation: false,
      requires_emergency_escalation: false,
      reviewed_by: offlineData.reviewed_by,
      guidance_status_label: "Unreviewed guidance (Offline)",
      current_step: 1,
      total_steps: 1,
      current_step_data: everydayStep,
      completed_steps: [],
      playbook_steps: [everydayStep],
      timeline_events: [],
      photos: [],
    };
  }

  const casualKind = isCasualOrMildOffline(text);
  if (casualKind) {
    const map = {
      greeting: {
        title: "Here to Listen",
        title_hi: "मैं सुन रहा हूँ",
        title_hinglish: "Main Sun Raha Hoon",
        en: "I'm right here and listening calmly. Everything okay, or is there something on your mind?",
        hi: "मैं यहीं हूँ और ध्यान से सुन रहा हूँ। सब ठीक है, या किसी बात पर चर्चा करनी है?",
        hg: "Main yahin hoon aur dhyan se sun raha hoon. Sab theek hai, ya kisi baat me madad chahiye?",
      },
      object_ok: {
        title: "Glad It's Okay",
        title_hi: "नुकसान से बचाव",
        title_hinglish: "Chalo Bachat Hui",
        en: "Glad nothing serious broke! Quickly check your screen and sound — if everything works, no worries.",
        hi: "चलो अच्छा है ज़्यादा नुकसान नहीं हुआ! एक बार स्क्रीन और आवाज़ चेक कर लीजिए, सब ठीक है तो चिंता मत कीजिए।",
        hg: "Chalo accha hai zyada nuksaan nahi hua! Ek baar screen aur sound check kar lijiye, agar sab chal raha hai toh koi tension nahi.",
      },
      mild_discomfort: {
        title: "Rest & Take Care",
        title_hi: "थोड़ा आराम करें",
        title_hinglish: "Dhyaan Rakhein",
        en: "Take it easy and drink some water. If discomfort continues, please consult a doctor.",
        hi: "थोड़ा आराम कीजिए और पानी पी लीजिए। अगर तकलीफ़ बनी रहे तो डॉक्टर को ज़रूर दिखाएँ।",
        hg: "Thoda aaram kijiye aur paani pee lijiye. Agar takleef bani rahe toh doctor ko zaroor dikhaiye.",
      },
    }[casualKind];
    const step: PlaybookStep = {
      step_number: 1,
      title: map.title,
      title_hi: map.title_hi,
      title_hinglish: map.title_hinglish,
      instruction: map.en,
      instruction_hi: map.hi,
      instruction_hinglish: map.hg,
      spoken: map.en,
      spoken_hi: map.hi,
      spoken_hinglish: map.hg,
      source_info: "Contextual Guidance (Offline)",
      stuck_alternative: "You can speak or type more anytime.",
      stuck_alternative_hi: "आप कभी भी अपनी बात साझा कर सकते हैं।",
      stuck_alternative_hinglish: "Aap kabhi bhi apni baat bolkar ya likhkar bata sakte hain.",
      action_type: "guidance",
    };
    return {
      message: map.en,
      message_hi: map.hi,
      message_hinglish: map.hg,
      spoken_message: pickSpoken(step, lang),
      incident_id: `offline-${Date.now()}`,
      incident_type: "general_guidance",
      urgency: "normal",
      detected_language: lang,
      confirmed_facts: { initial_statement: text.trim() },
      uncertain_facts: {},
      clarification_needed: false,
      source_references: [],
      requires_confirmation: false,
      requires_emergency_escalation: false,
      reviewed_by: offlineData.reviewed_by,
      guidance_status_label: "Unreviewed guidance (Offline)",
      current_step: 1,
      total_steps: 1,
      current_step_data: step,
      completed_steps: [],
      playbook_steps: [step],
      timeline_events: [],
      photos: [],
    };
  }

  const incidentType = classifyOfflineIncident(text);
  const phoneOs = incidentType === "lost_phone" ? extractPhoneOs(text) : null;
  const steps = filterStepsForOs(incidentType, phoneOs);
  const firstStep = steps[0];

  const urgency: GuidanceResponse["urgency"] =
    incidentType === "road_accident"
      ? "emergency"
      : incidentType === "financial_fraud" || incidentType === "lost_phone"
      ? "urgent"
      : "unclear";

  const confirmedFacts: Record<string, any> = {
    initial_statement: text.trim(),
  };
  if (phoneOs) confirmedFacts.phone_os = phoneOs;

  const isPhoneUnknownOs = incidentType === "lost_phone" && !phoneOs;

  const questionEn =
    incidentType === "lost_phone"
      ? "Is your phone Android or iPhone, and was it stolen or misplaced?"
      : incidentType === "financial_fraud"
      ? "Was this transaction authorized by you?"
      : incidentType === "road_accident"
      ? "Are you in a safe location away from oncoming traffic?"
      : "Which situation matches what you need help with?";

  const questionHi =
    incidentType === "lost_phone"
      ? "क्या आपका फोन Android है या iPhone, और क्या यह चोरी हुआ है या कहीं छूट गया है?"
      : incidentType === "financial_fraud"
      ? "क्या यह लेनदेन आपकी अनुमति से हुआ था?"
      : incidentType === "road_accident"
      ? "क्या आप चलते ट्रैफिक से दूर सुरक्षित जगह पर हैं?"
      : "आपको इनमें से किस समस्या के लिए मदद चाहिए?";

  const questionHinglish =
    incidentType === "lost_phone"
      ? "Kya aapka phone Android hai ya iPhone, aur kya phone chori hua hai ya kahin chhoot gaya hai?"
      : incidentType === "financial_fraud"
      ? "Kya yeh transaction aapki permission se hua tha?"
      : incidentType === "road_accident"
      ? "Kya aap chalte traffic se door safe jagah par hain?"
      : "Aapko inme se kis problem ke liye madad chahiye?";

  const clarificationOptions =
    incidentType === "lost_phone"
      ? ["Android (stolen / lost)", "iPhone (stolen / lost)", "Don't know / Misplaced"]
      : incidentType === "financial_fraud"
      ? ["No, completely unauthorized", "Suspect fraud / scam"]
      : undefined;

  const clarificationOptionsLocalized =
    incidentType === "lost_phone"
      ? {
          hinglish: ["Android (chori / gum)", "iPhone (chori / gum)", "Pata nahi / kahin chhoot gaya"],
          hi: ["Android (चोरी / गुम)", "iPhone (चोरी / गुम)", "पता नहीं / कहीं छूट गया"],
        }
      : incidentType === "financial_fraud"
      ? {
          hinglish: ["Nahi, unauthorized fraud hai", "Haan, par scam lag raha hai"],
          hi: ["नहीं, अनधिकृत फ्रॉड है", "हाँ, लेकिन धोखाधड़ी हुई है"],
        }
      : undefined;

  return {
    message: firstStep.instruction,
    message_hi: firstStep.instruction_hi,
    message_hinglish: firstStep.instruction_hinglish,
    message_mr: firstStep.instruction_mr,
    message_bn: firstStep.instruction_bn,
    message_ta: firstStep.instruction_ta,
    message_gu: firstStep.instruction_gu,
    spoken_message: pickSpoken(firstStep, lang),
    incident_id: `offline-${Date.now()}`,
    incident_type: incidentType,
    urgency,
    detected_language: lang,
    confirmed_facts: confirmedFacts,
    uncertain_facts: {},
    question: questionEn,
    question_hi: questionHi,
    question_hinglish: questionHinglish,
    clarification_needed: isPhoneUnknownOs || incidentType === "financial_fraud" || incidentType === "unknown",
    clarification_options: clarificationOptions,
    clarification_options_localized: clarificationOptionsLocalized,
    source_references: getSources(incidentType, phoneOs),
    requires_confirmation: true,
    requires_emergency_escalation: incidentType === "road_accident",
    reviewed_by: offlineData.reviewed_by,
    guidance_status_label: "Unreviewed guidance (Offline fallback)",
    current_step: 1,
    total_steps: steps.length,
    current_step_data: firstStep,
    completed_steps: [],
    playbook_steps: steps,
    timeline_events: [
      {
        timestamp_formatted: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        description: "Loaded offline emergency guidance copy",
        description_hi: "ऑफ़लाइन मार्गदर्शन लोड किया गया",
        description_hinglish: "Offline guidance copy load ki gayi",
        step_number: 1,
      },
    ],
    photos: [],
  };
}

export function buildOfflineClarification(
  inc: GuidanceResponse,
  answer: string,
  lang: string
): GuidanceResponse {
  const norm = answer.toLowerCase();
  if (/(theek hoon|i am fine|just slipped|मैं ठीक हूँ|बस फिसल)/i.test(norm)) {
    const okStep: PlaybookStep = {
      step_number: 1,
      title: "Glad You Are Safe",
      title_hi: "राहत मिली कि आप सुरक्षित हैं",
      title_hinglish: "Chalo Sukoon Mila",
      instruction:
        "Glad to hear you are okay! Sit quietly for a minute and have a little water. If pain or dizziness starts later, see a doctor.",
      instruction_hi:
        "सुनकर राहत मिली कि आप ठीक हैं! थोड़ा आराम से बैठकर पानी पी लें। अगर बाद में दर्द या चक्कर आए तो डॉक्टर को दिखाएँ।",
      instruction_hinglish:
        "Sun kar sukoon mila ki aap theek hain! Thodi der baith kar paani pee lein. Agar baad me dard ya chakkar lage toh doctor ko dikhayein.",
      spoken: "Glad you are okay. Rest for a minute and stay safe.",
      spoken_hi: "राहत मिली कि आप ठीक हैं। थोड़ा आराम कर लें।",
      spoken_hinglish: "Sukoon mila ki aap theek hain. Thodi der aaram kar lein.",
      source_info: "Offline Safety Check",
      stuck_alternative: "Rest safely and consult a doctor if symptoms appear later.",
      stuck_alternative_hi: "आराम करें और ज़रूरत पड़े तो डॉक्टर से सलाह लें।",
      stuck_alternative_hinglish: "Aaram karein aur zaroorat ho toh doctor se salah lein.",
      action_type: "guidance",
    };
    return {
      ...inc,
      incident_type: "general_guidance",
      urgency: "normal",
      clarification_needed: false,
      question: undefined,
      question_hi: undefined,
      question_hinglish: undefined,
      current_step: 1,
      total_steps: 1,
      current_step_data: okStep,
      playbook_steps: [okStep],
      message: okStep.instruction,
      message_hi: okStep.instruction_hi,
      message_hinglish: okStep.instruction_hinglish,
      spoken_message: pickSpoken(okStep, lang),
    };
  }

  if (/(halki chot|minor pain|हल्की चोट)/i.test(norm)) {
    const mildStep: PlaybookStep = {
      step_number: 1,
      title: "Rest & Gentle Care",
      title_hi: "आराम करें और ध्यान रखें",
      title_hinglish: "Aaram Karein aur Dhyaan Rakhein",
      instruction:
        "Sit calmly, check for swelling, and rinse any minor scrape with clean water. Consult a doctor if pain increases or dizziness starts.",
      instruction_hi:
        "आराम से बैठ जाएँ, सूजन देखें और हल्की खरोंच को साफ़ पानी से धो लें। दर्द बढ़े तो डॉक्टर को दिखाएँ।",
      instruction_hinglish:
        "Aaram se baith jaiye, sujan check karein aur halki kharonch saaf paani se dho lein. Dard badhe toh doctor ko dikhayein.",
      spoken: "Sit calmly and rinse any minor scrape with clean water. See a doctor if pain worsens.",
      spoken_hi: "आराम से बैठ जाएँ और हल्की खरोंच को साफ़ पानी से धो लें।",
      spoken_hinglish: "Aaram se baith jaiye aur halki kharonch saaf paani se dho lein.",
      source_info: "Offline Safety Check",
      stuck_alternative: "Rest quietly and consult a doctor if severe pain or fainting occurs.",
      stuck_alternative_hi: "आराम करें और तकलीफ़ बढ़ने पर डॉक्टर से संपर्क करें।",
      stuck_alternative_hinglish: "Aaram karein aur takleef badhne par doctor ko dikhayein.",
      action_type: "guidance",
    };
    return {
      ...inc,
      incident_type: "general_guidance",
      urgency: "normal",
      clarification_needed: false,
      question: undefined,
      question_hi: undefined,
      question_hinglish: undefined,
      current_step: 1,
      total_steps: 1,
      current_step_data: mildStep,
      playbook_steps: [mildStep],
      message: mildStep.instruction,
      message_hi: mildStep.instruction_hi,
      message_hinglish: mildStep.instruction_hinglish,
      spoken_message: pickSpoken(mildStep, lang),
    };
  }

  let nextType = inc.incident_type;
  if (nextType === "unknown") {
    const reclassified = classifyOfflineIncident(answer);
    if (reclassified !== "unknown") nextType = reclassified;
    else if (/(road|accident|medical|112)/.test(norm)) nextType = "road_accident";
    else if (/(bank|upi|fraud)/.test(norm)) nextType = "financial_fraud";
    else if (/(phone|mobile|lost|stolen)/.test(norm)) nextType = "lost_phone";
  }

  const phoneOs =
    extractPhoneOs(answer) || (inc.confirmed_facts?.phone_os as string | undefined) || null;
  const steps = filterStepsForOs(nextType, phoneOs);
  const firstStep = steps[0];
  const confirmed = {
    ...inc.confirmed_facts,
    ...(phoneOs ? { phone_os: phoneOs } : {}),
    clarification_answer: answer,
  };

  return {
    ...inc,
    incident_type: nextType,
    urgency:
      nextType === "road_accident"
        ? "emergency"
        : nextType === "financial_fraud" || nextType === "lost_phone"
        ? "urgent"
        : inc.urgency,
    requires_emergency_escalation: nextType === "road_accident",
    confirmed_facts: confirmed,
    clarification_needed: false,
    question: undefined,
    question_hi: undefined,
    question_hinglish: undefined,
    current_step: 1,
    total_steps: steps.length,
    current_step_data: firstStep,
    playbook_steps: steps,
    source_references: getSources(nextType, phoneOs),
    message: firstStep.instruction,
    message_hi: firstStep.instruction_hi,
    message_hinglish: firstStep.instruction_hinglish,
    spoken_message: pickSpoken(firstStep, lang),
    timeline_events: [
      ...inc.timeline_events,
      {
        timestamp_formatted: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        description: `Confirmed: ${answer}`,
        description_hi: `पुष्टि: ${answer}`,
        description_hinglish: `Confirm kiya: ${answer}`,
        step_number: 1,
      },
    ],
  };
}

export function buildOfflineNextStep(
  inc: GuidanceResponse,
  lang: string
): GuidanceResponse {
  const nextStepNum = inc.current_step + 1;
  const completed = inc.completed_steps?.includes(inc.current_step)
    ? inc.completed_steps
    : [...(inc.completed_steps || []), inc.current_step];

  const timeNow = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  const nextStepObj =
    nextStepNum <= inc.playbook_steps.length
      ? inc.playbook_steps[nextStepNum - 1]
      : inc.playbook_steps[inc.playbook_steps.length - 1];

  return {
    ...inc,
    current_step: nextStepNum,
    completed_steps: completed,
    current_step_data: nextStepObj,
    message: nextStepObj?.instruction || inc.message,
    message_hi: nextStepObj?.instruction_hi || inc.message_hi,
    message_hinglish: nextStepObj?.instruction_hinglish || inc.message_hinglish,
    spoken_message: pickSpoken(nextStepObj, lang),
    timeline_events: [
      ...inc.timeline_events,
      {
        timestamp_formatted: timeNow,
        description: `Marked Step ${inc.current_step} done (Offline)`,
        description_hi: `चरण ${inc.current_step} पूरा किया`,
        description_hinglish: `Step ${inc.current_step} poora kiya`,
        step_number: inc.current_step,
      },
    ],
  };
}
