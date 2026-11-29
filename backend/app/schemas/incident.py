from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
import uuid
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


class SupportedLanguage(str, Enum):
    HINDI = "hi-IN"
    MARATHI = "mr-IN"
    BENGALI = "bn-IN"
    TAMIL = "ta-IN"
    ENGLISH = "en-IN"


class PlaybookStep(BaseModel):
    step_number: int
    title: str
    title_hi: str
    title_hinglish: Optional[str] = None
    title_mr: Optional[str] = None
    title_bn: Optional[str] = None
    title_ta: Optional[str] = None

    instruction: str
    instruction_hi: str
    instruction_hinglish: Optional[str] = None
    instruction_mr: Optional[str] = None
    instruction_bn: Optional[str] = None
    instruction_ta: Optional[str] = None

    safety_warning: Optional[str] = None
    safety_warning_hi: Optional[str] = None
    safety_warning_hinglish: Optional[str] = None
    safety_warning_mr: Optional[str] = None
    safety_warning_bn: Optional[str] = None
    safety_warning_ta: Optional[str] = None

    source_info: str = "Verified Government & Regulatory Source"
    stuck_alternative: str = "Contact relevant official department in person."
    stuck_alternative_hi: str = "संबंधित विभाग से व्यक्तिगत रूप से संपर्क करें।"
    stuck_alternative_hinglish: Optional[str] = None
    stuck_alternative_mr: Optional[str] = None
    stuck_alternative_bn: Optional[str] = None
    stuck_alternative_ta: Optional[str] = None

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
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class GuidanceResponse(BaseModel):
    message: str
    message_hi: str
    message_hinglish: Optional[str] = None
    message_mr: Optional[str] = None
    message_bn: Optional[str] = None
    message_ta: Optional[str] = None

    spoken_message: str
    incident_id: str
    incident_type: IncidentType
    urgency: UrgencyLevel
    detected_language: str = "hi-IN"
    confirmed_facts: Dict[str, Any] = Field(default_factory=dict)
    uncertain_facts: Dict[str, Any] = Field(default_factory=dict)

    question: Optional[str] = None
    question_hi: Optional[str] = None
    question_hinglish: Optional[str] = None
    question_mr: Optional[str] = None
    question_bn: Optional[str] = None
    question_ta: Optional[str] = None

    next_action: Optional[str] = None
    next_action_hi: Optional[str] = None
    next_action_hinglish: Optional[str] = None
    next_action_mr: Optional[str] = None
    next_action_bn: Optional[str] = None
    next_action_ta: Optional[str] = None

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
    watermark: str = "Draft — Review before submission"
    recipient: str
    subject: str
    body: str
    confirmed_data_used: Dict[str, Any] = Field(default_factory=dict)
    placeholders_remaining: List[str] = Field(default_factory=list)
