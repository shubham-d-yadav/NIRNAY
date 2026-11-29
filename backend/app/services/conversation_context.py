import re
from datetime import datetime
from typing import Dict, Any, Optional, Tuple

from app.schemas.incident import (
    IncidentState,
    IncidentType,
    UrgencyLevel,
    TimelineEvent,
)
from app.services.context_understanding import ContextUnderstandingService
from app.services.intent_classifier import IntentClassificationService


class ConversationContextService:
    """
    Maintains conversational continuity across turns:
    - Records previously asked questions
    - Resolves short answers ("Nahi", "Haan", "Yes", "No", "Unknown") against the last asked question
    - Applies user factual corrections & transcript updates cleanly without restarting the incident
    """

    @staticmethod
    def record_question(state: IncidentState, question: Optional[str]) -> None:
        if question and (not state.previous_questions or state.previous_questions[-1] != question):
            state.previous_questions.append(question)

    @classmethod
    def resolve_follow_up(cls, state: IncidentState, reply_text: str) -> Tuple[str, bool]:
        """
        Processes a follow-up answer or correction inside an existing incident session.
        Returns (semantic_resolution_kind, incident_resolved_or_changed).
        """
        clean = (reply_text or "").strip()
        norm = ContextUnderstandingService.normalize_text(clean)
        last_question = state.previous_questions[-1] if state.previous_questions else ""

        state.user_answers.append({
            "question": last_question,
            "answer": clean,
            "timestamp": datetime.now().strftime("%I:%M %p"),
        })

        # 1. Check if user says the problem was false alarm / already resolved / joke
        resolved_phrases = [
            "mil gaya", "ghar par mil gaya", "ghar mein mil gaya", "pocket mein",
            "mazaak", "just kidding", "ab theek hai", "false alarm", "refund ho gaya",
            "wapas aa gaya", "kuch nahi hua", "mil gayi", "ab koi problem nahi",
        ]
        if any(p in norm for p in resolved_phrases):
            state.corrections.append({
                "field": "status",
                "previous": state.incident_type.value,
                "corrected": "resolved",
                "note": clean,
            })
            state.incident_type = IncidentType.GENERAL_GUIDANCE
            state.urgency = UrgencyLevel.NORMAL
            state.confirmed_facts["resolution_update"] = clean
            state.uncertain_facts.pop("contradiction", None)
            state.timeline_events.append(
                TimelineEvent(
                    timestamp_formatted=datetime.now().strftime("%I:%M %p"),
                    description=f"Status updated: issue resolved or clarified ('{clean[:45]}')",
                    description_hi=f"स्थिति अपडेट: समस्या का समाधान स्पष्ट हुआ ('{clean[:45]}')",
                    step_number=state.current_step,
                )
            )
            return "resolved_update", True

        # 2. Check if user explicitly corrects a previously uncertain or confirmed fact
        # e.g., "15000 nahi 5000", "actually 15000 hai", "nahi mera matlab..."
        correction_trigger = any(
            c in norm for c in ["nahi mera matlab", "actually", "galat likha", "change kar", "correct", "correction", "nahi woh", "nahi wo"]
        ) or re.search(r"(\d+)\s+nahi\s+(\d+)", norm)

        if correction_trigger:
            amt_corr = re.search(r"(\d+)\s*(?:nahi|instead of|not)\s*(\d+)", norm)
            if amt_corr:
                old_val, new_val = amt_corr.group(1), amt_corr.group(2)
                state.corrections.append({"field": "amount", "previous": old_val, "corrected": new_val})
                state.confirmed_facts["amount_mentioned"] = f"Rs {new_val}"
                state.uncertain_facts.pop("amount", None)
            else:
                new_amt = re.search(r"(?:actually|correct(?:ed)?|matlab|hai)\s*(?:rs\.?|₹)?\s*(\d[\d,]*)", norm)
                if new_amt:
                    val = new_amt.group(1)
                    state.corrections.append({
                        "field": "amount",
                        "previous": str(state.confirmed_facts.get("amount_mentioned", "uncertain")),
                        "corrected": val,
                    })
                    state.confirmed_facts["amount_mentioned"] = f"Rs {val}"
                    state.uncertain_facts.pop("amount", None)
                else:
                    state.corrections.append({
                        "field": "user_correction",
                        "previous": state.original_transcript[:80],
                        "corrected": clean,
                    })
                    state.confirmed_facts["latest_correction"] = clean

            state.timeline_events.append(
                TimelineEvent(
                    timestamp_formatted=datetime.now().strftime("%I:%M %p"),
                    description=f"Fact corrected by user: '{clean[:45]}'",
                    description_hi=f"उपयोगकर्ता द्वारा तथ्य सुधारा गया: '{clean[:45]}'",
                    step_number=state.current_step,
                )
            )
            return "fact_corrected", False

        # 3. Context-aware yes/no resolution relative to the LAST ASKED QUESTION!
        is_no = norm in {"nahi", "na", "no", "nope", "bilkul nahi", "nahi hua", "nahi ki", "नहीं"}
        is_yes = norm in {"haan", "ha", "han", "yes", "yeah", "ji", "ji haan", "bilkul", "हाँ", "होय"}

        q_lower = last_question.lower()
        if (is_no or is_yes) and last_question:
            if "authorized" in q_lower or "permission" in q_lower or "अनुमति" in last_question or "परवानगी" in last_question:
                if is_no:
                    state.confirmed_facts["transaction_authorized"] = "No — Unauthorized transaction confirmed by user"
                    return "confirmed_unauthorized", False
                else:
                    state.confirmed_facts["transaction_authorized"] = "Yes — User interacted or entered credentials under deception"
                    return "confirmed_deception_scam", False
            if "safe" in q_lower or "traffic" in q_lower or "सुरक्षित" in last_question:
                state.confirmed_facts["user_safety_status"] = "Safe location confirmed" if is_yes else "Needs immediate move away from traffic"
                return "safety_answered", False
            if "stolen" in q_lower or "चोरी" in last_question:
                state.confirmed_facts["loss_nature"] = "Suspected theft" if is_yes else "Possibly misplaced / unsure"
                return "loss_nature_answered", False
            if "112" in q_lower or "injured" in q_lower or "घायल" in last_question:
                state.confirmed_facts["injury_or_emergency_answer"] = clean
                return "emergency_answered", False

        # 4. General entity merge & check if uncertain facts are now clarified (e.g. "5000")
        analysis = IntentClassificationService.classify(clean)
        if analysis.extracted_entities.get("amount_mentioned"):
            state.confirmed_facts["amount_mentioned"] = analysis.extracted_entities["amount_mentioned"]
            state.uncertain_facts.pop("amount", None)
        if analysis.extracted_entities.get("payment_channel"):
            state.confirmed_facts["payment_channel"] = analysis.extracted_entities["payment_channel"]
        if analysis.uncertain_segments:
            state.uncertain_facts.update(analysis.uncertain_segments)

        return "detail_recorded", False

    @classmethod
    def update_transcript(cls, state: IncidentState, edited_transcript: str) -> None:
        clean = (edited_transcript or "").strip()
        if clean and clean != state.original_transcript:
            state.corrections.append({
                "field": "transcript",
                "previous": state.original_transcript,
                "corrected": clean,
            })
            state.original_transcript = clean
            state.confirmed_facts["initial_statement"] = clean
