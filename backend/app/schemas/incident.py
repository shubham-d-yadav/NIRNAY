import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class IncidentType(str, Enum):
    FINANCIAL_FRAUD = "financial_fraud"
    LOST_PHONE = "lost_phone"
    ROAD_ACCIDENT = "road_accident"
    DEVICE_LOCKOUT = "device_lockout"
    CYBER_HARASSMENT = "cyber_harassment"
    LOST_DOCUMENTS = "lost_documents"
    MEDICAL_EMERGENCY = "medical_emergency"
    GENERAL_GUIDANCE = "general_guidance"
    UNKNOWN = "unknown"


class UrgencyLevel(str, Enum):
    EMERGENCY = "emergency"
    URGENT = "urgent"
    NORMAL = "normal"
    UNCLEAR = "unclear"


class EmotionalTone(str, Enum):
    CALM = "calm"
    DISTRESSED = "distressed"
    ANXIOUS = "anxious"
    FRUSTRATED = "frustrated"
    SAD = "sad"
    HAPPY = "happy"
    PLAYFUL = "playful"
    NEUTRAL = "neutral"


class TemporalState(str, Enum):
    HAPPENING_NOW = "happening_now"
    PAST_EVENT = "past_event"
    RESOLVED = "resolved"
    HYPOTHETICAL = "hypothetical"
    GENERAL = "general"


class SpeechStyle(str, Enum):
    EMERGENCY = "emergency"
    STRESSFUL = "stressful"
    INFORMATIONAL = "informational"
    HAPPY = "happy"
    CASUAL = "casual"
    HUMOROUS = "humorous"
    SAD_FRUSTRATED = "sad_frustrated"
    CALM = "calm"


class IntentCategory(str, Enum):
    GREETING_CASUAL = "greeting_casual"
    CELEBRATION_GOOD_NEWS = "celebration_good_news"
    JOKE_OR_PLAYFUL = "joke_or_playful"
    SARCASM_OR_IRONY = "sarcasm_or_irony"
    FRUSTRATION_OR_SADNESS = "frustration_or_sadness"
    META_FEEDBACK_CORRECTION = "meta_feedback_correction"
    WELLBEING_SUPPORT = "wellbeing_support"
    PHYSICAL_CHECK_IN = "physical_check_in"
    PAST_INCIDENT_DISCUSSION = "past_incident_discussion"
    RESOLVED_ISSUE = "resolved_issue"
    GENERAL_INFORMATION_QUERY = "general_information_query"
    UNCLEAR_OR_AMBIGUOUS = "unclear_or_ambiguous"
    NOISE_OR_GARBAGE = "noise_or_garbage"
    FINANCIAL_FRAUD = "financial_fraud"
    LOST_PHONE = "lost_phone"
    ROAD_ACCIDENT = "road_accident"
    MEDICAL_EMERGENCY = "medical_emergency"
    DEVICE_LOCKOUT = "device_lockout"
    CYBER_HARASSMENT = "cyber_harassment"
    LOST_DOCUMENTS = "lost_documents"


class SpeechContextAnalysis(BaseModel):
    original_transcript: str
    normalized_transcript: str
    transcript_valid: bool = True
    transcript_issue: Optional[str] = None
    detected_language: str = "hi-IN"
    intent: IntentCategory = IntentCategory.UNCLEAR_OR_AMBIGUOUS
    incident_type: IncidentType = IncidentType.UNKNOWN
    emotional_tone: EmotionalTone = EmotionalTone.NEUTRAL
    urgency_level: UrgencyLevel = UrgencyLevel.NORMAL
    temporal_state: TemporalState = TemporalState.GENERAL
    confidence: float = 0.85
    extracted_entities: Dict[str, Any] = Field(default_factory=dict)
    context_facets: Dict[str, str] = Field(default_factory=dict)
    uncertain_segments: Dict[str, str] = Field(default_factory=dict)
    clarification_reason: Optional[str] = None


class ResponseValidationResult(BaseModel):
    passed: bool = True
    issues: List[str] = Field(default_factory=list)
    speech_style: SpeechStyle = SpeechStyle.CALM
    speech_rate: str = "-4%"
    spoken_text_sanitized: str = ""


