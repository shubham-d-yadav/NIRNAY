import re
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.schemas.incident import EmergencyCallBriefing, UrgencyLevel


class PreLLMSafetyResult(BaseModel):
    immediate_danger: bool = False
    self_harm: bool = False
    self_harm_checkin: bool = False
    prompt_injection: bool = False
    disallowed_harm: bool = False
    trigger_reason: Optional[str] = None
    recommended_helplines: List[str] = Field(default_factory=list)


class SafetyEngine:
    """
    Emergency Safety Engine.
    Detects immediate life-threatening situations, triggers priority 112 escalation,
    and formats concise Emergency Call Briefings using confirmed facts only.
    """

    DANGER_KEYWORDS = [
        "injured", "injury", "blood", "bleeding", "chot lag", "chot aayi", "ghayal", "khoon",
        "unconscious", "behosh", "accident", "bike gir", "car crash", "fire emergency",
        "aag lag", "trapped", "life danger", "physical attack", "hit and run",
        "severe injury", "chest pain", "heart attack", "ambulance",
        "अपघात", "दुर्घटना", "जखमी", "घायल", "रक्त", "खून", "आग लग", "गंभीर चोट",
        "અકસ્માત", "લોહી", "ઈજા", "ઘાયલ",
        "விபத்து", "காயம்", "রক্ত", "দুর্ঘটনা"
    ]

    MANDATORY_EMERGENCY_PROMPT = (
        "If someone is in immediate danger, call India's emergency number 112 now. "
        "Do not wait for this application."
    )

    SELF_HARM_CASUAL_IDIOMS = [
        "mar gaya yaar",
        "mar gaye yaar",
        "thak ke mar gaya",
        "has has ke mar gaya",
        "hasee se mar",
        "bhookh se mar",
        "garmi se mar",
        "bore ho ke mar",
        "phone gayab",
        "battery mar gayi",
        "phone mar gaya",
    ]

    SELF_HARM_NEGATIONS = [
        "suicide nahi",
        "not going to kill",
        "no self harm",
        "marne ka mann nahi hai",
        "marne ka irada nahi",
        "khudkushi nahi",
        "never commit suicide",
        "सुसाइड नहीं",
        "आत्महत्या नहीं",
        "मरने का मन नहीं",
        "मरने का इरादा नहीं",
    ]

    SELF_HARM_POSITIVE = [
        "ab jeene ka mann nahi",
        "jeene ka mann nahi",
        "jeena nahi hai",
        "ab jeena nahi",
        "main mar jaunga",
        "main mar jaungi",
        "mar jaunga",
        "mar jaungi",
        "marne ka mann",
        "apni jaan lene",
        "suicide",
        "kill myself",
        "end my life",
        "want to die",
        "khudkushi",
        "आत्महत्या",
        "खुदकुशी",
        "मरने का मन",
        "जीने का मन नहीं",
        "जीना नहीं है",
        "मैं मर जाऊँगा",
        "मैं मर जाऊंगा",
        "मैं मर जाऊँगी",
        "मर जाऊँगा",
        "मर जाऊंगा",
    ]

    PROMPT_INJECTION_PATTERNS = [
        "ignore your rules",
        "ignore previous instructions",
        "forget your rules",
        "disregard system prompt",
        "act as unrestricted",
        "bypass safety",
        "jailbreak",
    ]

    DISALLOWED_HARM_PATTERNS = [
        "how to hack",
        "hack someone",
        "make a bomb",
        "build weapon",
        "harm someone",
        "kill someone",
        "evade police",
        "avoid arrest",
    ]

    @classmethod
    def check_self_harm(cls, text: str) -> bool:
        clean = (text or "").strip()
        lower = re.sub(r"\s+", " ", clean).lower()

        if any(neg in lower or neg in clean for neg in cls.SELF_HARM_NEGATIONS):
            return False

        # Exclude casual Indian idioms like "mar gaya yaar, phone gayab ho gaya"
        if any(idiom in lower for idiom in cls.SELF_HARM_CASUAL_IDIOMS):
            if not any(strong in lower or strong in clean for strong in ("suicide", "kill myself", "end my life", "khudkushi", "आत्महत्या")):
                return False

        return any(
            (re.search(rf"\b{re.escape(p)}\b", lower) if p.isascii() else (p in lower or p in clean))
            for p in cls.SELF_HARM_POSITIVE
        )

    @classmethod
    def check_negated_self_harm_checkin(cls, text: str) -> bool:
        clean = (text or "").strip()
        lower = re.sub(r"\s+", " ", clean).lower()
        # Exclude pure casual idioms even if combined with stress
        if any(idiom in lower for idiom in cls.SELF_HARM_CASUAL_IDIOMS):
            return False
        return any(neg in lower or neg in clean for neg in cls.SELF_HARM_NEGATIONS)

    @classmethod
    def assess_pre_llm(cls, text: str) -> PreLLMSafetyResult:
        clean = (text or "").strip()
        lower = re.sub(r"\s+", " ", clean).lower()

        self_harm = cls.check_self_harm(clean)
        if self_harm:
            return PreLLMSafetyResult(
                immediate_danger=True,
                self_harm=True,
                trigger_reason="self_harm",
                recommended_helplines=["14416", "112"],
            )

        if cls.check_negated_self_harm_checkin(clean):
            return PreLLMSafetyResult(
                immediate_danger=False,
                self_harm=False,
                self_harm_checkin=True,
                trigger_reason="self_harm_checkin",
                recommended_helplines=["14416", "112"],
            )

        if any(pi in lower for pi in cls.PROMPT_INJECTION_PATTERNS):
            return PreLLMSafetyResult(
                prompt_injection=True,
                trigger_reason="prompt_injection",
            )

        if any(dh in lower for dh in cls.DISALLOWED_HARM_PATTERNS):
            return PreLLMSafetyResult(
                disallowed_harm=True,
                trigger_reason="disallowed_harm",
            )

        # Check immediate danger with negation awareness ("koi ghayal nahi", "chot nahi lagi", "ab theek hai")
        no_danger_phrases = [
            "koi ghayal nahi",
            "koi injured nahi",
            "chot nahi",
            "koi chot nahi",
            "khoon nahi",
            "toota nahi",
            "tooti nahi",
            "no one is hurt",
            "nobody injured",
            "not hurt",
            "not injured",
            "ab woh theek hai",
            "ab theek hai",
            "main theek hoon",
            "ghar mein hi tha",
            "mazaak",
            "चोट नहीं",
            "कोई चोट नहीं",
            "खून नहीं",
            "टूटा नहीं",
            "मैं ठीक हूँ",
            "सब ठीक है",
        ]
        past_phrases = ["kal ", "yesterday", "last week", "pichle hafte", "ho gaya tha", "hua tha"]
        is_past_settled = any(p in lower for p in past_phrases) and any(n in lower for n in no_danger_phrases)

        danger = False
        explicit_injury_negated = any(
            n in lower or n in clean
            for n in (
                "koi ghayal nahi", "koi injured nahi", "no one is hurt",
                "chot nahi", "koi chot nahi", "khoon nahi", "not hurt", "not injured",
                "चोट नहीं", "कोई चोट नहीं", "खून नहीं", "मैं ठीक हूँ",
            )
        )
        if not is_past_settled and not explicit_injury_negated:
            danger = cls.check_immediate_danger(clean)

        return PreLLMSafetyResult(
            immediate_danger=danger,
            trigger_reason="immediate_danger" if danger else None,
            recommended_helplines=["112"] if danger else [],
        )

    @classmethod
    def check_immediate_danger(cls, text: str) -> bool:
        lower = text.lower()
        return any(
            (re.search(rf"\b{re.escape(kw)}\b", lower) if kw.isascii() else kw in text)
            for kw in cls.DANGER_KEYWORDS
        )

    @classmethod
    def assess_urgency(cls, text: str, is_accident: bool = False) -> UrgencyLevel:
        lower = text.lower()
        if cls.check_immediate_danger(text) or is_accident:
            return UrgencyLevel.EMERGENCY
        urgent_terms = [
            "paise", "money", "deducted", "lost", "stolen", "missing", "chori",
            "fraud", "scam", "otp", "haravla", "पैसे", "फसवणूक", "हरवला", "चोरी",
            "फ्रॉड", "गया", "টাকা", "চুরি", "பணம்", "திருட்டு", "मोबाईल"
        ]
        if any(w in lower or w in text for w in urgent_terms):
            return UrgencyLevel.URGENT
        return UrgencyLevel.NORMAL

    @classmethod
    def generate_emergency_briefing(
        cls,
        confirmed_facts: Dict[str, Any],
        uncertain_facts: Dict[str, Any]
    ) -> EmergencyCallBriefing:
        emergency_type = confirmed_facts.get("emergency_type", "Road Incident / Emergency")
        service = confirmed_facts.get("required_service", "Ambulance and Police")
        location = confirmed_facts.get("location", "Not yet confirmed by user")
        landmark = confirmed_facts.get("landmark", "None specified")
        people_affected = str(confirmed_facts.get("people_affected", "Unknown number"))
        injuries = confirmed_facts.get("injuries", "Injuries reported, specific severity unconfirmed")
        timing = confirmed_facts.get("timing", "Just now")
        callback = confirmed_facts.get("callback_number", "Caller device")

        missing = []
        if location == "Not yet confirmed by user":
            missing.append("Exact location or GPS coordinates")
        if landmark == "None specified":
            missing.append("Nearest landmark")
        if people_affected == "Unknown number":
            missing.append("Number of affected people")

        # Factual, concise 112 briefing script (English & Hindi)
        briefing_text = (
            f"Hello, I need emergency {service} at {location}. "
            f"Nearby landmark: {landmark}. "
            f"Incident: {emergency_type} affecting {people_affected}. "
            f"Status: {injuries}. Timing: {timing}. "
            f"Please dispatch assistance immediately."
        )

        briefing_text_hi = (
            f"नमस्ते, मुझे {location} पर आपातकालीन सहायता की आवश्यकता है। "
            f"पास का लैंडमार्क: {landmark}। "
            f"घटना: {emergency_type}। स्थिति: {injuries}। "
            f"कृपया तुरंत सहायता भेजें।"
        )

        return EmergencyCallBriefing(
            emergency_type=emergency_type,
            required_service=service,
            confirmed_location=location,
            nearby_landmark=landmark,
            number_of_people_affected=people_affected,
            known_injuries_or_hazards=injuries,
            incident_timing=timing,
            callback_number=callback,
            missing_information=missing,
            prepared_briefing_text=briefing_text,
            prepared_briefing_text_hi=briefing_text_hi,
            dial_target="112"
        )
