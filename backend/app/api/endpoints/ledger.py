import json
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.database import get_db
from app.db.repository import NirnayRepository, TransactionRecord, DecisionRecord
from app.services.invoice_generator import InvoicePDFGenerator
from app.domain.models import CommerceIntentPayload, RuleEvaluationResult

router = APIRouter()


@router.get("/transactions", tags=["Ledger"])
async def list_transactions(
    limit: int = 50,
    session: AsyncSession = Depends(get_db)
):
    """Lists executed transactions from the double-entry ledger."""
    records = await NirnayRepository.list_recent_transactions(session, limit)
    return [
        {
            "transaction_id": r.transaction_id,
            "decision_id": r.decision_id,
            "counterparty": r.counterparty,
            "transaction_type": r.transaction_type,
            "amount": r.amount,
            "payment_mode": r.payment_mode,
            "invoice_number": r.invoice_number,
            "created_at": r.created_at.isoformat() if r.created_at else None
        }
        for r in records
    ]


@router.get("/invoice/{invoice_num}/pdf", tags=["Ledger"])
async def download_invoice_pdf(
    invoice_num: str,
    session: AsyncSession = Depends(get_db)
):
    """Generates and streams high-fidelity PDF tax invoice for an executed decision."""
    stmt = select(TransactionRecord).where(TransactionRecord.invoice_number == invoice_num)
    res = await session.execute(stmt)
    txn = res.scalars().first()
    if not txn:
        raise HTTPException(status_code=404, detail="Invoice record not found.")

    dec = await NirnayRepository.get_decision_by_id(session, txn.decision_id)
    if not dec:
        raise HTTPException(status_code=404, detail="Associated decision data not found.")

    payload_dict = json.loads(dec.payload_json)
    eval_dict = json.loads(dec.evaluation_json)

    commerce_data = CommerceIntentPayload(**payload_dict)
    evaluation = RuleEvaluationResult(**eval_dict)

    pdf_bytes = InvoicePDFGenerator.generate_invoice_pdf(
        invoice_number=invoice_num,
        commerce_data=commerce_data,
        evaluation=evaluation,
        action_hash=dec.action_hash or "N/A"
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{invoice_num}.pdf"'
        }
    )
