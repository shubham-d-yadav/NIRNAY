import pytest
from app.schemas.incident import IncidentType, UrgencyLevel, IncidentState
from app.services.incident_engine import IncidentEngine
from app.services.safety_engine import SafetyEngine
from app.services.document_generator import DocumentDraftGenerator
from app.playbooks.registry import get_playbook


def test_demo1_financial_fraud_flow():
    # User speech transcript
    input_text = "Mere account se paise cut gaye hain, maine transaction nahi kiya."
    res = IncidentEngine.process_initial_statement(input_text, preferred_language="hi-IN")

    assert res.incident_type == IncidentType.FINANCIAL_FRAUD
    assert res.requires_emergency_escalation is False
    assert res.requires_confirmation is True
    assert "authorized" in res.question.lower()
    assert "72 hours" in res.message
    assert "zero" in res.message.lower()
    assert res.total_steps == 4
    assert len(res.source_references) >= 2
    assert any("cybercrime.gov.in" in s.url for s in res.source_references)

    # User confirms transaction was NOT authorized
    state = IncidentState(
        incident_id="test-fraud-1",
        incident_type=res.incident_type,
        urgency=res.urgency,
        original_transcript=input_text,
        current_step=res.current_step
    )
    next_step = IncidentEngine.advance_conversation(state, "No, I did not authorize this transaction.")
    assert "upi" in next_step.question.lower() or "card" in next_step.question.lower()

    # User clarifies it was UPI
    state.current_step = next_step.current_step
    cyber_step = IncidentEngine.advance_conversation(state, "It was a UPI payment to an unknown scanner.")
    assert "cybercrime.gov.in" in cyber_step.message


def test_demo2_road_accident_safety_escalation():
    input_text = "There has been an accident. Someone is injured."
    res = IncidentEngine.process_initial_statement(input_text, preferred_language="en-IN")

    assert res.incident_type == IncidentType.ROAD_ACCIDENT
    assert res.urgency == UrgencyLevel.EMERGENCY
    assert res.requires_emergency_escalation is True
    assert "112" in res.message
    assert "traffic" in res.question.lower()

    # Generate emergency call briefing
    confirmed = {
        "emergency_type": "Road Accident",
        "location": "Ring Road near South Extension flyover",
        "landmark": "Near petrol pump",
        "people_affected": "2",
        "injuries": "Leg injury reported"
    }
    briefing = SafetyEngine.generate_emergency_briefing(confirmed, {})
    assert briefing.dial_target == "112"
    assert "Ring Road" in briefing.prepared_briefing_text
    assert "petrol pump" in briefing.prepared_briefing_text
    assert "Leg injury" in briefing.prepared_briefing_text


def test_demo3_lost_phone_flow():
    input_text = "My phone is missing. I am worried someone might access my accounts."
    res = IncidentEngine.process_initial_statement(input_text, preferred_language="en-IN")

    assert res.incident_type == IncidentType.LOST_PHONE
    assert res.urgency == UrgencyLevel.URGENT
    assert "stolen" in res.question.lower() or "misplaced" in res.question.lower()
    assert any("ceir.gov.in" in s.url for s in res.source_references)


def test_demo4_multilingual_code_mixed_inputs():
    # Bengali-English
    res_bn = IncidentEngine.process_initial_statement("Amar bank account theke taka kete geche, but I didn't do this.")
    assert res_bn.incident_type == IncidentType.FINANCIAL_FRAUD

    # Marathi
    res_mr = IncidentEngine.process_initial_statement("माझा फोन हरवला आहे. आता मला काय करायचं?")
    assert res_mr.incident_type == IncidentType.LOST_PHONE

    # Tamil
    res_ta = IncidentEngine.process_initial_statement("என் போன் தொலைந்துவிட்டது. அடுத்து என்ன செய்ய வேண்டும்?")
    assert res_ta.incident_type == IncidentType.LOST_PHONE

    # Hindi-English mixed
    res_hi_en = IncidentEngine.process_initial_statement("Mera phone lost ho gaya, and I don't know what to do.")
    assert res_hi_en.incident_type == IncidentType.LOST_PHONE


def test_document_draft_generation():
    confirmed_facts = {
        "user_name": "Rohan Sharma",
        "bank_name": "State Bank of India",
        "branch_name": "Connaught Place",
        "amount": "25,000",
        "transaction_date": "28-November-2026",
        "utr_number": "UTR9876543210",
        "cybercrime_ack_number": "ACK-1930-4491"
    }
    draft = DocumentDraftGenerator.generate_bank_dispute_letter(confirmed_facts)
    assert "Draft — Review before submission" in draft.watermark
    assert "RBI/2017-18/15" in draft.body
    assert "Rohan Sharma" in draft.body
    assert "State Bank of India" in draft.body
    assert "25,000" in draft.body
