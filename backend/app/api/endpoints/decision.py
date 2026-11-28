import json
import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.db.repository import NirnayRepository
from app.domain.models import DecisionStatus, IntentType, CommerceIntentPayload, RuleEvaluationResult

router = APIRouter()


class DecisionExecuteRequest(BaseModel):
    decision_id: str = Field(..., description="The decision ID returned during voice processing")
    confirmed: bool = Field(True, description="Human in the loop confirmation signal")


@router.post("/execute", tags=["Decision Execution"])
async def execute_decision(
    req: DecisionExecuteRequest,
    session: AsyncSession = Depends(get_db)
):
    """
    Executes a previously verified decision, writes double-entry ledger record,
    and returns generated invoice/complaint artifacts.
    """
    record = await NirnayRepository.get_decision_by_id(session, req.decision_id)
    if not record:
        raise HTTPException(status_code=404, detail="Decision not found.")

    if record.status == DecisionStatus.EXECUTED.value:
        return {
            "status": "ALREADY_EXECUTED",
            "decision_id": record.decision_id,
            "message": "This decision has already been committed."
        }

    if record.status == DecisionStatus.REJECTED_INVALID.value:
        raise HTTPException(status_code=422, detail="Cannot execute an invalid decision that failed domain rules.")

    if not req.confirmed:
        return {
            "status": "ABORTED_BY_USER",
            "decision_id": record.decision_id,
            "message": "User declined confirmation prompt."
        }

    # Generate transaction identifiers
    txn_id = f"txn_{uuid.uuid4().hex[:10]}"
    invoice_num = f"INV-NIRNAY-{uuid.uuid4().hex[:6].upper()}"

    payload = json.loads(record.payload_json)
    amount = payload.get("total_amount", 0.0)
    counterparty = payload.get("counterparty", payload.get("department", "Entity"))
    payment_mode = payload.get("payment_mode", "N/A")

    await NirnayRepository.mark_decision_executed(
        session=session,
        decision_id=record.decision_id,
        transaction_id=txn_id,
        invoice_num=invoice_num,
        counterparty=counterparty,
        amount=amount,
        payment_mode=payment_mode
    )

    return {
        "status": "EXECUTED",
        "decision_id": record.decision_id,
        "transaction_id": txn_id,
        "invoice_number": invoice_num,
        "counterparty": counterparty,
        "amount": amount,
        "artifacts": {
            "invoice_pdf_url": f"/api/v1/ledger/invoice/{invoice_num}/pdf" if record.intent == IntentType.CREATE_INVOICE_AND_LEDGER.value else None,
            "receipt_type": "TAX_INVOICE" if record.intent == IntentType.CREATE_INVOICE_AND_LEDGER.value else "GRIEVANCE_ACKNOWLEDGMENT"
        }
    }


@router.get("/{decision_id}", tags=["Decision Execution"])
async def get_decision(
    decision_id: str,
    session: AsyncSession = Depends(get_db)
):
    record = await NirnayRepository.get_decision_by_id(session, decision_id)
    if not record:
        raise HTTPException(status_code=404, detail="Decision record not found.")

    return {
        "decision_id": record.decision_id,
        "idempotency_key": record.idempotency_key,
        "intent": record.intent,
        "status": record.status,
        "raw_transcript": record.raw_transcript,
        "payload": json.loads(record.payload_json),
        "evaluation": json.loads(record.evaluation_json),
        "action_hash": record.action_hash,
        "created_at": record.created_at.isoformat() if record.created_at else None,
        "executed_at": record.executed_at.isoformat() if record.executed_at else None
    }
