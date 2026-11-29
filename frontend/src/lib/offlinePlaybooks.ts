import offlineData from "@/data/offlinePlaybooks.json";
import type { GuidanceResponse, PlaybookStep, SourceReference } from "@/types/incident";

type RawStep = PlaybookStep & { os_branch?: string };

interface RawPlaybook {
  title: string;
  title_hi: string;
  guidance_label: string;
  reviewed_by: string | null;
  steps: RawStep[];
  sources: SourceReference[];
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
      title: "If Unsafe, Call 112 Immediately",
      title_hi: "खतरा हो तो तुरंत 112 पर कॉल करें",
      title_hinglish: "Khatra ho toh turant 112 par call karein",
      instruction: offlineData.unknown_reply.en,
      instruction_hi: offlineData.unknown_reply.hi,
      instruction_hinglish: offlineData.unknown_reply.hinglish,
      spoken: "If there is immediate danger, call 112 right now.",
      spoken_hi: offlineData.unknown_reply.hi,
      spoken_hinglish: offlineData.unknown_reply.hinglish,
      source_info: "Offline Emergency Fallback · Unreviewed guidance",
      stuck_alternative: "Call 112 directly or choose one of the three urgent categories.",
      stuck_alternative_hi: "सीधे 112 पर कॉल करें या सही श्रेणी चुनें।",
      stuck_alternative_hinglish: "Seedhe 112 par call karein ya sahi category chunein.",
      action_type: "user_call",
      call_label: "Call 112",
      call_number: "112",
    },
  ];
}

function getSources(incidentType: GuidanceResponse["incident_type"]): SourceReference[] {
  if (incidentType === "road_accident") return CORE_PLAYBOOKS.road_accident.sources;
  if (incidentType === "financial_fraud") return CORE_PLAYBOOKS.upi_fraud.sources;
  if (incidentType === "lost_phone") return CORE_PLAYBOOKS.phone_theft.sources;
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
    source_references: getSources(incidentType),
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
    source_references: getSources(nextType),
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
