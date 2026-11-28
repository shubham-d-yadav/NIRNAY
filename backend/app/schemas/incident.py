from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field


class IncidentType(str, Enum):
    FINANCIAL_FRAUD = "financial_fraud"
    LOST_PHONE = "lost_phone"
    ROAD_ACCIDENT = "road_accident"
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
    description: str
    action_type: str = "guidance"
    official_helpline: Optional[str] = None
    portal_url: Optional[str] = None
    warning_note: Optional[str] = None


class SourceReference(BaseModel):
    name: str
    url: str
    last_verified: str
    description: str
    is_official_gov: bool = True


class IncidentState(BaseModel):
    incident_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    incident_type: IncidentType = IncidentType.UNKNOWN
    urgency: UrgencyLevel = UrgencyLevel.NORMAL
    preferred_language: str = "hi-IN"
    original_transcript: str = ""
    confirmed_facts: Dict[str, Any] = Field(default_factory=dict)
    uncertain_facts: Dict[str, Any] = Field(default_factory=dict)
    missing_details: List[str] = Field(default_factory=list)
    current_step: int = 0
    completed_steps: List[int] = Field(default_factory=list)
    next_action: Optional[str] = None
    source_references: List[SourceReference] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class GuidanceResponse(BaseModel):
    message: str
    spoken_message: str
    incident_id: str
    incident_type: IncidentType
    urgency: UrgencyLevel
    confirmed_facts: Dict[str, Any] = Field(default_factory=dict)
    uncertain_facts: Dict[str, Any] = Field(default_factory=dict)
    question: Optional[str] = None
    next_action: Optional[str] = None
    source_references: List[SourceReference] = Field(default_factory=list)
    requires_confirmation: bool = False
    requires_emergency_escalation: bool = False
    current_step: int = 0
    total_steps: int = 0
    completed_steps: List[int] = Field(default_factory=list)
    playbook_steps: List[PlaybookStep] = Field(default_factory=list)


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
    dial_target: str = "112"


class DocumentDraft(BaseModel):
    document_type: str
    title: str
    watermark: str = "Draft — Review before submission"
    recipient: str
    subject: str
    body: str
    confirmed_data_used: Dict[str, Any] = Field(default_factory=dict)
    placeholders_remaining: List[str] = Field(default_factory=list)
