import json
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime, Text, Boolean
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import Base
from app.domain.models import DecisionState, DecisionStatus, IntentType


class DecisionRecord(Base):
    __tablename__ = "decisions"

    decision_id = Column(String(64), primary_key=True, index=True)
    idempotency_key = Column(String(128), unique=True, index=True, nullable=False)
    intent = Column(String(64), nullable=False)
    raw_transcript = Column(Text, nullable=False)
    status = Column(String(32), default=DecisionStatus.PENDING_CONFIRMATION.value, nullable=False)
    payload_json = Column(Text, nullable=False)
    evaluation_json = Column(Text, nullable=False)
    action_hash = Column(String(128), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    executed_at = Column(DateTime, nullable=True)


class TransactionRecord(Base):
    __tablename__ = "transactions"

    transaction_id = Column(String(64), primary_key=True, index=True)
    decision_id = Column(String(64), index=True, nullable=False)
    counterparty = Column(String(128), index=True, nullable=False)
    transaction_type = Column(String(32), nullable=False)
    amount = Column(Float, nullable=False)
    payment_mode = Column(String(32), nullable=False)
    invoice_number = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class NirnayRepository:
    """Repository handling CRUD transactions for decisions and ledger records."""

    @staticmethod
    async def get_decision_by_idempotency_key(session: AsyncSession, key: str):
        stmt = select(DecisionRecord).where(DecisionRecord.idempotency_key == key)
        result = await session.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def get_decision_by_id(session: AsyncSession, decision_id: str):
        stmt = select(DecisionRecord).where(DecisionRecord.decision_id == decision_id)
        result = await session.execute(stmt)
        return result.scalars().first()

    @staticmethod
    async def save_decision(session: AsyncSession, decision: DecisionState) -> DecisionRecord:
        record = DecisionRecord(
            decision_id=decision.decision_id,
            idempotency_key=decision.idempotency_key,
            intent=decision.intent.value,
            raw_transcript=decision.raw_transcript,
            status=decision.status.value,
            payload_json=json.dumps(
                decision.commerce_data.model_dump() if decision.commerce_data else (
                    decision.civic_data.model_dump() if decision.civic_data else {}
                )
            ),
            evaluation_json=json.dumps(decision.evaluation.model_dump()),
            action_hash=decision.action_hash,
            created_at=decision.created_at,
            executed_at=decision.executed_at
        )
        session.add(record)
        await session.commit()
        await session.refresh(record)
        return record

    @staticmethod
    async def mark_decision_executed(
        session: AsyncSession,
        decision_id: str,
        transaction_id: str,
        invoice_num: str,
        counterparty: str,
        amount: float,
        payment_mode: str
    ):
        record = await NirnayRepository.get_decision_by_id(session, decision_id)
        if record:
            record.status = DecisionStatus.EXECUTED.value
            record.executed_at = datetime.now(timezone.utc)
            session.add(record)

            txn = TransactionRecord(
                transaction_id=transaction_id,
                decision_id=decision_id,
                counterparty=counterparty,
                transaction_type=record.intent,
                amount=amount,
                payment_mode=payment_mode,
                invoice_number=invoice_num
            )
            session.add(txn)
            await session.commit()
            return txn
        return None

    @staticmethod
    async def list_recent_transactions(session: AsyncSession, limit: int = 50):
        stmt = select(TransactionRecord).order_by(TransactionRecord.created_at.desc()).limit(limit)
        res = await session.execute(stmt)
        return res.scalars().all()
