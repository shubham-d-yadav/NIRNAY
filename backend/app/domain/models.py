from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator
from datetime import datetime, timezone
import uuid


class IntentType(str, Enum):
    CREATE_INVOICE_AND_LEDGER = "CREATE_INVOICE_AND_LEDGER"
    RECORD_PAYMENT = "RECORD_PAYMENT"
    CIVIC_GRIEVANCE = "CIVIC_GRIEVANCE"
    CHECK_BALANCE = "CHECK_BALANCE"
    UNKNOWN = "UNKNOWN"


class DecisionStatus(str, Enum):
    PENDING_CONFIRMATION = "PENDING_CONFIRMATION"
    VERIFIED_VALID = "VERIFIED_VALID"
    REJECTED_INVALID = "REJECTED_INVALID"
    EXECUTED = "EXECUTED"


class PaymentMode(str, Enum):
    CASH = "CASH"
    UPI = "UPI"
    CREDIT = "CREDIT"
    MIXED = "MIXED"


class InvoiceItem(BaseModel):
    name: str = Field(..., description="Item or service name")
    quantity: float = Field(gt=0, description="Quantity sold or rendered")
    unit_price: float = Field(ge=0, description="Price per unit in INR")
    tax_rate: float = Field(default=0.0, ge=0, le=28.0, description="GST percentage (e.g. 5, 12, 18, 28)")
    line_total: float = Field(default=0.0, description="Total for line item")


class CommerceIntentPayload(BaseModel):
    counterparty: str = Field(..., description="Customer or vendor name")
    items: List[InvoiceItem] = Field(default_factory=list)
    total_amount: float = Field(ge=0, description="Total billed amount")
    amount_received: float = Field(default=0.0, ge=0, description="Advance / payment received")
    balance_due: float = Field(default=0.0, ge=0, description="Outstanding balance")
    payment_mode: PaymentMode = Field(default=PaymentMode.CASH)
    notes: Optional[str] = None


class CivicGrievancePayload(BaseModel):
    complainant_name: Optional[str] = None
    department: str = Field(..., description="Target municipal or state department (e.g. Electricity, Water, Roads)")
    jurisdiction: str = Field(default="Municipal Corporation", description="Administrative jurisdiction")
    issue_type: str = Field(..., description="Category of civic issue")
    description: str = Field(..., description="Detailed issue statement")
    statutory_reference: Optional[str] = Field(
        default="Consumer Protection Act, 2019 / Citizen Charter",
        description="Applicable statutory provision or citizen charter section"
    )
    urgency_level: str = Field(default="MEDIUM", description="LOW, MEDIUM, HIGH, CRITICAL")


class RuleEvaluationResult(BaseModel):
    is_valid: bool
    rules_passed: List[str] = Field(default_factory=list)
    discrepancies: List[str] = Field(default_factory=list)
    calculated_subtotal: float = 0.0
    calculated_tax: float = 0.0
    calculated_grand_total: float = 0.0
    calculated_balance: float = 0.0


class DecisionState(BaseModel):
    decision_id: str = Field(default_factory=lambda: f"dec_{uuid.uuid4().hex[:10]}")
    idempotency_key: str
    intent: IntentType
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    raw_transcript: str
    status: DecisionStatus = DecisionStatus.PENDING_CONFIRMATION
    commerce_data: Optional[CommerceIntentPayload] = None
    civic_data: Optional[CivicGrievancePayload] = None
    evaluation: RuleEvaluationResult
    confirmation_prompt: str
    action_hash: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    executed_at: Optional[datetime] = None