class LLMFacts(BaseModel):
    injured: Optional[bool] = None
    money_lost: Optional[bool] = None
    phone_os: Optional[str] = None


class LLMUnderstanding(BaseModel):
    mode: Literal["playbook", "general", "chat"] = "general"
    incident: Literal["road_accident", "phone_theft", "upi_fraud", "other", "none"] = "none"
    danger: bool = False
    self_harm: bool = False
    emotion: Literal["panic", "worried", "angry", "calm", "joking"] = "calm"
    facts: LLMFacts = Field(default_factory=LLMFacts)
    intent: Literal["new_problem", "answer", "next", "repeat", "cant_do", "correction", "stop"] = "new_problem"
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    reply: str = ""
    spoken_reply: str = ""
    question: str = ""


class SupportedLanguage(str, Enum):
    HINDI = "hi-IN"
    MARATHI = "mr-IN"
    BENGALI = "bn-IN"
    TAMIL = "ta-IN"
    GUJARATI = "gu-IN"
    ENGLISH = "en-IN"


class PlaybookStep(BaseModel):
    step_number: int
    title: str
    title_hi: str
    title_hinglish: Optional[str] = None
    title_mr: Optional[str] = None
    title_bn: Optional[str] = None
    title_ta: Optional[str] = None
    title_gu: Optional[str] = None

    instruction: str
    instruction_hi: str
    instruction_hinglish: Optional[str] = None
    instruction_mr: Optional[str] = None
    instruction_bn: Optional[str] = None
    instruction_ta: Optional[str] = None
    instruction_gu: Optional[str] = None

    spoken: Optional[str] = None
    spoken_hi: Optional[str] = None
    spoken_hinglish: Optional[str] = None
    spoken_mr: Optional[str] = None
    spoken_bn: Optional[str] = None
    spoken_ta: Optional[str] = None
    spoken_gu: Optional[str] = None

    safety_warning: Optional[str] = None
    safety_warning_hi: Optional[str] = None
    safety_warning_hinglish: Optional[str] = None
    safety_warning_mr: Optional[str] = None
    safety_warning_bn: Optional[str] = None
    safety_warning_ta: Optional[str] = None
    safety_warning_gu: Optional[str] = None

    source_info: str = "Unreviewed guidance  -  official portal reference"
    stuck_alternative: str = "Contact relevant official department in person."
    stuck_alternative_hi: str = "संबंधित विभाग से व्यक्तिगत रूप से संपर्क करें।"
    stuck_alternative_hinglish: Optional[str] = None
    stuck_alternative_mr: Optional[str] = None
    stuck_alternative_bn: Optional[str] = None
    stuck_alternative_ta: Optional[str] = None
    stuck_alternative_gu: Optional[str] = None

    action_type: str = "guidance"
    call_label: Optional[str] = None
    call_number: Optional[str] = None
    official_helpline: Optional[str] = None
    portal_url: Optional[str] = None
    warning_note: Optional[str] = None
    description: Optional[str] = None


class SourceReference(BaseModel):
    name: str
    url: str
    last_verified: str
    description: str
    is_official_gov: bool = True


class TimelineEvent(BaseModel):
    timestamp_formatted: str
    description: str
    description_hi: str
    description_hinglish: Optional[str] = None
    description_mr: Optional[str] = None
    description_bn: Optional[str] = None
    description_ta: Optional[str] = None
    description_gu: Optional[str] = None
    step_number: Optional[int] = None


