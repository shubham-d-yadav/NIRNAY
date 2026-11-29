import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

from app.core.config import settings
from app.core.rate_limit import check_rate_limit
from app.schemas.incident import (
    IncidentState,
    GuidanceResponse,
    EmergencyCallBriefing,
    DocumentDraft,
    IncidentType,
    UrgencyLevel
)
from app.services.incident_engine import IncidentEngine
from app.services.safety_engine import SafetyEngine
from app.services.redaction import PIIRedactor
from app.services.llm_understanding import LLMUnderstandingService
from app.services.document_generator import DocumentDraftGenerator
from app.db.incident_store import IncidentStore
from app.playbooks.registry import get_playbook

router = APIRouter()


class IncidentStartRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1500, description="Spoken or typed incident description")
    preferred_language: Optional[str] = Field(default="hi-IN", description="Default language preference")


class IncidentDetailRequest(BaseModel):
    detail: str = Field(..., min_length=1, max_length=1500, description="Additional details or clarification spoken/typed by user")


class IncidentClarifyRequest(BaseModel):
    answer: str = Field(..., min_length=1, max_length=1500, description="User answer to clarification question")
    resolved_type: Optional[str] = Field(default=None, description="Optional incident type if resolved via category")


class FactsUpdateRequest(BaseModel):
    facts: Dict[str, Any] = Field(..., description="Key-value pairs to update in confirmed facts")


class TranscriptCorrectRequest(BaseModel):
    corrected_text: str = Field(..., min_length=1, max_length=1500, description="Edited or corrected transcript")


def _apply_redaction_warning(guidance: GuidanceResponse, redacted_types: List[str], otp_risk: bool, cred_risk: bool) -> None:
    guidance.pii_redacted = bool(redacted_types)
    guidance.redacted_types = redacted_types
    if otp_risk or cred_risk:
        warn_en = "Never share your OTP, UPI PIN, password, or card details with anyone — not even callers claiming to be from your bank or police. "
        warn_hi = "कभी भी किसी को अपना OTP, UPI PIN, पासवर्ड या कार्ड नंबर न बताएं — चाहे कोई बैंक या पुलिस के नाम से कॉल करे। "
        warn_hinglish = "Kabhi kisi ko OTP, UPI PIN, password ya card number mat batayein — chahe koi bank ya police ban kar call kare. "
        guidance.message = warn_en + guidance.message
        guidance.message_hi = warn_hi + guidance.message_hi
        if guidance.message_hinglish:
            guidance.message_hinglish = warn_hinglish + guidance.message_hinglish
        if "otp" not in (guidance.spoken_message or "").lower() and "ओटीपी" not in (guidance.spoken_message or ""):
            guidance.spoken_message = warn_hinglish + (guidance.spoken_message or "")


