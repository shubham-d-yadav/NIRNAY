import hashlib
import hmac
import os
import secrets
import uuid
from fastapi import APIRouter, Cookie, Depends, Header, HTTPException, Response, UploadFile, File, Form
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


def _hash_session_token(token: str) -> str:
    return hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        token.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def _valid_session_token(token: Optional[str]) -> Optional[str]:
    clean = (token or "").strip()
    return clean if len(clean) >= 16 else None


def _pick_session_token(
    x_nirnay_session: Optional[str],
    nirnay_session: Optional[str],
) -> Optional[str]:
    # Explicit per-browser header takes precedence over cookie
    return _valid_session_token(x_nirnay_session) or _valid_session_token(nirnay_session)


async def _require_owned_incident(
    incident_id: str,
    x_nirnay_session: Optional[str],
    nirnay_session: Optional[str] = None,
) -> IncidentState:
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")
    token = _pick_session_token(x_nirnay_session, nirnay_session)
    if (
        not token
        or not state.owner_session_hash
        or not hmac.compare_digest(_hash_session_token(token), state.owner_session_hash)
    ):
        raise HTTPException(status_code=403, detail="Not authorized for this incident session.")
    return state


@router.post("/start", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def start_incident(
    req: IncidentStartRequest,
    response: Response,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """
    Phase 1 Pipeline:
    1. Redact OTP, PIN, passwords, card/account numbers before LLM/DB/logs.
    2. Pre-LLM safety check + optional Gemini understanding (4s timeout + keyword fallback).
    3. Deterministic guidance generation & sanitized state persistence.
    """
    redaction = PIIRedactor.redact(req.text)
    clean_text = redaction.redacted_text

    llm_result, understanding_source = await LLMUnderstandingService.understand(clean_text)

    guidance = IncidentEngine.process_initial_statement(
        clean_text,
        req.preferred_language or "hi-IN",
        llm_understanding=llm_result,
    )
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
    token = _pick_session_token(x_nirnay_session, nirnay_session)
    if not token:
        token = secrets.token_urlsafe(24)
        response.set_cookie(
            key="nirnay_session",
            value=token,
            httponly=True,
            samesite="lax",
            path="/",
        )
    owner_hash = _hash_session_token(token)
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
        owner_session_hash=owner_hash,
    )
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/next", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def next_step(
    incident_id: str,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """
    Called when user taps 'हो गया, अगला' (Done, Next).
    Marks current step completed, logs timeline timestamp, advances to next step.
    """
    state = await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)

    guidance = IncidentEngine.advance_to_next_step(state)
    guidance.incident_id = incident_id
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/clarify", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def clarify_incident(
    incident_id: str,
    req: IncidentClarifyRequest,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """
    Called when user responds to a clarification/triage question.
    Redacts secrets first, saves fact, updates incident type if needed, returns tailored guidance.
    """
    state = await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)

    redaction = PIIRedactor.redact(req.answer)
    guidance = IncidentEngine.handle_clarification(state, redaction.redacted_text, req.resolved_type)
    guidance.incident_id = incident_id
    _apply_redaction_warning(guidance, redaction.redacted_types, redaction.otp_share_risk, redaction.credential_risk)
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/detail", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def add_incident_detail(
    incident_id: str,
    req: IncidentDetailRequest,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """
    Called when user taps '🎤 Ask or add details' and speaks or types extra information.
    Redacts secrets first, records confirmed facts, appends to timeline, returns updated guidance.
    """
    state = await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)

    redaction = PIIRedactor.redact(req.detail)
    guidance = IncidentEngine.add_user_detail(state, redaction.redacted_text)
    guidance.incident_id = incident_id
    _apply_redaction_warning(guidance, redaction.redacted_types, redaction.otp_share_risk, redaction.credential_risk)
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/correct", response_model=GuidanceResponse, dependencies=[Depends(check_rate_limit)], tags=["Incident Guidance"])
async def correct_incident_transcript(
    incident_id: str,
    req: TranscriptCorrectRequest,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """Updates transcript or corrected fact cleanly after redacting PII while preserving conversation continuity."""
    state = await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)

    redaction = PIIRedactor.redact(req.corrected_text)
    guidance = IncidentEngine.correct_transcript(state, redaction.redacted_text)
    guidance.incident_id = incident_id
    _apply_redaction_warning(guidance, redaction.redacted_types, redaction.otp_share_risk, redaction.credential_risk)
    await IncidentStore.save_incident(state)
    return guidance