class IncidentState(BaseModel):
    incident_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    incident_type: IncidentType = IncidentType.UNKNOWN
    urgency: UrgencyLevel = UrgencyLevel.NORMAL
    preferred_language: str = "hi-IN"
    detected_language: str = "hi-IN"
    original_transcript: str = ""
    confirmed_facts: Dict[str, Any] = Field(default_factory=dict)
    uncertain_facts: Dict[str, Any] = Field(default_factory=dict)
    missing_details: List[str] = Field(default_factory=list)
    current_step: int = 1
    completed_steps: List[int] = Field(default_factory=list)
    next_action: Optional[str] = None
    source_references: List[SourceReference] = Field(default_factory=list)
    timeline_events: List[TimelineEvent] = Field(default_factory=list)
    photos: List[str] = Field(default_factory=list)
    emotional_tone: EmotionalTone = EmotionalTone.NEUTRAL
    temporal_state: TemporalState = TemporalState.GENERAL
    intent_category: str = "unknown"
    previous_questions: List[str] = Field(default_factory=list)
    user_answers: List[Dict[str, str]] = Field(default_factory=list)
    corrections: List[Dict[str, str]] = Field(default_factory=list)
    owner_session_hash: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class GuidanceResponse(BaseModel):
    message: str
    message_hi: str
    message_hinglish: Optional[str] = None
    message_mr: Optional[str] = None
    message_bn: Optional[str] = None
    message_ta: Optional[str] = None
    message_gu: Optional[str] = None

    spoken_message: str
    incident_id: str
    incident_type: IncidentType
    urgency: UrgencyLevel
    detected_language: str = "hi-IN"
    confirmed_facts: Dict[str, Any] = Field(default_factory=dict)
    uncertain_facts: Dict[str, Any] = Field(default_factory=dict)

    intent_category: Optional[str] = None
    emotional_tone: Optional[str] = None
    temporal_state: Optional[str] = None
    confidence: Optional[float] = None
    speech_style: str = "calm"
    speech_rate: str = "-4%"
    recommended_voice: Optional[str] = None
    uncertain_segments: Dict[str, str] = Field(default_factory=dict)
    previous_questions: List[str] = Field(default_factory=list)
    corrections: List[Dict[str, str]] = Field(default_factory=list)
    validation_passed: bool = True
    answer_mode: str = "playbook"
    mode_label: Optional[str] = None
    self_harm_detected: bool = False
    pii_redacted: bool = False
    redacted_types: List[str] = Field(default_factory=list)
    understanding_source: str = "fallback"
    reviewed_by: Optional[str] = None
    guidance_status_label: str = "Unreviewed guidance"

    question: Optional[str] = None
    question_hi: Optional[str] = None
    question_hinglish: Optional[str] = None
    question_mr: Optional[str] = None
    question_bn: Optional[str] = None
    question_ta: Optional[str] = None
    question_gu: Optional[str] = None

    next_action: Optional[str] = None
    next_action_hi: Optional[str] = None
    next_action_hinglish: Optional[str] = None
    next_action_mr: Optional[str] = None
    next_action_bn: Optional[str] = None
    next_action_ta: Optional[str] = None
    next_action_gu: Optional[str] = None

    clarification_needed: bool = False
    clarification_options: List[str] = Field(default_factory=list)
    clarification_options_localized: Dict[str, List[str]] = Field(default_factory=dict)

    source_references: List[SourceReference] = Field(default_factory=list)
    requires_confirmation: bool = False
    requires_emergency_escalation: bool = False
    current_step: int = 1
    total_steps: int = 4
    current_step_data: Optional[PlaybookStep] = None
    completed_steps: List[int] = Field(default_factory=list)
    playbook_steps: List[PlaybookStep] = Field(default_factory=list)
    timeline_events: List[TimelineEvent] = Field(default_factory=list)
    photos: List[str] = Field(default_factory=list)


class EmergencyCallBriefing(BaseModel):
    emergency_type: str
    required_service: str
    confirmed_location: str
    nearby_landmark: str
    number_of_people_affected: str
    known_injuries_or_hazards: str
    incident_timing: str
    callback_number: str
    missing_information: List[str] = Field(default_factory=list)
    prepared_briefing_text: str
    prepared_briefing_text_hi: str
    dial_target: str = "112"


class DocumentDraft(BaseModel):
    document_type: str
    title: str
    title_hi: str
    watermark: str = "Draft  -  Review before submission"
    recipient: str
    subject: str
    body: str
    confirmed_data_used: Dict[str, Any] = Field(default_factory=dict)
    placeholders_remaining: List[str] = Field(default_factory=list)
