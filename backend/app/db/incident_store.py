import hmac
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Text, DateTime
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import Base, AsyncSessionLocal
from app.schemas.incident import (
    IncidentState,
    IncidentType,
    UrgencyLevel,
    EmotionalTone,
    TemporalState,
    SourceReference,
    TimelineEvent
)


class IncidentRecord(Base):
    __tablename__ = "incidents"

    incident_id = Column(String(64), primary_key=True, index=True)
    incident_type = Column(String(32), nullable=False)
    urgency = Column(String(32), nullable=False)
    preferred_language = Column(String(16), default="hi-IN")
    detected_language = Column(String(16), default="hi-IN")
    original_transcript = Column(Text, nullable=False)
    confirmed_facts_json = Column(Text, default="{}")
    uncertain_facts_json = Column(Text, default="{}")
    missing_details_json = Column(Text, default="[]")
    current_step = Column(Integer, default=1)
    completed_steps_json = Column(Text, default="[]")
    next_action = Column(Text, nullable=True)
    sources_json = Column(Text, default="[]")
    timeline_events_json = Column(Text, default="[]")
    photos_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class IncidentStore:
    """Async repository for NIRNAY incident records, timeline events, and photos."""

    @staticmethod
    async def save_incident(state: IncidentState) -> IncidentRecord:
        async with AsyncSessionLocal() as session:
            stmt = select(IncidentRecord).where(IncidentRecord.incident_id == state.incident_id)
            res = await session.execute(stmt)
            existing = res.scalars().first()

            timeline_dump = json.dumps([t.model_dump() for t in state.timeline_events])
            photos_dump = json.dumps(state.photos)
            sources_dump = json.dumps([s.model_dump() for s in state.source_references])
            ctx_envelope = "__ctx__:" + json.dumps({
                "emotional_tone": state.emotional_tone.value,
                "temporal_state": state.temporal_state.value,
                "intent_category": state.intent_category,
                "previous_questions": state.previous_questions,
                "user_answers": state.user_answers,
                "corrections": state.corrections,
                "owner_session_hash": state.owner_session_hash,
            })
            missing_with_ctx = [m for m in state.missing_details if not m.startswith("__ctx__:")] + [ctx_envelope]

            if existing:
                existing.incident_type = state.incident_type.value
                existing.urgency = state.urgency.value
                existing.preferred_language = state.preferred_language
                existing.detected_language = state.detected_language
                existing.original_transcript = state.original_transcript
                existing.confirmed_facts_json = json.dumps(state.confirmed_facts)
                existing.uncertain_facts_json = json.dumps(state.uncertain_facts)
                existing.missing_details_json = json.dumps(missing_with_ctx)
                existing.current_step = state.current_step
                existing.completed_steps_json = json.dumps(state.completed_steps)
                existing.next_action = state.next_action or ""
                existing.sources_json = sources_dump
                existing.timeline_events_json = timeline_dump
                existing.photos_json = photos_dump
                existing.updated_at = datetime.now(timezone.utc)
                session.add(existing)
                await session.commit()
                return existing
            else:
                record = IncidentRecord(
                    incident_id=state.incident_id,
                    incident_type=state.incident_type.value,
                    urgency=state.urgency.value,
                    preferred_language=state.preferred_language,
                    detected_language=state.detected_language,
                    original_transcript=state.original_transcript,
                    confirmed_facts_json=json.dumps(state.confirmed_facts),
                    uncertain_facts_json=json.dumps(state.uncertain_facts),
                    missing_details_json=json.dumps(missing_with_ctx),
                    current_step=state.current_step,
                    completed_steps_json=json.dumps(state.completed_steps),
                    next_action=state.next_action or "",
                    sources_json=sources_dump,
                    timeline_events_json=timeline_dump,
                    photos_json=photos_dump,
                    created_at=datetime.now(timezone.utc),
                    updated_at=datetime.now(timezone.utc)
                )
                session.add(record)
                await session.commit()
                return record

    @staticmethod
    async def get_incident(incident_id: str) -> Optional[IncidentState]:
        async with AsyncSessionLocal() as session:
            stmt = select(IncidentRecord).where(IncidentRecord.incident_id == incident_id)
            res = await session.execute(stmt)
            rec = res.scalars().first()
            if not rec:
                return None

            sources_raw = json.loads(rec.sources_json or "[]")
            sources = [SourceReference(**s) for s in sources_raw]

            timeline_raw = json.loads(rec.timeline_events_json or "[]")
            timeline = [TimelineEvent(**t) for t in timeline_raw]

            photos = json.loads(rec.photos_json or "[]")
            raw_missing = json.loads(rec.missing_details_json or "[]")
            missing_clean: List[str] = []
            ctx_meta: Dict[str, Any] = {}
            for item in raw_missing:
                if isinstance(item, str) and item.startswith("__ctx__:"):
                    try:
                        ctx_meta = json.loads(item[len("__ctx__:"):])
                    except Exception:
                        ctx_meta = {}
                else:
                    missing_clean.append(item)

            return IncidentState(
                incident_id=rec.incident_id,
                incident_type=IncidentType(rec.incident_type),
                urgency=UrgencyLevel(rec.urgency),
                preferred_language=rec.preferred_language,
                detected_language=getattr(rec, "detected_language", "hi-IN") or "hi-IN",
                original_transcript=rec.original_transcript,
                confirmed_facts=json.loads(rec.confirmed_facts_json or "{}"),
                uncertain_facts=json.loads(rec.uncertain_facts_json or "{}"),
                missing_details=missing_clean,
                current_step=rec.current_step,
                completed_steps=json.loads(rec.completed_steps_json or "[]"),
                next_action=rec.next_action,
                source_references=sources,
                timeline_events=timeline,
                photos=photos,
                emotional_tone=EmotionalTone(ctx_meta.get("emotional_tone", EmotionalTone.NEUTRAL.value)),
                temporal_state=TemporalState(ctx_meta.get("temporal_state", TemporalState.GENERAL.value)),
                intent_category=ctx_meta.get("intent_category", "unknown"),
                previous_questions=ctx_meta.get("previous_questions", []),
                user_answers=ctx_meta.get("user_answers", []),
                corrections=ctx_meta.get("corrections", []),
                owner_session_hash=ctx_meta.get("owner_session_hash"),
                created_at=rec.created_at.isoformat() if rec.created_at else "",
                updated_at=rec.updated_at.isoformat() if rec.updated_at else ""
            )

    @staticmethod
    async def add_photo(incident_id: str, photo_url: str) -> List[str]:
        state = await IncidentStore.get_incident(incident_id)
        if not state:
            return []
        state.photos.append(photo_url)
        time_now = datetime.now().strftime("%I:%M %p")
        state.timeline_events.append(
            TimelineEvent(
                timestamp_formatted=time_now,
                description="You added a photograph / document evidence",
                description_hi="आपने एक फोटो / साक्ष्य संलग्न किया",
                step_number=state.current_step
            )
        )
        await IncidentStore.save_incident(state)
        return state.photos

    @staticmethod
    async def update_facts(incident_id: str, new_facts: Dict[str, Any]) -> Dict[str, Any]:
        state = await IncidentStore.get_incident(incident_id)
        if not state:
            return {}
        state.confirmed_facts.update(new_facts)
        time_now = datetime.now().strftime("%I:%M %p")
        state.timeline_events.append(
            TimelineEvent(
                timestamp_formatted=time_now,
                description="You edited and updated incident facts",
                description_hi="आपने घटना के तथ्यों को संपादित किया",
                step_number=state.current_step
            )
        )
        await IncidentStore.save_incident(state)
        return state.confirmed_facts

    @staticmethod
    def _extract_owner_hash(rec: IncidentRecord) -> Optional[str]:
        raw_missing = json.loads(rec.missing_details_json or "[]")
        for item in raw_missing:
            if isinstance(item, str) and item.startswith("__ctx__:"):
                try:
                    return json.loads(item[len("__ctx__:"):]).get("owner_session_hash")
                except Exception:
                    return None
        return None

    @staticmethod
    async def list_incidents_for_session(owner_session_hash: str) -> List[Dict]:
        if not owner_session_hash:
            return []
        async with AsyncSessionLocal() as session:
            stmt = select(IncidentRecord).order_by(IncidentRecord.created_at.desc())
            res = await session.execute(stmt)
            records = res.scalars().all()
            out: List[Dict] = []
            for r in records:
                rec_hash = IncidentStore._extract_owner_hash(r)
                if rec_hash and hmac.compare_digest(rec_hash, owner_session_hash):
                    out.append(
                        {
                            "incident_id": r.incident_id,
                            "incident_type": r.incident_type,
                            "urgency": r.urgency,
                            "original_transcript": r.original_transcript,
                            "current_step": r.current_step,
                            "completed_steps": json.loads(r.completed_steps_json or "[]"),
                            "timeline_events": json.loads(r.timeline_events_json or "[]"),
                            "photos": json.loads(r.photos_json or "[]"),
                            "created_at": r.created_at.isoformat() if r.created_at else "",
                            "updated_at": r.updated_at.isoformat() if r.updated_at else "",
                        }
                    )
            return out

    @staticmethod
    async def delete_incident(incident_id: str) -> bool:
        async with AsyncSessionLocal() as session:
            stmt = select(IncidentRecord).where(IncidentRecord.incident_id == incident_id)
            res = await session.execute(stmt)
            rec = res.scalars().first()
            if rec:
                await session.delete(rec)
                await session.commit()
                return True
            return False

    @staticmethod
    async def clear_incidents_for_session(owner_session_hash: str) -> int:
        if not owner_session_hash:
            return 0
        async with AsyncSessionLocal() as session:
            stmt = select(IncidentRecord)
            res = await session.execute(stmt)
            records = res.scalars().all()
            count = 0
            for r in records:
                rec_hash = IncidentStore._extract_owner_hash(r)
                if rec_hash and hmac.compare_digest(rec_hash, owner_session_hash):
                    await session.delete(r)
                    count += 1
            await session.commit()
            return count
