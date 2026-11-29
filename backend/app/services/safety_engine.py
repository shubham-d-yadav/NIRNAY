import re
from typing import Dict, Any, List
from app.schemas.incident import UrgencyLevel, EmergencyCallBriefing


class SafetyEngine:
    """
    Emergency Safety Engine.
    Detects immediate life-threatening situations, triggers priority 112 escalation,
    and formats concise Emergency Call Briefings using confirmed facts only.
    """

    DANGER_KEYWORDS = [
        "injured", "injury", "blood", "bleeding", "chot", "ghayal", "unconscious",
        "accident", "fire", "aag", "trapped", "danger", "hazard", "attack",
        "hit and run", "severe", "ambulance", "police",
        "अपघात", "दुर्घटना", "जखमी", "घायल", "रक्त", "खून", "आग", "गंभीर",
        "விபத்து", "காயம்", "রক্ত", "দুর্ঘটনা"
    ]

    MANDATORY_EMERGENCY_PROMPT = (
        "If someone is in immediate danger, call India's emergency number 112 now. "
        "Do not wait for this application."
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
