import pytest
from app.domain.models import (
    CommerceIntentPayload,
    CivicGrievancePayload,
    InvoiceItem,
    PaymentMode,
    IntentType
)
from app.engine.rules import NirnayDecisionEngine


def test_commerce_evaluation_success():
    items = [
        InvoiceItem(name="Cement (bori)", quantity=50, unit_price=350.0, tax_rate=18.0, line_total=17500.0)
    ]
    payload = CommerceIntentPayload(
        counterparty="Ramesh",
        items=items,
        total_amount=20650.0,  # 17500 + 18% tax (3150) = 20650
        amount_received=5000.0,
        balance_due=15650.0,
        payment_mode=PaymentMode.MIXED
    )

    result = NirnayDecisionEngine.evaluate_commerce_intent(payload)
    assert result.is_valid is True
    assert "VALID_COUNTERPARTY" in result.rules_passed
    assert "ARITHMETIC_CONSISTENCY" in result.rules_passed
    assert "PAYMENT_BALANCE_CONSERVED" in result.rules_passed
    assert len(result.discrepancies) == 0
    assert result.calculated_subtotal == 17500.0
    assert result.calculated_tax == 3150.0
    assert result.calculated_grand_total == 20650.0
    assert result.calculated_balance == 15650.0


def test_commerce_evaluation_balance_discrepancy():
    items = [
        InvoiceItem(name="Tiles", quantity=10, unit_price=200.0, tax_rate=0.0, line_total=2000.0)
    ]
    # Discrepancy: total is 2000, received 500, but stated balance is wrongly 2500
    payload = CommerceIntentPayload(
        counterparty="Gupta Traders",
        items=items,
        total_amount=2000.0,
        amount_received=500.0,
        balance_due=2500.0,
        payment_mode=PaymentMode.CREDIT
    )

    result = NirnayDecisionEngine.evaluate_commerce_intent(payload)
    assert result.is_valid is False
    assert any("BALANCE_CONSERVATION_ERROR" in d for d in result.discrepancies)


def test_civic_grievance_evaluation_valid():
    payload = CivicGrievancePayload(
        complainant_name="Aarav",
        department="Electricity Board",
        jurisdiction="South Division",
        issue_type="Voltage Fluctuation",
        description="Daily voltage fluctuation damaging electronic appliances in block C."
    )
    result = NirnayDecisionEngine.evaluate_civic_grievance(payload)
    assert result.is_valid is True
    assert "DEPARTMENT_SPECIFIED" in result.rules_passed
    assert "SUBSTANTIVE_DESCRIPTION" in result.rules_passed


def test_action_hash_reproducibility():
    hash1 = NirnayDecisionEngine.compute_action_hash("key-123", "CREATE_INVOICE", '{"amount": 500}')
    hash2 = NirnayDecisionEngine.compute_action_hash("key-123", "CREATE_INVOICE", '{"amount": 500}')
    hash3 = NirnayDecisionEngine.compute_action_hash("key-456", "CREATE_INVOICE", '{"amount": 500}')

    assert hash1 == hash2
    assert hash1 != hash3
    assert len(hash1) == 64
