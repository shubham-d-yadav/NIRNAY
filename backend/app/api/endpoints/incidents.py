import os
import uuid
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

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
from app.services.document_generator import DocumentDraftGenerator
from app.db.incident_store import IncidentStore
from app.playbooks.registry import get_playbook

router = APIRouter()


class IncidentStartRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Spoken or typed incident description")
    preferred_language: Optional[str] = Field(default="hi-IN", description="Default language preference")


class IncidentDetailRequest(BaseModel):
    detail: str = Field(..., min_length=1, description="Additional details or clarification spoken/typed by user")


class IncidentClarifyRequest(BaseModel):
    answer: str = Field(..., min_length=1, description="User answer to clarification question")
    resolved_type: Optional[str] = Field(default=None, description="Optional incident type if resolved via category")


class FactsUpdateRequest(BaseModel):
    facts: Dict[str, Any] = Field(..., description="Key-value pairs to update in confirmed facts")


@router.post("/start", response_model=GuidanceResponse, tags=["Incident Guidance"])
async def start_incident(req: IncidentStartRequest):
    """
    Ingests initial voice transcript, auto-detects language, classifies incident,
    initializes incident state with timeline, and returns Step 1 guidance.
    """
    guidance = IncidentEngine.process_initial_statement(req.text, req.preferred_language or "hi-IN")
    incident_id = str(uuid.uuid4())
    guidance.incident_id = incident_id

    # Create persistent state
    state = IncidentState(
        incident_id=incident_id,
        incident_type=guidance.incident_type,
        urgency=guidance.urgency,
        preferred_language=req.preferred_language or "hi-IN",
        detected_language=guidance.detected_language,
        original_transcript=req.text,
        confirmed_facts=guidance.confirmed_facts,
        uncertain_facts=guidance.uncertain_facts,
        current_step=1,
        completed_steps=[],
        next_action=guidance.next_action,
        source_references=guidance.source_references,
        timeline_events=guidance.timeline_events,
        photos=[]
    )
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/next", response_model=GuidanceResponse, tags=["Incident Guidance"])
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


@router.post("/{incident_id}/clarify", response_model=GuidanceResponse, tags=["Incident Guidance"])
async def clarify_incident(incident_id: str, req: IncidentClarifyRequest):
    """
    Called when user responds to a clarification/triage question.
    Saves fact, updates incident type if needed, returns tailored Step 1 guidance.
    """
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    guidance = IncidentEngine.handle_clarification(state, req.answer, req.resolved_type)
    guidance.incident_id = incident_id
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/detail", response_model=GuidanceResponse, tags=["Incident Guidance"])
async def add_incident_detail(incident_id: str, req: IncidentDetailRequest):
    """
    Called when user taps '🎤 Ask or add details' and speaks or types extra information.
    Records confirmed facts, appends to timeline, returns updated guidance.
    """
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    guidance = IncidentEngine.add_user_detail(state, req.detail)
    guidance.incident_id = incident_id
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

    playbook = get_playbook(state.incident_type)
    playbook_steps = playbook.ordered_steps if playbook else []
    current_step_obj = playbook_steps[state.current_step - 1] if state.current_step <= len(playbook_steps) else None

    return GuidanceResponse(
        message=current_step_obj.instruction if current_step_obj else "Review your record.",
        message_hi=current_step_obj.instruction_hi if current_step_obj else "अपना रिकॉर्ड देखें।",
        spoken_message=current_step_obj.instruction_hi if state.detected_language in ["hi-IN", "mr-IN"] else (current_step_obj.instruction if current_step_obj else ""),
        incident_id=state.incident_id,
        incident_type=state.incident_type,
        urgency=state.urgency,
        detected_language=state.detected_language,
        confirmed_facts=state.confirmed_facts,
        uncertain_facts=state.uncertain_facts,
        next_action=current_step_obj.title if current_step_obj else None,
        next_action_hi=current_step_obj.title_hi if current_step_obj else None,
        source_references=playbook.sources if playbook else [],
        requires_confirmation=False,
        requires_emergency_escalation=(state.incident_type == IncidentType.ROAD_ACCIDENT),
        current_step=state.current_step,
        total_steps=len(playbook_steps),
        current_step_data=current_step_obj,
        completed_steps=state.completed_steps,
        playbook_steps=playbook_steps,
        timeline_events=state.timeline_events,
        photos=state.photos
    )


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