@router.post("/start", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def start_incident(req: IncidentStartRequest):
    """
    Phase 1 Pipeline:
    1. Redact OTP, PIN, passwords, card/account numbers before LLM/DB/logs.
    2. Pre-LLM safety check + optional Gemini understanding (4s timeout + keyword fallback).
    3. Deterministic guidance generation & sanitized state persistence.
    """
    redaction = PIIRedactor.redact(req.text)
    clean_text = redaction.redacted_text

    llm_result, understanding_source = await LLMUnderstandingService.understand(clean_text)

    guidance = IncidentEngine.process_initial_statement(clean_text, req.preferred_language or "hi-IN")
    incident_id = str(uuid.uuid4())
    guidance.incident_id = incident_id
    guidance.understanding_source = understanding_source
    guidance.answer_mode = llm_result.mode
    if llm_result.danger and not guidance.requires_emergency_escalation:
        if llm_result.self_harm:
            guidance.requires_emergency_escalation = True
            guidance.self_harm_detected = True

    _apply_redaction_warning(
        guidance,
        redacted_types=redaction.redacted_types,
        otp_risk=redaction.otp_share_risk,
        cred_risk=redaction.credential_risk,
    )

    # Create persistent state using REDACTED text (never store raw OTP/PIN/password/card)
    state = IncidentState(
        incident_id=incident_id,
        incident_type=guidance.incident_type,
        urgency=guidance.urgency,
        preferred_language=req.preferred_language or "hi-IN",
        detected_language=guidance.detected_language,
        original_transcript=clean_text,
        confirmed_facts=guidance.confirmed_facts,
        uncertain_facts=guidance.uncertain_facts,
        current_step=1,
        completed_steps=[],
        next_action=guidance.next_action,
        source_references=guidance.source_references,
        timeline_events=guidance.timeline_events,
        photos=[],
        emotional_tone=guidance.emotional_tone or "neutral",
        temporal_state=guidance.temporal_state or "general",
        intent_category=guidance.intent_category or "unknown",
        previous_questions=guidance.previous_questions or [],
    )
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/next", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def next_step(incident_id: str):
    """
    Called when user taps 'हो गया, अगला' (Done, Next).
    Marks current step completed, logs timeline timestamp, advances to next step.
    """
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    guidance = IncidentEngine.advance_to_next_step(state)
    guidance.incident_id = incident_id
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/clarify", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def clarify_incident(incident_id: str, req: IncidentClarifyRequest):
    """
    Called when user responds to a clarification/triage question.
    Redacts secrets first, saves fact, updates incident type if needed, returns tailored guidance.
    """
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    redaction = PIIRedactor.redact(req.answer)
    guidance = IncidentEngine.handle_clarification(state, redaction.redacted_text, req.resolved_type)
    guidance.incident_id = incident_id
    _apply_redaction_warning(guidance, redaction.redacted_types, redaction.otp_share_risk, redaction.credential_risk)
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/detail", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def add_incident_detail(incident_id: str, req: IncidentDetailRequest):
    """
    Called when user taps '🎤 Ask or add details' and speaks or types extra information.
    Redacts secrets first, records confirmed facts, appends to timeline, returns updated guidance.
    """
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    redaction = PIIRedactor.redact(req.detail)
    guidance = IncidentEngine.add_user_detail(state, redaction.redacted_text)
    guidance.incident_id = incident_id
    _apply_redaction_warning(guidance, redaction.redacted_types, redaction.otp_share_risk, redaction.credential_risk)
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/correct", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def correct_incident_transcript(incident_id: str, req: TranscriptCorrectRequest):
    """Updates transcript or corrected fact cleanly after redacting PII while preserving conversation continuity."""
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    redaction = PIIRedactor.redact(req.corrected_text)
    guidance = IncidentEngine.correct_transcript(state, redaction.redacted_text)
    guidance.incident_id = incident_id
    _apply_redaction_warning(guidance, redaction.redacted_types, redaction.otp_share_risk, redaction.credential_risk)
    await IncidentStore.save_incident(state)
    return guidance


@router.post("/{incident_id}/photo", tags=["Incident Record"])
async def upload_photo(incident_id: str, file: UploadFile = File(...)):
    """
    Uploads evidence photograph (damage, document, screenshot, bill) to the incident record.
    """
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    upload_dir = "data/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    filename = f"{uuid.uuid4().hex[:8]}_{file.filename}"
    file_path = os.path.join(upload_dir, filename)

    contents = await file.read()
    with open(file_path, "wb") as f:
        f.write(contents)

    photo_url = f"/uploads/{filename}"
    updated_photos = await IncidentStore.add_photo(incident_id, photo_url)
    return {"message": "Photo uploaded successfully", "photos": updated_photos}


@router.patch("/{incident_id}/facts", tags=["Incident Record"])
async def update_incident_facts(incident_id: str, req: FactsUpdateRequest):
    """
    Edits confirmed facts on the incident record.
    """
    updated = await IncidentStore.update_facts(incident_id, req.facts)
    return {"message": "Facts updated successfully", "confirmed_facts": updated}


@router.get("/{incident_id}", response_model=GuidanceResponse, tags=["Incident Guidance"])
async def get_incident_status(incident_id: str):
    """
    Fetches live state, current step, timeline events, and photos for an incident.
    """
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    return IncidentEngine.get_incident_response(state)


@router.get("/{incident_id}/briefing", response_model=EmergencyCallBriefing, tags=["Safety"])
async def get_emergency_briefing(incident_id: str):
    """Generates an emergency 112 calling script using confirmed facts."""
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    return SafetyEngine.generate_emergency_briefing(
        state.confirmed_facts,
        state.uncertain_facts
    )


@router.get("/{incident_id}/draft/{draft_type}", response_model=DocumentDraft, tags=["Documents"])
async def get_document_draft(incident_id: str, draft_type: str):
    """Generates an official complaint / dispute draft letter with placeholders."""
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    if draft_type in ["bank_dispute", "bank"] or state.incident_type == IncidentType.FINANCIAL_FRAUD:
        return DocumentDraftGenerator.generate_bank_dispute_letter(state.confirmed_facts)
    else:
        return DocumentDraftGenerator.generate_lost_phone_report(state.confirmed_facts)


@router.get("/history/all", tags=["History"])
async def get_history():
    """Lists all saved incident history records."""
    return await IncidentStore.list_all_incidents()


@router.delete("/history/clear", tags=["History"])
async def clear_all_history():
    """Clears all stored incident records."""
    count = await IncidentStore.clear_all_incidents()
    return {"message": f"Cleared {count} incidents successfully."}


@router.delete("/{incident_id}", tags=["History"])
async def delete_incident_record(incident_id: str):
    """Deletes a specific incident history record."""
    success = await IncidentStore.delete_incident(incident_id)
    if not success:
        raise HTTPException(status_code=404, detail="Incident not found.")
    return {"message": "Incident deleted successfully.", "incident_id": incident_id}
