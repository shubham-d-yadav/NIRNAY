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


def test_casual_conversation_handling():
    # Marathi casual greeting (from real user feedback)
    res_mr = IncidentEngine.process_initial_statement(
        "अरे मी विचारतो तू कसा आहे रे?",
        preferred_language="mr-IN"
    )
    assert res_mr.incident_type == IncidentType.GENERAL_GUIDANCE
    assert res_mr.clarification_needed is False
    assert res_mr.total_steps == 1
    assert res_mr.message_mr and "मजेत" in res_mr.message_mr

    # Hinglish casual greeting
    res_hg = IncidentEngine.process_initial_statement("Bhai kaise ho?", preferred_language="hinglish")
    assert res_hg.incident_type == IncidentType.GENERAL_GUIDANCE
    assert res_hg.clarification_needed is False
    assert res_hg.message_hinglish is not None


def test_unclear_clarification_never_returns_zero_steps():
    res = IncidentEngine.process_initial_statement("मला मदत हवी आहे", preferred_language="mr-IN")
    assert res.incident_type == IncidentType.UNKNOWN
    assert res.clarification_needed is True
    assert res.total_steps >= 1
    assert res.question_mr is not None

    state = IncidentState(
        incident_id="test-unclear-1",
        incident_type=res.incident_type,
        urgency=res.urgency,
        preferred_language="mr-IN",
        detected_language=res.detected_language,
        original_transcript="मला मदत हवी आहे",
        current_step=1,
    )
    # Selecting "Other Emergency" in Marathi still provides a real 3-step safety playbook
    clarified = IncidentEngine.handle_clarification(state, "इतर आणीबाणी")
    assert clarified.total_steps == 3
    assert clarified.current_step_data is not None
    assert clarified.current_step_data.instruction_mr is not None


def test_forgot_phone_password_with_nukta_accuracy():
    # Exact voice transcript from user screenshot (with Devanagari nukta फ़ोन)
    text = "मैं अपना फ़ोन नंबर भूल मतलब फ़ोन का पासवर्ड भूल गया हूँ"
    res = IncidentEngine.process_initial_statement(text, preferred_language="hinglish")

    assert res.incident_type == IncidentType.DEVICE_LOCKOUT
    assert res.urgency == UrgencyLevel.NORMAL
    assert res.clarification_needed is False
    assert res.total_steps == 3
    assert "screen lock" in res.message.lower() or "upi pin" in res.message.lower()
    assert "crowded" not in res.message.lower()
    assert "bheed" not in (res.message_hinglish or "").lower()


def test_extended_domain_accuracy_and_detail_upgrade():
    cyber = IncidentEngine.process_initial_statement(
        "Mera Instagram account hack ho gaya aur koi blackmail kar raha hai",
        preferred_language="hinglish"
    )
    assert cyber.incident_type == IncidentType.CYBER_HARASSMENT
    assert cyber.urgency == UrgencyLevel.URGENT
    assert cyber.clarification_needed is False

    docs = IncidentEngine.process_initial_statement(
        "Mera purse aur Aadhaar card gum ho gaya",
        preferred_language="hinglish"
    )
    assert docs.incident_type == IncidentType.LOST_DOCUMENTS
    assert docs.urgency == UrgencyLevel.NORMAL

    med = IncidentEngine.process_initial_statement(
        "Papa ko chest pain aur saans lene me dikkat ho rahi hai",
        preferred_language="hinglish"
    )
    assert med.incident_type == IncidentType.MEDICAL_EMERGENCY
    assert med.urgency == UrgencyLevel.EMERGENCY
    assert med.requires_emergency_escalation is True

    # Vague initial -> add_user_detail upgrades UNKNOWN to exact playbook
    vague = IncidentEngine.process_initial_statement("Madad chahiye", preferred_language="hinglish")
    assert vague.incident_type == IncidentType.UNKNOWN
    state = IncidentState(
        incident_id="test-upgrade-1",
        incident_type=vague.incident_type,
        urgency=vague.urgency,
        preferred_language="hinglish",
        detected_language=vague.detected_language,
        original_transcript="Madad chahiye",
        current_step=1,
    )
    upgraded = IncidentEngine.add_user_detail(state, "Phone ka password bhool gaya")
    assert upgraded.incident_type == IncidentType.DEVICE_LOCKOUT
    assert upgraded.current_step_data is not None
    assert "UPI PIN" in (upgraded.current_step_data.instruction_hinglish or "")


