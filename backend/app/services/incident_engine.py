import re
from datetime import datetime, timezone
from typing import Dict, Any, Tuple, Optional, List
from app.schemas.incident import (
    IncidentType,
    UrgencyLevel,
    IncidentState,
    GuidanceResponse,
    PlaybookStep,
    TimelineEvent
)
from app.playbooks.registry import get_playbook, PLAYBOOK_REGISTRY
from app.services.safety_engine import SafetyEngine


class IncidentEngine:
    """
    Deterministic Incident Reasoning & Adaptive Guidance Engine.
    Features:
    - Auto Language Detection (Devanagari, Tamil, Bengali, Hinglish, English)
    - One Step at a Time Guidance with Safety Callouts & Stuck Alternates
    - Live Timeline Logging with Time-stamped Actions
    """

    @classmethod
    def detect_language(cls, text: str) -> str:
        # Check Devanagari script (Hindi / Marathi)
        if re.search(r"[\u0900-\u097F]", text):
            if any(w in text for w in ["आहे", "काय", "हरवला", "झाला"]):
                return "mr-IN"
            return "hi-IN"

        # Check Bengali script
        if re.search(r"[\u0980-\u09FF]", text):
            return "bn-IN"

        # Check Tamil script
        if re.search(r"[\u0B80-\u0BFF]", text):
            return "ta-IN"

        # Check Hinglish keywords
        lower = text.lower()
        hinglish_words = ["paise", "mera", "mere", "meri", "kya", "hua", "nahi", "kat", "chori", "gaya", "hai", "bataiye", "boliye", "shikayat", "gaadi"]
        if any(re.search(rf"\b{re.escape(w)}\b", lower) for w in hinglish_words):
            return "hi-IN"

        return "en-IN"

    @classmethod
    def classify_incident(cls, text: str) -> IncidentType:
        clean = text.strip()
        lower = clean.lower()

        # 1. Road Accident Keywords
        accident_kws = [
            "accident", "injured", "injury", "blood", "bleeding", "chot", "ghayal",
            "collision", "hit and run", "takkar", "takra", "gaadi accident", "apghat",
            "khiti", "vibaththu", "casualty", "अपघात", "दुर्घटना", "घायल", "चोट", "விபத்து"
        ]
        if any(w in lower or w in clean for w in accident_kws):
            return IncidentType.ROAD_ACCIDENT

        # 2. Lost / Stolen Phone Keywords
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

        if any(w in lower or w in clean for w in ["haravla", "tholaithuvittathu", "हरवला", "फोन हरवला", "போன் தொலைந்து"]):
            return IncidentType.LOST_PHONE

        # 3. Financial Fraud Keywords
        fraud_kws = [
            "paise", "money", "deduct", "kete", "cut", "kat gaye", "taka",
            "transaction", "unauthorized", "scam", "fraud",
            "debit", "withdrawal", "khate se", "paise nikal",
            "पैसे", "खाते", "रुपये", "फ्रॉड", "टাকা", "কাটা", "পয়সা"
        ]
        if any(w in lower or w in clean for w in fraud_kws):
            return IncidentType.FINANCIAL_FRAUD

        if ("account" in lower or "bank" in lower) and not has_phone:
            return IncidentType.FINANCIAL_FRAUD

        if has_phone:
            return IncidentType.LOST_PHONE

        return IncidentType.UNKNOWN

    @classmethod
    def get_time_string(cls) -> str:
        return datetime.now().strftime("%I:%M %p")

    @classmethod
    def process_initial_statement(
        cls,
        text: str,
        preferred_language: str = "hi-IN"
    ) -> GuidanceResponse:
        clean_text = text.strip()
        detected_lang = cls.detect_language(clean_text)
        incident_type = cls.classify_incident(clean_text)
        urgency = SafetyEngine.assess_urgency(clean_text, is_accident=(incident_type == IncidentType.ROAD_ACCIDENT))

        playbook = get_playbook(incident_type)
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []
        first_step = playbook_steps[0] if playbook_steps else None

        time_now = cls.get_time_string()

        # Build initial confirmed facts and timeline
        confirmed_facts: Dict[str, Any] = {
            "initial_statement": clean_text
        }
        uncertain_facts: Dict[str, Any] = {}

        # Initial Timeline Event
        incident_label_en = {
            IncidentType.ROAD_ACCIDENT: "an accident",
            IncidentType.FINANCIAL_FRAUD: "unauthorized transaction / fraud",
            IncidentType.LOST_PHONE: "a lost phone",
            IncidentType.UNKNOWN: "an incident"
        }.get(incident_type, "an incident")

        incident_label_hi = {
            IncidentType.ROAD_ACCIDENT: "सड़क दुर्घटना",
            IncidentType.FINANCIAL_FRAUD: "अनधिकृत लेनदेन / धोखाधड़ी",
            IncidentType.LOST_PHONE: "फोन गुमशुदगी",
            IncidentType.UNKNOWN: "घटना"
        }.get(incident_type, "घटना")

        timeline = [
            TimelineEvent(
                timestamp_formatted=time_now,
                description=f"You reported {incident_label_en}",
                description_hi=f"आपने {incident_label_hi} की सूचना दी",
                step_number=1
            )
        ]

        # Emergency Road Accident Path
        if incident_type == IncidentType.ROAD_ACCIDENT:
            message_en = "Call 112 immediately. State your exact location and condition of the injured."
            message_hi = "112 पर कॉल करें। जगह बताइए और घायल की हालत बताइए।"
            spoken = message_hi if detected_lang in ["hi-IN", "mr-IN"] else message_en

            return GuidanceResponse(
                message=message_en,
                message_hi=message_hi,
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=UrgencyLevel.EMERGENCY,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question="Are you in a safe location away from oncoming traffic?",
                question_hi="क्या आप चलते ट्रैफिक से दूर सुरक्षित जगह पर हैं?",
                next_action="Move to safety away from traffic and call 112 immediately.",
                next_action_hi="ट्रैफिक से दूर सुरक्षित हटें और तुरंत 112 पर कॉल करें।",
                source_references=sources,
                requires_confirmation=False,
                requires_emergency_escalation=True,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )

        # Financial Fraud Path
        elif incident_type == IncidentType.FINANCIAL_FRAUD:
            message_en = "Call your bank's 24x7 fraud helpline to freeze your account. Reporting within 72 hours limits liability to ZERO under RBI rules."
            message_hi = "तुरंत अपने बैंक की 24x7 हेल्पलाइन पर कॉल करके खाता और कार्ड ब्लॉक करवाएं। RBI के अनुसार 72 घंटे में सूचना देने पर देनदारी शून्य होती है।"
            spoken = message_hi if detected_lang in ["hi-IN", "mr-IN"] else message_en

            return GuidanceResponse(
                message=message_en,
                message_hi=message_hi,
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=urgency,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question="Was this transaction authorized by you?",
                question_hi="क्या यह लेनदेन आपकी अनुमति से हुआ था?",
                next_action="Confirm whether the transaction was unauthorized to block the card/account.",
                next_action_hi="पुष्टि करें कि क्या यह अनधिकृत लेनदेन है ताकि खाता सुरक्षित किया जा सके।",
                source_references=sources,
                requires_confirmation=True,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )

        # Lost Phone Path
        elif incident_type == IncidentType.LOST_PHONE:
            message_en = "Call your mobile network operator immediately to deactivate your SIM card and stop OTP interception."
            message_hi = "अपने मोबाइल नेटवर्क ऑपरेटर को कॉल करके तुरंत सिम ब्लॉक करवाएं ताकि कोई आपके बैंक OTP न चुरा सके।"
            spoken = message_hi if detected_lang in ["hi-IN", "mr-IN"] else message_en

            return GuidanceResponse(
                message=message_en,
                message_hi=message_hi,
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=urgency,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question="Do you believe the phone was stolen, or are you unsure where you left it?",
                question_hi="क्या आपको लगता है फोन चोरी हुआ है या कहीं रखकर भूल गए हैं?",
                next_action="Call your telecom operator to block the SIM card.",
                next_action_hi="सिम कार्ड ब्लॉक करवाने के लिए ऑपरेटर से संपर्क करें।",
                source_references=sources,
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )

        # Unknown / Unclear Path
        else:
            message_en = "Tell us what happened in your own words. Choose from Accident, Phone Stolen, UPI Fraud, or speak naturally."
            message_hi = "क्या हुआ? अपनी भाषा में बताएं। एक्सीडेंट, फोन चोरी, या UPI फ्रॉड में से चुनें।"
            spoken = message_hi if detected_lang in ["hi-IN", "mr-IN"] else message_en

            return GuidanceResponse(
                message=message_en,
                message_hi=message_hi,
                spoken_message=spoken,
                incident_id="",
                incident_type=IncidentType.UNKNOWN,
                urgency=UrgencyLevel.UNCLEAR,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question="What type of situation are you facing?",
                question_hi="आपको किस प्रकार की समस्या का सामना करना पड़ रहा है?",
                next_action="Tap and speak or select an incident type below.",
                next_action_hi="माइक दबाकर बोलें या नीचे दिए गए विकल्पों में से चुनें।",
                source_references=[],
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=0,
                current_step_data=None,
                playbook_steps=[],
                timeline_events=timeline,
                photos=[]
            )

    @classmethod
    def advance_conversation(
        cls,
        state: IncidentState,
        user_reply: str
    ) -> GuidanceResponse:
        """Alias handling conversational reply, advancing step or recording detail."""
        cls.add_user_detail(state, user_reply)
        return cls.advance_to_next_step(state)

    @classmethod
    def advance_to_next_step(
        cls,
        state: IncidentState
    ) -> GuidanceResponse:
        playbook = get_playbook(state.incident_type)
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []

        next_step_idx = state.current_step + 1
        time_now = cls.get_time_string()

        # Mark current step completed in timeline
        current_step_obj = playbook_steps[state.current_step - 1] if state.current_step <= len(playbook_steps) else None
        if current_step_obj:
            state.timeline_events.append(
                TimelineEvent(
                    timestamp_formatted=time_now,
                    description=f"You marked Step {state.current_step} ({current_step_obj.title}) completed",
                    description_hi=f"आपने चरण {state.current_step} ({current_step_obj.title_hi}) पूरा चिह्नित किया",
                    step_number=state.current_step
                )
            )
            if state.current_step not in state.completed_steps:
                state.completed_steps.append(state.current_step)

        # If more steps remain
        if next_step_idx <= len(playbook_steps):
            state.current_step = next_step_idx
            step_obj = playbook_steps[next_step_idx - 1]

            # Contextual follow-up question per step
            question_en = None
            question_hi = None
            if state.incident_type == IncidentType.FINANCIAL_FRAUD:
                if next_step_idx == 2:
                    question_en = "Was it a UPI transaction, card payment, or net banking?"
                    question_hi = "क्या यह UPI लेनदेन, कार्ड पेमेंट या नेट बैंकिंग था?"
                elif next_step_idx == 3:
                    question_en = "Have you noted down your transaction UTR / Reference number?"
                    question_hi = "क्या आपने अपना UTR / रेफरेंस नंबर नोट कर लिया है?"
            elif state.incident_type == IncidentType.ROAD_ACCIDENT:
                if next_step_idx == 2:
                    question_en = "Are you and the injured away from active vehicular traffic?"
                    question_hi = "क्या आप और घायल व्यक्ति चालू ट्रैफिक से सुरक्षित दूरी पर हैं?"
            elif state.incident_type == IncidentType.LOST_PHONE:
                if next_step_idx == 2:
                    question_en = "Do you have another device to suspend UPI / net banking?"
                    question_hi = "क्या आपके पास नेट बैंकिंग बंद करने के लिए कोई अन्य डिवाइस है?"

            return GuidanceResponse(
                message=step_obj.instruction,
                message_hi=step_obj.instruction_hi,
                spoken_message=step_obj.instruction_hi if state.detected_language in ["hi-IN", "mr-IN"] else step_obj.instruction,
                incident_id=state.incident_id,
                incident_type=state.incident_type,
                urgency=state.urgency,
                detected_language=state.detected_language,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                question=question_en,
                question_hi=question_hi,
                next_action=step_obj.title,
                next_action_hi=step_obj.title_hi,
                source_references=sources,
                requires_confirmation=False,
                requires_emergency_escalation=(state.incident_type == IncidentType.ROAD_ACCIDENT),
                current_step=state.current_step,
                total_steps=len(playbook_steps),
                current_step_data=step_obj,
                completed_steps=state.completed_steps,
                playbook_steps=playbook_steps,
                timeline_events=state.timeline_events,
                photos=state.photos
            )
        else:
            # All steps completed
            state.timeline_events.append(
                TimelineEvent(
                    timestamp_formatted=time_now,
                    description="All guidance steps marked completed",
                    description_hi="सभी मार्गदर्शन चरण पूर्ण हो गए",
                    step_number=len(playbook_steps)
                )
            )
            last_step = playbook_steps[-1] if playbook_steps else None
            return GuidanceResponse(
                message="All recommended initial steps have been completed. You can create a formal complaint draft or review your incident record.",
                message_hi="सभी अनुशंसित प्रारंभिक चरण पूरे हो गए हैं। आप औपचारिक शिकायत पत्र तैयार कर सकते हैं या रिकॉर्ड देख सकते हैं।",
                spoken_message="सभी चरण पूरे हो गए हैं। आप शिकायत पत्र तैयार कर सकते हैं।" if state.detected_language in ["hi-IN", "mr-IN"] else "All steps are completed. You can generate a complaint draft.",
                incident_id=state.incident_id,
                incident_type=state.incident_type,
                urgency=state.urgency,
                detected_language=state.detected_language,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                next_action="Review your incident record or create a complaint draft below.",
                next_action_hi="नीचे अपना रिकॉर्ड देखें या शिकायत ड्राफ्ट बनाएं।",
                source_references=sources,
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=len(playbook_steps),
                total_steps=len(playbook_steps),
                current_step_data=last_step,
                completed_steps=state.completed_steps,
                playbook_steps=playbook_steps,
                timeline_events=state.timeline_events,
                photos=state.photos
            )

    @classmethod
    def add_user_detail(
        cls,
        state: IncidentState,
        detail_text: str
    ) -> GuidanceResponse:
        time_now = cls.get_time_string()
        clean = detail_text.strip()
        state.confirmed_facts[f"detail_step_{state.current_step}_{time_now}"] = clean

        state.timeline_events.append(
            TimelineEvent(
                timestamp_formatted=time_now,
                description=f"You added details: '{clean[:40]}...'",
                description_hi=f"आपने विवरण जोड़ा: '{clean[:40]}...'",
                step_number=state.current_step
            )
        )

        playbook = get_playbook(state.incident_type)
        playbook_steps = playbook.ordered_steps if playbook else []
        current_step_obj = playbook_steps[state.current_step - 1] if state.current_step <= len(playbook_steps) else None

        return GuidanceResponse(
            message=f"Details recorded. {current_step_obj.instruction if current_step_obj else ''}",
            message_hi=f"विवरण दर्ज कर लिया गया है। {current_step_obj.instruction_hi if current_step_obj else ''}",
            spoken_message=f"विवरण दर्ज कर लिया गया है।" if state.detected_language in ["hi-IN", "mr-IN"] else "Details recorded.",
            incident_id=state.incident_id,
            incident_type=state.incident_type,
            urgency=state.urgency,
            detected_language=state.detected_language,
            confirmed_facts=state.confirmed_facts,
            uncertain_facts=state.uncertain_facts,
            next_action=current_step_obj.title if current_step_obj else None,
            next_action_hi=current_step_obj.title_hi if current_step_obj else None,
            source_references=playbook.sources if playbook else [],
            requires_confirmation=False,
            requires_emergency_escalation=(state.incident_type == IncidentType.ROAD_ACCIDENT),
            current_step=state.current_step,
            total_steps=len(playbook_steps),
            current_step_data=current_step_obj,
            completed_steps=state.completed_steps,
            playbook_steps=playbook_steps,
            timeline_events=state.timeline_events,
            photos=state.photos
        )
