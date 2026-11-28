from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
import json

from app.db.database import get_db
from app.db.repository import NirnayRepository
from app.domain.models import DecisionState, DecisionStatus, IntentType
from app.services.speech_parser import IndicSpeechParser
from app.engine.rules import NirnayDecisionEngine

router = APIRouter()


class VoiceProcessRequest(BaseModel):
    text: str = Field(..., min_length=2, description="Transcribed voice text or dictate input")
    language: Optional[str] = Field(default="hi-IN", description="Language code")
    idempotency_key: Optional[str] = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique request key to guarantee idempotent execution"
    )


@router.post("/process", tags=["Voice Ingestion"])
async def process_voice_input(
    req: VoiceProcessRequest,
    session: AsyncSession = Depends(get_db)
):
    """
    Ingests voice transcript, performs Named Entity Recognition, evaluates domain invariants,
    and returns verified decision state.
    """
    # Check idempotency
    existing = await NirnayRepository.get_decision_by_idempotency_key(session, req.idempotency_key)
    if existing:
        return {
            "decision_id": existing.decision_id,
            "idempotency_key": existing.idempotency_key,
            "intent": existing.intent,
            "status": existing.status,
            "raw_transcript": existing.raw_transcript,
            "payload": json.loads(existing.payload_json),
            "evaluation": json.loads(existing.evaluation_json),
            "action_hash": existing.action_hash,
            "replayed": True
        }

    # Step 1: Parse entities from speech
    intent, commerce_data, civic_data, confidence = await IndicSpeechParser.parse_transcript(req.text)

    # Step 2: Evaluate with Deterministic Decision Engine
    if intent == IntentType.CREATE_INVOICE_AND_LEDGER and commerce_data:
        evaluation = NirnayDecisionEngine.evaluate_commerce_intent(commerce_data)
        confirm_prompt = (
            f"Bill ₹{evaluation.calculated_grand_total} to {commerce_data.counterparty} "
            f"(Advance: ₹{commerce_data.amount_received}, Due: ₹{evaluation.calculated_balance}). Confirm?"
        )
        data_repr = commerce_data.model_dump_json()
    elif intent == IntentType.CIVIC_GRIEVANCE and civic_data:
        evaluation = NirnayDecisionEngine.evaluate_civic_grievance(civic_data)
        confirm_prompt = (
            f"File formal grievance to {civic_data.department} regarding '{civic_data.issue_type}'. Confirm?"
        )
        data_repr = civic_data.model_dump_json()
    else:
        raise HTTPException(status_code=400, detail="Unable to extract structured decision from voice input.")

    # Step 3: Compute Cryptographic Hash
    action_hash = NirnayDecisionEngine.compute_action_hash(
        req.idempotency_key, intent.value, data_repr
    )

    status = DecisionStatus.VERIFIED_VALID if evaluation.is_valid else DecisionStatus.REJECTED_INVALID

    decision = DecisionState(
        idempotency_key=req.idempotency_key,
        intent=intent,
        confidence=confidence,
        raw_transcript=req.text,
        status=status,
        commerce_data=commerce_data,
        civic_data=civic_data,
        evaluation=evaluation,
        confirmation_prompt=confirm_prompt,
        action_hash=action_hash
    )

    await NirnayRepository.save_decision(session, decision)

    return {
        "decision_id": decision.decision_id,
        "idempotency_key": decision.idempotency_key,
        "intent": decision.intent.value,
        "status": decision.status.value,
        "confidence": decision.confidence,
        "raw_transcript": decision.raw_transcript,
        "payload": commerce_data.model_dump() if commerce_data else civic_data.model_dump(),
        "evaluation": evaluation.model_dump(),
        "confirmation_prompt": confirm_prompt,
        "action_hash": action_hash,
        "replayed": False
    }
