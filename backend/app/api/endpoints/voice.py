import json
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import check_rate_limit
from app.db.database import get_db
from app.db.repository import NirnayRepository
from app.domain.models import DecisionState, DecisionStatus, IntentType
from app.engine.rules import NirnayDecisionEngine
from app.services.response_validator import ResponseValidationService
from app.services.speech_parser import IndicSpeechParser
from app.services.speech_providers import (
    EdgeNeuralTTSProvider,
    TTSUnavailableError,
    VoiceSelectionRegistry,
)

router = APIRouter()
_neural_tts = EdgeNeuralTTSProvider()


class VoiceTTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1500, description="Text to synthesize cleanly")
    language: Optional[str] = Field(default="hinglish", description="Language key: hinglish, hi, en, mr, bn, ta")
    speech_style: Optional[str] = Field(default="calm", description="calm, emergency, stressful, informational, happy, casual, humorous, sad_frustrated")
    voice_id: Optional[str] = Field(default=None, description="Optional neural voice override e.g. hi-IN-SwaraNeural or hi-IN-MadhurNeural")
    rate_override: Optional[str] = Field(default=None, description="Optional prosody rate e.g. -4%")


@router.get("/voices", tags=["Voice Synthesis"])
async def list_neural_voices():
    """Returns curated Indian neural voices and prosody styles supported by NIRNAY."""
    return {
        "provider": "edge_neural_tts",
        "requires_api_key": False,
        "voices": VoiceSelectionRegistry.VOICES,
        "styles": VoiceSelectionRegistry.STYLE_PROSODY,
    }


@router.post("/tts", dependencies=[Depends(check_rate_limit)], tags=["Voice Synthesis"])
async def synthesize_neural_speech(req: VoiceTTSRequest):
    """
    Synthesizes natural Indian neural MP3 speech for NIRNAY responses.
    If network is unavailable, cleanly signals structured fallback metadata so UI uses Web Speech cleanly.
    """
    lang_key = VoiceSelectionRegistry.normalize_lang_key(req.language or "hinglish")
    clean_spoken = ResponseValidationService.sanitize_for_speech(req.text, lang_key=lang_key)
    if not clean_spoken:
        raise HTTPException(status_code=400, detail="No speakable text provided.")

    try:
        audio_bytes, meta = await _neural_tts.synthesize(
            text=clean_spoken,
            language_key=lang_key,
            speech_style=req.speech_style or "calm",
            voice_id=req.voice_id,
            rate_override=req.rate_override,
        )
        return Response(
            content=audio_bytes,
            media_type="audio/mpeg",
            headers={
                "X-Nirnay-Voice": meta["voice"],
                "X-Nirnay-Style": meta["speech_style"],
                "X-Nirnay-Provider": meta["provider"],
                "Cache-Control": "no-store",
            },
        )
    except TTSUnavailableError as exc:
        voice_meta = VoiceSelectionRegistry.resolve_voice(lang_key, req.voice_id)
        return JSONResponse(
            status_code=503,
            content={
                "fallback_required": True,
                "reason": str(exc),
                "spoken_text": clean_spoken,
                "recommended_browser_lang": voice_meta["locale"],
                "recommended_voice": voice_meta["id"],
            },
        )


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