@router.post("/{incident_id}/photo", tags=["Incident Record"])
async def upload_photo(
    incident_id: str,
    file: UploadFile = File(...),
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """
    Uploads evidence photograph (damage, document, screenshot, bill) to the incident record.
    """
    await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)

    upload_dir = "data/uploads"
    os.makedirs(upload_dir, exist_ok=True)
    safe_name = os.path.basename(file.filename or "evidence.bin").replace("..", "")
    filename = f"{uuid.uuid4().hex[:8]}_{safe_name}"
    file_path = os.path.join(upload_dir, filename)

    contents = await file.read()
    with open(file_path, "wb") as f:
        f.write(contents)

    photo_url = f"/uploads/{filename}"
    updated_photos = await IncidentStore.add_photo(incident_id, photo_url)
    return {"message": "Photo uploaded successfully", "photos": updated_photos}


@router.patch("/{incident_id}/facts", tags=["Incident Record"])
async def update_incident_facts(
    incident_id: str,
    req: FactsUpdateRequest,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """
    Edits confirmed facts on the incident record (PII redacted before storage).
    """
    await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)
    sanitized_facts = {
        k: (PIIRedactor.redact(v).redacted_text if isinstance(v, str) else v)
        for k, v in req.facts.items()
    }
    updated = await IncidentStore.update_facts(incident_id, sanitized_facts)
    return {"message": "Facts updated successfully", "confirmed_facts": updated}


@router.get("/{incident_id}", response_model=GuidanceResponse, tags=["Incident Guidance"])
async def get_incident_status(
    incident_id: str,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """
    Fetches live state, current step, timeline events, and photos for an owned incident.
    """
    state = await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)

    return IncidentEngine.get_incident_response(state)


@router.get("/{incident_id}/briefing", response_model=EmergencyCallBriefing, tags=["Safety"])
async def get_emergency_briefing(
    incident_id: str,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """Generates an emergency 112 calling script using confirmed facts."""
    state = await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)

    return SafetyEngine.generate_emergency_briefing(
        state.confirmed_facts,
        state.uncertain_facts
    )


@router.get("/{incident_id}/draft/{draft_type}", response_model=DocumentDraft, tags=["Documents"])
async def get_document_draft(
    incident_id: str,
    draft_type: str,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """Generates an official complaint / dispute draft letter with placeholders."""
    state = await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)

    if draft_type in ["bank_dispute", "bank"] or state.incident_type == IncidentType.FINANCIAL_FRAUD:
        return DocumentDraftGenerator.generate_bank_dispute_letter(state.confirmed_facts)
    else:
        return DocumentDraftGenerator.generate_lost_phone_report(state.confirmed_facts)


@router.get("/history/all", tags=["History"])
async def get_history(
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """Session-scoped history only; never exposes another browser's incidents."""
    token = _pick_session_token(x_nirnay_session, nirnay_session)
    if not token:
        raise HTTPException(status_code=403, detail="Session token required; history is kept per browser.")
    return await IncidentStore.list_incidents_for_session(_hash_session_token(token))


@router.delete("/history/clear", tags=["History"])
async def clear_all_history(
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """Clears stored incident records for the calling browser session only."""
    token = _pick_session_token(x_nirnay_session, nirnay_session)
    if not token:
        raise HTTPException(status_code=403, detail="Session token required to clear session history.")
    count = await IncidentStore.clear_incidents_for_session(_hash_session_token(token))
    return {"message": f"Cleared {count} session incidents successfully."}


@router.delete("/{incident_id}", tags=["History"])
async def delete_incident_record(
    incident_id: str,
    x_nirnay_session: Optional[str] = Header(default=None, alias="X-Nirnay-Session"),
    nirnay_session: Optional[str] = Cookie(default=None),
):
    """Deletes a specific incident history record owned by the calling browser session."""
    await _require_owned_incident(incident_id, x_nirnay_session, nirnay_session)
    success = await IncidentStore.delete_incident(incident_id)
    if not success:
        raise HTTPException(status_code=404, detail="Incident not found.")
    return {"message": "Incident deleted successfully.", "incident_id": incident_id}
