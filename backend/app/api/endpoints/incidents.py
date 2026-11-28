import uuid
from fastapi import APIRouter, HTTPException, Depends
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
    text: str = Field(..., min_length=2, description="Spoken or typed incident description")
    preferred_language: str = Field(default="hi-IN", description="Selected interface / speech language")


class IncidentReplyRequest(BaseModel):
    reply: str = Field(..., min_length=1, description="User follow-up answer or confirmation")


@router.post("/start", response_model=GuidanceResponse, tags=["Incident Guidance"])
async def start_incident(req: IncidentStartRequest):
    """
    Ingests initial voice transcript, classifies incident, assesses urgency,
    initializes incident state, and returns the first question or safety instruction.
    """
    guidance = IncidentEngine.process_initial_statement(req.text, req.preferred_language)
    incident_id = str(uuid.uuid4())
    guidance.incident_id = incident_id

    # Create persistent state
    state = IncidentState(
        incident_id=incident_id,
        incident_type=guidance.incident_type,
        urgency=guidance.urgency,
        preferred_language=req.preferred_language,
        original_transcript=req.text,
        confirmed_facts=guidance.confirmed_facts,
        uncertain_facts=guidance.uncertain_facts,
        current_step=guidance.current_step,
        completed_steps=[],
        next_action=guidance.next_action,
        source_references=guidance.source_references
    )
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/reply", response_model=GuidanceResponse, tags=["Incident Guidance"])
async def reply_to_incident(incident_id: str, req: IncidentReplyRequest):
    """
    Accepts user answer to the previous question, extracts confirmed facts,
    and returns the next step-by-step guidance.
    """
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    guidance = IncidentEngine.advance_conversation(state, req.reply)
    guidance.incident_id = incident_id
    guidance.completed_steps = state.completed_steps

    # Update persisted state
    state.current_step = guidance.current_step
    state.confirmed_facts = guidance.confirmed_facts
    state.uncertain_facts = guidance.uncertain_facts
    state.next_action = guidance.next_action
    await IncidentStore.save_incident(state)

    return guidance


@router.post("/{incident_id}/steps/{step_number}/toggle", tags=["Incident Guidance"])
async def toggle_step_completion(incident_id: str, step_number: int):
    """Marks or unmarks a playbook step as completed by the user."""
    completed = await IncidentStore.toggle_step(incident_id, step_number)
    return {"incident_id": incident_id, "completed_steps": completed}


@router.get("/{incident_id}/briefing", response_model=EmergencyCallBriefing, tags=["Safety"])
async def get_emergency_briefing(incident_id: str):
    """Generates an emergency 112 calling script using confirmed facts."""
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    briefing = SafetyEngine.generate_emergency_briefing(
        state.confirmed_facts,
        state.uncertain_facts
    )
    return briefing


@router.get("/{incident_id}/draft/{draft_type}", response_model=DocumentDraft, tags=["Documents"])
async def get_document_draft(incident_id: str, draft_type: str):
    """Generates an official complaint / dispute draft letter with placeholders."""
    state = await IncidentStore.get_incident(incident_id)
    if not state:
        raise HTTPException(status_code=404, detail="Incident not found.")

    if draft_type in ["bank_dispute", "bank"]:
        return DocumentDraftGenerator.generate_bank_dispute_letter(state.confirmed_facts)
    elif draft_type in ["lost_phone", "police"]:
        return DocumentDraftGenerator.generate_lost_phone_report(state.confirmed_facts)
    else:
        raise HTTPException(status_code=400, detail="Unsupported draft type. Use 'bank_dispute' or 'lost_phone'.")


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
