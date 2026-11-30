import re
from typing import List, Tuple

from app.schemas.incident import (
    EmotionalTone,
    GuidanceResponse,
    IncidentType,
    ResponseValidationResult,
    SpeechContextAnalysis,
    SpeechStyle,
    UrgencyLevel,
)


class ResponseValidationService:
    """
    Pre-speech and pre-delivery safety & naturalness validation gate.
    Ensures:
    1. NIRNAY never claims it executed real-world calls/actions on user's behalf.
    2. Spoken text matches visible response meaning without robotic markup/raw URLs/JSON.
    3. Speech pacing & style adapt appropriately to user state (emergency vs casual vs frustrated vs happy).
    """

    FORBIDDEN_FALSE_CLAIMS = [
        "i have called 112",
        "we have called 112",
        "maine 112 par call kar diya",
        "i froze your account",
        "we blocked your sim",
        "ambulance has been dispatched by us",
    ]

    @classmethod
    def select_speech_style(
        cls,
        urgency: UrgencyLevel,
        incident_type: IncidentType,
        emotional_tone: EmotionalTone,
        intent_value: str,
    ) -> Tuple[SpeechStyle, str]:
        """Determines appropriate vocal pacing and style metadata for neural TTS."""
        if urgency == UrgencyLevel.EMERGENCY or incident_type in (
            IncidentType.ROAD_ACCIDENT,
            IncidentType.MEDICAL_EMERGENCY,
        ):
            return SpeechStyle.EMERGENCY, "-2%"

        if intent_value == "celebration_good_news" or emotional_tone == EmotionalTone.HAPPY:
            return SpeechStyle.HAPPY, "+2%"

        if intent_value in ("joke_or_playful",) or emotional_tone == EmotionalTone.PLAYFUL:
            return SpeechStyle.HUMOROUS, "+0%"

        if intent_value in ("frustration_or_sadness", "sarcasm_or_irony") or emotional_tone in (
            EmotionalTone.SAD,
            EmotionalTone.FRUSTRATED,
        ):
            return SpeechStyle.SAD_FRUSTRATED, "-7%"

        if urgency == UrgencyLevel.URGENT or emotional_tone in (EmotionalTone.DISTRESSED, EmotionalTone.ANXIOUS):
            return SpeechStyle.STRESSFUL, "-6%"

        if intent_value == "general_information_query":
            return SpeechStyle.INFORMATIONAL, "-3%"

        if intent_value in ("greeting_casual", "past_incident_discussion", "resolved_issue"):
            return SpeechStyle.CASUAL, "-3%"

        return SpeechStyle.CALM, "-4%"

    @classmethod
    def sanitize_for_speech(cls, text: str, lang_key: str = "hinglish") -> str:
        """Converts displayed guidance into natural, human-friendly spoken sentences."""
        if not text:
            return ""
        spoken = text.strip()

        # Replace raw URLs with spoken portal phrasing
        portal_word = {
            "hi": "आधिकारिक वेबसाइट",
            "mr": "अधिकृत पोर्टल",
            "bn": "অফিশিয়াল পোর্টাল",
            "ta": "அதிகாரப்பூர்வ இணையதளம்",
            "gu": "અધિકૃત વેબસાઇટ",
            "en": "the official portal",
        }.get(lang_key, "official portal")
        spoken = re.sub(r"https?://\S+", portal_word, spoken)

        # Remove robotic step headers & markdown formatting
        spoken = re.sub(r"(?i)\bstep\s*\d+\s*[:\-–]\s*", "", spoken)
        spoken = re.sub(r"[*_`#>\[\]]+", "", spoken)
        # Improve helpline number pronunciation clarity (e.g. 1930 -> 1 9 3 0 or steady digits)
        spoken = re.sub(r"\s*\|\s*", ", ", spoken)
        spoken = re.sub(r"\s{2,}", " ", spoken).strip()
        return spoken

    @classmethod
    def validate(
        cls,
        response: GuidanceResponse,
        analysis: SpeechContextAnalysis,
        lang_key: str = "hinglish",
    ) -> ResponseValidationResult:
        issues: List[str] = []
        raw_spoken = response.spoken_message or response.message_hinglish or response.message

        lower_all = " ".join([
            response.message or "",
            response.message_hi or "",
            response.message_hinglish or "",
            raw_spoken,
        ]).lower()

        for claim in cls.FORBIDDEN_FALSE_CLAIMS:
            if claim in lower_all:
                issues.append(f"Forbidden false action claim detected: {claim}")

        # Ensure spoken message is never empty when response has text
        sanitized = cls.sanitize_for_speech(raw_spoken, lang_key=lang_key)
        if not sanitized:
            sanitized = cls.sanitize_for_speech(response.message, lang_key=lang_key)
            issues.append("Empty spoken message replaced with validated guidance text")

        # Keep critical emergency instruction intact
        if response.requires_emergency_escalation and "112" not in sanitized:
            if lang_key in ("hi", "mr"):
                sanitized = "तुरंत 112 पर कॉल करें। " + sanitized
            else:
                sanitized = "Please call 112 first if anyone is hurt. " + sanitized

        style, rate = cls.select_speech_style(
            urgency=response.urgency,
            incident_type=response.incident_type,
            emotional_tone=analysis.emotional_tone,
            intent_value=analysis.intent.value,
        )

        return ResponseValidationResult(
            passed=len(issues) == 0,
            issues=issues,
            speech_style=style,
            speech_rate=rate,
            spoken_text_sanitized=sanitized,
        )
