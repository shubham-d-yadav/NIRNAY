import re
from typing import Dict, Any, Tuple, Optional, List
from app.schemas.incident import (
    IncidentType,
    UrgencyLevel,
    IncidentState,
    GuidanceResponse,
    PlaybookStep
)
from app.playbooks.registry import get_playbook, PLAYBOOK_REGISTRY
from app.services.safety_engine import SafetyEngine


class IncidentEngine:
    """
    Deterministic Incident Reasoning & Adaptive Question Engine.
    Processes user speech transcripts, extracts structured facts,
    assesses urgency, and returns verified step-by-step guidance.
    """

    @classmethod
    def classify_incident(cls, text: str) -> IncidentType:
        clean = text.strip()
        lower = clean.lower()

        # 1. Road Accident Keywords (English, Hindi, Devanagari, Marathi, Tamil)
        accident_kws = [
            "accident", "injured", "injury", "blood", "bleeding", "chot", "ghayal",
            "collision", "hit and run", "takkar", "takra", "gaadi accident", "apghat",
            "khiti", "vibaththu", "casualty", "अपघात", "दुर्घटना", "घायल", "चोट", "விபத்து"
        ]
        if any(w in lower or w in clean for w in accident_kws):
            return IncidentType.ROAD_ACCIDENT

        # 2. Lost / Stolen Phone Keywords (English, Indic transliterations & Native scripts)
        # Check this BEFORE financial fraud because users often express: "My phone is missing, worried about bank accounts"
        phone_indicators = [
            "phone", "mobile", "handset", "device", "sim", "फोन", "मोबाईल", "போன்", "கைபேசி"
        ]
        loss_indicators = [
            "missing", "lost", "stolen", "chori", "kho gaya", "gir gaya", "haravla",
            "tholaithuvittathu", "हरवला", "चोरी", "खो गया", "தொலைந்து", "காணவில்லை"
        ]

        has_phone = any(w in lower or w in clean for w in phone_indicators)
        has_loss = any(w in lower or w in clean for w in loss_indicators)

        if has_phone and has_loss:
            return IncidentType.LOST_PHONE

        # Standalone phone loss terms
        if any(w in lower or w in clean for w in ["haravla", "tholaithuvittathu", "हरवला", "फोन हरवला", "போன் தொலைந்து"]):
            return IncidentType.LOST_PHONE

        # 3. Financial Fraud Keywords (English, Hindi, Bengali, Marathi, Devanagari)
        fraud_kws = [
            "paise", "money", "deduct", "kete", "cut", "kat gaye", "taka",
            "transaction", "unauthorized", "scam", "fraud",
            "debit", "withdrawal", "khate se", "paise nikal",
            "पैसे", "खाते", "रुपये", "फ्रॉड", "টাকা", "কাটা", "পয়সা"
        ]
        if any(w in lower or w in clean for w in fraud_kws):
            return IncidentType.FINANCIAL_FRAUD

        # If user explicitly mentions "bank account" or "accounts" without phone loss
        if ("account" in lower or "bank" in lower) and not has_phone:
            return IncidentType.FINANCIAL_FRAUD

        # Fallback if only phone indicator is present without explicit loss indicator
        if has_phone:
            return IncidentType.LOST_PHONE

        return IncidentType.UNKNOWN

    @classmethod
    def process_initial_statement(
        cls,
        text: str,
        preferred_language: str = "hi-IN"
    ) -> GuidanceResponse:
        clean_text = text.strip()
        incident_type = cls.classify_incident(clean_text)
        urgency = SafetyEngine.assess_urgency(clean_text, is_accident=(incident_type == IncidentType.ROAD_ACCIDENT))

        # Initial confirmed facts
        confirmed_facts: Dict[str, Any] = {
            "initial_statement": clean_text
        }
        uncertain_facts: Dict[str, Any] = {}

        playbook = get_playbook(incident_type)
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []

        # Emergency Road Accident Path
        if incident_type == IncidentType.ROAD_ACCIDENT:
            message = (
                f"{SafetyEngine.MANDATORY_EMERGENCY_PROMPT} "
                "Are you and the involved persons currently in a safe location away from moving traffic?"
            )
            spoken = (
                "If someone is in immediate danger, call 112 now. "
                "Are you currently in a safe location away from traffic?"
            )
            return GuidanceResponse(
                message=message,
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=UrgencyLevel.EMERGENCY,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question="Are you in a safe location away from oncoming traffic?",
                next_action="Move to safety away from traffic and call 112 immediately if anyone is injured.",
                source_references=sources,
                requires_confirmation=False,
                requires_emergency_escalation=True,
                current_step=1,
                total_steps=len(playbook_steps),
                playbook_steps=playbook_steps
            )

        # Financial Fraud Path
        elif incident_type == IncidentType.FINANCIAL_FRAUD:
            message = (
                "I understand that money was deducted from your account. "
                "Was this transaction authorized or approved by you in any way?"
            )
            spoken = "I understand money was deducted from your account. Did you authorize or approve this transaction?"
            return GuidanceResponse(
                message=message,
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=urgency,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question="Was this transaction authorized by you?",
                next_action="Confirm whether you recognized or approved the deduction.",
                source_references=sources,
                requires_confirmation=True,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=len(playbook_steps),
                playbook_steps=playbook_steps
            )

        # Lost Phone Path
        elif incident_type == IncidentType.LOST_PHONE:
            message = (
                "I understand your mobile phone is missing. "
                "Do you believe the phone was stolen, or are you unsure where you left it?"
            )
            spoken = "Do you think your phone was stolen, or are you unsure where you left it?"
            return GuidanceResponse(
                message=message,
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=urgency,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question="Do you believe the device was stolen or misplaced?",
                next_action="Identify if the device is lost or stolen to determine whether to block the SIM immediately.",
                source_references=sources,
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=len(playbook_steps),
                playbook_steps=playbook_steps
            )

        # Unknown / Unclear Path
        else:
            message = (
                "I couldn't clearly identify the specific incident. "
                "Could you briefly describe what happened? For example: money deducted without permission, lost phone, or a road accident?"
            )
            spoken = "I could not identify the situation. Please explain what happened in your own words."
            return GuidanceResponse(
                message=message,
                spoken_message=spoken,
                incident_id="",
                incident_type=IncidentType.UNKNOWN,
                urgency=UrgencyLevel.UNCLEAR,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question="What type of incident did you experience?",
                next_action="Explain your situation in plain speech or select an incident type.",
                source_references=[],
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=0,
                total_steps=0,
                playbook_steps=[]
            )

    @classmethod
    def advance_conversation(
        cls,
        state: IncidentState,
        user_reply: str
    ) -> GuidanceResponse:
        reply_lower = user_reply.lower().strip()
        playbook = get_playbook(state.incident_type)
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []

        # --- FINANCIAL FRAUD ADAPTIVE QUESTIONS ---
        if state.incident_type == IncidentType.FINANCIAL_FRAUD:
            if state.current_step <= 1:
                is_unauthorized = any(w in reply_lower for w in ["no", "nahi", "not", "didn't", "never", "unauthorized", "scam"])
                state.confirmed_facts["transaction_authorized"] = not is_unauthorized
                state.current_step = 2

                if is_unauthorized:
                    message = (
                        "Confirmed: The transaction was unauthorized. "
                        "What type of payment was it? (UPI, Debit/Credit Card, or Net Banking?)"
                    )
                    spoken = "Understood, this was unauthorized. Was it a UPI payment, card payment, or bank transfer?"
                    question = "What type of transaction was it? (UPI, Card, Net Banking)"
                    next_action = "Identify the payment channel to apply the correct blocking procedure."
                else:
                    message = (
                        "If you authorized the transaction, this may be a merchant dispute or delayed delivery. "
                        "Did you receive the goods or services, or was the amount deducted twice?"
                    )
                    spoken = "Did you receive what you paid for, or was the amount charged twice?"
                    question = "Did you receive the goods/services or was it a duplicate debit?"
                    next_action = "Check order status with the merchant before initiating a bank chargeback."

                return GuidanceResponse(
                    message=message,
                    spoken_message=spoken,
                    incident_id=state.incident_id,
                    incident_type=state.incident_type,
                    urgency=state.urgency,
                    confirmed_facts=state.confirmed_facts,
                    uncertain_facts=state.uncertain_facts,
                    question=question,
                    next_action=next_action,
                    source_references=sources,
                    requires_confirmation=False,
                    requires_emergency_escalation=False,
                    current_step=state.current_step,
                    total_steps=len(playbook_steps),
                    playbook_steps=playbook_steps
                )

            elif state.current_step == 2:
                payment_mode = "Electronic Transfer"
                if "upi" in reply_lower:
                    payment_mode = "UPI"
                elif "card" in reply_lower or "debit" in reply_lower or "credit" in reply_lower:
                    payment_mode = "Card Payment"
                elif "net banking" in reply_lower or "transfer" in reply_lower:
                    payment_mode = "Net Banking"

                state.confirmed_facts["transaction_type"] = payment_mode
                state.current_step = 3

                message = (
                    f"Recorded payment type as {payment_mode}. "
                    "Next immediate action: Contact your bank's official fraud helpline right now to freeze your account. "
                    "Under RBI guidelines (Circular RBI/2017-18/15), reporting within 72 hours limits your customer liability to ZERO."
                )
                spoken = (
                    f"Recorded as {payment_mode}. "
                    "Call your bank right now to freeze the account. Reporting within 72 hours limits your liability to zero."
                )
                return GuidanceResponse(
                    message=message,
                    spoken_message=spoken,
                    incident_id=state.incident_id,
                    incident_type=state.incident_type,
                    urgency=UrgencyLevel.URGENT,
                    confirmed_facts=state.confirmed_facts,
                    uncertain_facts=state.uncertain_facts,
                    question="Have you notified your bank or obtained a dispute ticket number?",
                    next_action="Call your bank's official fraud number printed on your debit card.",
                    source_references=sources,
                    requires_confirmation=False,
                    requires_emergency_escalation=False,
                    current_step=state.current_step,
                    total_steps=len(playbook_steps),
                    playbook_steps=playbook_steps
                )

            else:
                state.current_step = 4
                message = (
                    "Next critical step: Dial the National Cybercrime Helpline 1930 immediately. "
                    "Provide your transaction reference/UTR number. The 1930 network communicates directly with banking nodal officers to freeze suspect beneficiary wallets before funds are withdrawn."
                )
                spoken = "Dial 1930 now. This is India's National Cybercrime Helpline to freeze funds in transit."
                return GuidanceResponse(
                    message=message,
                    spoken_message=spoken,
                    incident_id=state.incident_id,
                    incident_type=state.incident_type,
                    urgency=UrgencyLevel.URGENT,
                    confirmed_facts=state.confirmed_facts,
                    uncertain_facts=state.uncertain_facts,
                    question="Did you receive an acknowledgment SMS or ticket from 1930?",
                    next_action="Dial 1930 and file an online report on cybercrime.gov.in.",
                    source_references=sources,
                    requires_confirmation=False,
                    requires_emergency_escalation=False,
                    current_step=state.current_step,
                    total_steps=len(playbook_steps),
                    playbook_steps=playbook_steps
                )

        # --- ROAD ACCIDENT ADAPTIVE QUESTIONS ---
        elif state.incident_type == IncidentType.ROAD_ACCIDENT:
            if state.current_step <= 1:
                state.confirmed_facts["safety_assessed"] = True
                state.current_step = 2
                message = (
                    "Understood. Are there any visible injuries, and roughly how many people require medical attention? "
                    "Also tell us your current location or nearest landmark."
                )
                spoken = "Are there any injuries? Please tell us how many people need medical help and your nearest landmark."
                return GuidanceResponse(
                    message=message,
                    spoken_message=spoken,
                    incident_id=state.incident_id,
                    incident_type=state.incident_type,
                    urgency=UrgencyLevel.EMERGENCY,
                    confirmed_facts=state.confirmed_facts,
                    uncertain_facts=state.uncertain_facts,
                    question="How many people are injured, and what is your nearest landmark?",
                    next_action="Provide location details so NIRNAY can prepare your 112 emergency briefing script.",
                    source_references=sources,
                    requires_confirmation=False,
                    requires_emergency_escalation=True,
                    current_step=state.current_step,
                    total_steps=len(playbook_steps),
                    playbook_steps=playbook_steps
                )
            else:
                state.confirmed_facts["location_and_injuries"] = user_reply
                state.current_step = 3
                message = (
                    "Your Emergency Call Briefing has been prepared below. "
                    "Under the Good Samaritan Law (Motor Vehicles Act Section 134A), you are legally protected when assisting accident victims. "
                    "Review the briefing and tap 'Dial 112' to initiate the call."
                )
                spoken = "Your emergency call briefing is ready. Tap Dial 112 to connect with emergency services."
                return GuidanceResponse(
                    message=message,
                    spoken_message=spoken,
                    incident_id=state.incident_id,
                    incident_type=state.incident_type,
                    urgency=UrgencyLevel.EMERGENCY,
                    confirmed_facts=state.confirmed_facts,
                    uncertain_facts=state.uncertain_facts,
                    question=None,
                    next_action="Call 112 and read the factual emergency briefing.",
                    source_references=sources,
                    requires_confirmation=False,
                    requires_emergency_escalation=True,
                    current_step=state.current_step,
                    total_steps=len(playbook_steps),
                    playbook_steps=playbook_steps
                )

        # --- LOST PHONE ADAPTIVE QUESTIONS ---
        elif state.incident_type == IncidentType.LOST_PHONE:
            if state.current_step <= 1:
                is_stolen = any(w in reply_lower for w in ["stolen", "chori", "theft", "snatched"])
                state.confirmed_facts["loss_nature"] = "Stolen" if is_stolen else "Misplaced"
                state.current_step = 2
                message = (
                    f"Noted: Device is marked as {state.confirmed_facts['loss_nature']}. "
                    "Step 1: Contact your mobile network operator immediately to deactivate your SIM card. "
                    "This prevents anyone from intercepting OTPs for your bank accounts or WhatsApp."
                )
                spoken = "Call your mobile network operator right now to deactivate your SIM card."
                return GuidanceResponse(
                    message=message,
                    spoken_message=spoken,
                    incident_id=state.incident_id,
                    incident_type=state.incident_type,
                    urgency=UrgencyLevel.URGENT,
                    confirmed_facts=state.confirmed_facts,
                    uncertain_facts=state.uncertain_facts,
                    question="Have you contacted your telecom operator to block the SIM?",
                    next_action="Contact telecom operator (Airtel: 121, Jio: 198, Vi: 199).",
                    source_references=sources,
                    requires_confirmation=False,
                    requires_emergency_escalation=False,
                    current_step=state.current_step,
                    total_steps=len(playbook_steps),
                    playbook_steps=playbook_steps
                )
            else:
                state.current_step = 3
                message = (
                    "Next Step: File a lost property report (e-FIR/LDR) on your state police portal. "
                    "Once you have the police complaint number and IMEI, submit a blocking request on the official CEIR portal (ceir.gov.in) to blacklist the handset nationwide."
                )
                spoken = "File an online police lost report and block your device IMEI on the CEIR portal at ceir.gov.in."
                return GuidanceResponse(
                    message=message,
                    spoken_message=spoken,
                    incident_id=state.incident_id,
                    incident_type=state.incident_type,
                    urgency=UrgencyLevel.NORMAL,
                    confirmed_facts=state.confirmed_facts,
                    uncertain_facts=state.uncertain_facts,
                    question="Do you have your 15-digit IMEI number from the phone's bill or packaging box?",
                    next_action="Locate your IMEI number and register on ceir.gov.in.",
                    source_references=sources,
                    requires_confirmation=False,
                    requires_emergency_escalation=False,
                    current_step=state.current_step,
                    total_steps=len(playbook_steps),
                    playbook_steps=playbook_steps
                )

        return cls.process_initial_statement(user_reply, state.preferred_language)
