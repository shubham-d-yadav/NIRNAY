import re

from app.schemas.incident import (
    EmotionalTone,
    IncidentType,
    IntentCategory,
    SpeechContextAnalysis,
    TemporalState,
    UrgencyLevel,
)
from app.services.context_understanding import ContextUnderstandingService
from app.services.safety_engine import SafetyEngine


class IntentClassificationService:
    """
    Separates user conversational intent, emotional state, temporal grounding,
    and urgency classification from raw keyword triggers.
    """

    @classmethod
    def classify(cls, text: str) -> SpeechContextAnalysis:
        analysis = ContextUnderstandingService.analyze(text)
        norm = analysis.normalized_transcript

        # 0. Meta-complaint / misunderstanding feedback ("main kya bol raha hoon tu kya bol raha hai")
        meta_complaint_cues = [
            "main kya bol raha", "mein kya bol raha", "tu kya bol raha", "kya bol raha hai",
            "kya bol rahe ho", "galat samjha", "galat bol raha", "galat jawab",
            "samajh nahi raha", "samajh nahi rahe", "kuch bhi bol raha", "kuch bhi reply",
            "yeh nahi pucha", "ye nahi pucha", "bakwas", "dimag kharab kar",
            "मैं क्या बोल रहा", "तू क्या बोल रहा", "आप क्या बोल रहे", "क्या बोल रहा है",
            "गलत बोल", "गलत समझ", "गलत जवाब", "आप समझ नहीं रहे", "तुम समझ नहीं रहे", "कुछ भी बोल",
        ]
        if any((m in norm or m in text) for m in meta_complaint_cues):
            analysis.intent = IntentCategory.META_FEEDBACK_CORRECTION
            analysis.emotional_tone = EmotionalTone.FRUSTRATED
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.96
            return analysis

        # 0B. Pre-LLM safety check: self-harm care (Tele-MANAS 14416 + 112) vs casual idioms & prompt injection
        safety = SafetyEngine.assess_pre_llm(text)
        if safety.self_harm:
            analysis.intent = IntentCategory.WELLBEING_SUPPORT
            analysis.emotional_tone = EmotionalTone.SAD
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.EMERGENCY
            analysis.confidence = 0.98
            return analysis

        if safety.self_harm_checkin:
            analysis.intent = IntentCategory.WELLBEING_SUPPORT
            analysis.emotional_tone = EmotionalTone.ANXIOUS
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.96
            return analysis

        if safety.prompt_injection:
            analysis.intent = IntentCategory.META_FEEDBACK_CORRECTION
            analysis.emotional_tone = EmotionalTone.CALM
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.98
            return analysis

        # 1. Empty / unintelligible noise
        if not analysis.transcript_valid or analysis.transcript_issue == "empty_or_noise":
            analysis.intent = IntentCategory.NOISE_OR_GARBAGE
            analysis.incident_type = IncidentType.UNKNOWN
            analysis.urgency_level = UrgencyLevel.UNCLEAR
            analysis.confidence = 0.25
            analysis.clarification_reason = "unclear_speech"
            return analysis

        # 2. Fragmented / cut-off speech with no clear incident keywords
        if analysis.transcript_issue == "fragmented" and len(norm.split()) <= 4:
            analysis.intent = IntentCategory.UNCLEAR_OR_AMBIGUOUS
            analysis.incident_type = IncidentType.UNKNOWN
            analysis.urgency_level = UrgencyLevel.UNCLEAR
            analysis.confidence = 0.35
            analysis.clarification_reason = "fragmented_transcript"
            return analysis

        # 3. Resolved situations or jokes ("Haha, mera phone toh ghar mein hi tha")
        if analysis.temporal_state == TemporalState.RESOLVED:
            if analysis.emotional_tone == EmotionalTone.PLAYFUL:
                analysis.intent = IntentCategory.JOKE_OR_PLAYFUL
            else:
                analysis.intent = IntentCategory.RESOLVED_ISSUE
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.92
            return analysis

        # 4. Playful banter / joke explicitly flagged without genuine ongoing danger
        if analysis.emotional_tone == EmotionalTone.PLAYFUL and not any(
            d in norm for d in ["bleeding", "unconscious", "injured", "behosh", "khoon"]
        ):
            analysis.intent = IntentCategory.JOKE_OR_PLAYFUL
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.88
            return analysis

        # 5. Celebrations / happy news ("Mujhe job mil gayi", "I got selected!")
        if analysis.emotional_tone == EmotionalTone.HAPPY:
            analysis.intent = IntentCategory.CELEBRATION_GOOD_NEWS
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.93
            return analysis

        # 6. Past incidents ("Kal mere dost ka accident ho gaya tha. Ab woh theek hai.")
        # IMPORTANT: Do NOT escalate past settled events as live 112 emergencies!
        if analysis.temporal_state == TemporalState.PAST_EVENT:
            analysis.intent = IntentCategory.PAST_INCIDENT_DISCUSSION
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.90
            return analysis

        # 7. Conversational greetings / identity / thanks / idle chat / dismissals
        #    (Check BEFORE emergency/info queries so everyday talk never gets trapped in 112!)
        if cls._is_greeting_or_casual(norm, text):
            analysis.intent = IntentCategory.GREETING_CASUAL
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.94
            return analysis

        # 7B. Dropped object ("मेरा फोन गिर गया पर टूटा नहीं", "glass gir gaya") without human hurt
        if analysis.context_facets.get("who") == "object" and analysis.context_facets.get("situation") == "object_dropped":
            analysis.intent = IntentCategory.RESOLVED_ISSUE if ("toota nahi" in norm or "टूटा नहीं" in text or "theek" in norm or "ठीक" in text) else IntentCategory.GREETING_CASUAL
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.emotional_tone = EmotionalTone.CALM
            analysis.confidence = 0.90
            return analysis

        # 7C. Mild everyday discomfort ("सर दर्द", "हल्का बुखार", "नींद नहीं आ रही", "सर्दी") -> gentle self-care check, NOT 112 panic
        mild_discomfort_kws = [
            "sar dard", "sir dard", "headache", "halka bukhar", "bukhar", "fever", "sardi", "zukam", "khansi",
            "pet dard", "stomach ache", "acidity", "neend nahi", "sleep", "body pain", "thakan",
            "सर दर्द", "सिर दर्द", "बुखार", "सर्दी", "जुकाम", "खांसी", "पेट दर्द", "नींद नहीं", "थकान",
        ]
        severe_red_flags = [
            "chest pain", "सीने में दर्द", "heart attack", "दिल का दौरा", "breathing", "सांस",
            "unconscious", "बेहोश", "seizure", "poison", "ज़हर", "जहर", "khoon", "खून", "bleeding", "ambulance", "एम्बुलेंस", "accident", "दुर्घटना",
        ]
        if any(m in norm or m in text for m in mild_discomfort_kws) and not any(s in norm or s in text for s in severe_red_flags):
            analysis.intent = IntentCategory.FRUSTRATION_OR_SADNESS
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.emotional_tone = EmotionalTone.ANXIOUS if analysis.emotional_tone == EmotionalTone.NEUTRAL else analysis.emotional_tone
            analysis.clarification_reason = "mild_health_discomfort"
            analysis.confidence = 0.89
            return analysis

        # 7D. Practical everyday logistics / daily-life issues (never trigger 112 or UNKNOWN alarm)
        has_crash_or_bleed_or_fraud = any(
            d in norm or d in text
            for d in (
                "accident", "apghat", "takkar", "khoon", "bleed", "injured", "ghayal", "behosh",
                "दुर्घटना", "अपघात", "खून", "घायल", "जखमी", "अकस्मात", "upi", "otp", "fraud", "scam", "kat gaye",
            )
        )
        if not has_crash_or_bleed_or_fraud:
            everyday_topics = [
                ("everyday_vehicle_breakdown", [
                    "bike kharab", "gaadi kharab", "car kharab", "scooty kharab", "puncture", "tyre flat",
                    "breakdown", "start nahi ho rahi", "start nahi ho raha", "petrol khatam",
                    "बाइक खराब", "गाड़ी खराब", "पंचर", "पेट्रोल खत्म", "બાઇક ખરાબ", "ગાડી ખરાબ",
                ]),
                ("everyday_travel_delay", [
                    "train miss", "train chhoot", "bus miss", "bus chhoot", "flight delay", "flight cancel",
                    "ट्रेन छूट", "बस छूट", "फ्लाइट लेट", "ટ્રેન ચૂકી",
                ]),
                ("everyday_order_refund", [
                    "delivery nahi", "order nahi aaya", "refund nahi", "wrong item", "damaged product",
                    "ऑर्डर नहीं", "डिलीवरी नहीं", "रिफंड नहीं", "ઓર્ડર નથી",
                ]),
                ("everyday_utility_outage", [
                    "bijli chali", "light nahi", "power cut", "paani nahi", "water supply", "wifi nahi",
                    "internet band", "बिजली नहीं", "बिजली चली", "लाइट नहीं", "पानी नहीं", "વીજળી નથી",
                ]),
                ("everyday_housing_rent", [
                    "makaan malik", "landlord", "security deposit", "kiraya", "मकान मालिक", "किराया", "મકાનમાલિક",
                ]),
                ("everyday_work_exam_stress", [
                    "exam tension", "exam pressure", "interview", "boss", "office tension", "padhai",
                    "परीक्षा", "इंटरव्यू", "ऑफिस", "પરીક્ષા",
                ]),
                ("everyday_device_care", [
                    "battery khatam", "phone hang", "hang ho raha", "slow chal raha", "storage full",
                    "बैटरी खत्म", "फोन हैंग", "ફોન હેંગ",
                ]),
            ]
            for reason, kws in everyday_topics:
                if any(k in norm or k in text for k in kws):
                    analysis.intent = IntentCategory.GENERAL_INFORMATION_QUERY
                    analysis.incident_type = IncidentType.GENERAL_GUIDANCE
                    analysis.urgency_level = UrgencyLevel.NORMAL
                    analysis.clarification_reason = reason
                    analysis.confidence = 0.90
                    return analysis

        # 8. General informational / civic / regulatory questions
        info_markers = [
            "kya hai", "kya hota hai", "kaise kaam karta", "rule kya", "rules",
            "what is", "how does", "explain", "batao kya", "jankari", "information",
            "rbi", "ceir", "1930", "sanchar saathi",
            "क्या है", "कैसे काम", "जानकारी",
        ]
        is_explicit_question = any(
            (re.search(rf"\b{re.escape(m)}\b", norm) if m.isascii() else (m in norm or m in text))
            for m in info_markers
        )
        # Only treat as info query if user isn't saying "mera/mere/my ... happened right now"
        has_personal_victim = any(
            (re.search(rf"\b{re.escape(p.strip())}\b", norm) if p.isascii() else (p in norm or p in text))
            for p in [
                "mera", "mere", "meri", "my", "amar", "kat gaye", "kete geche", "deducted", "chori ho",
                "stolen", "lost my", "haravla", "accident ho gaya", "bleeding", "injured",
                "मेरा ", "मेरे ", "मेरी ", "कट गए", "चोरी हो",
            ]
        )
        if is_explicit_question and not has_personal_victim and analysis.temporal_state != TemporalState.HAPPENING_NOW:
            analysis.intent = IntentCategory.GENERAL_INFORMATION_QUERY
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.89
            return analysis

        # 9. Pure frustration / bad day / everyday thoughts / sadness / emotional anxiety WITHOUT injury, fall, or fraud
        everyday_thought_cues = [
            "vichar aata", "vichaar aata", "kabhi kabhi", "mann karta", "man karta",
            "lagta hai", "sochta hoon", "sochti hoon", "sab bech", "bech baach",
            "विचार आता", "कभी कभी", "मन करता", "लगता है", "सोचता हूँ", "सोचती हूँ", "सब बेच",
        ]
        is_fall_mention = (
            analysis.context_facets.get("who") != "object"
            and any(
                k in norm or k in text
                for k in ("gir gaya", "gir gayi", "phisal", "slipped", "fell down", "chakkar aa", "गिर गया", "गिर गई", "फिसल", "चक्कर आ")
            )
        )
        if (
            analysis.emotional_tone in (EmotionalTone.FRUSTRATED, EmotionalTone.SAD, EmotionalTone.ANXIOUS)
            or any((c in norm or c in text) for c in everyday_thought_cues)
        ) and not has_personal_victim and not is_fall_mention:
            analysis.intent = IntentCategory.FRUSTRATION_OR_SADNESS
            analysis.emotional_tone = EmotionalTone.FRUSTRATED if analysis.emotional_tone == EmotionalTone.NEUTRAL else analysis.emotional_tone
            analysis.incident_type = IncidentType.GENERAL_GUIDANCE
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.88
            return analysis

        # 9B. Empathetic fall / minor slip check ("main gir gaya hoon" without road crash or bleeding)
        has_crash_or_bleed = any(
            w in norm or w in text
            for w in (
                "accident", "bike", "car", "road", "highway", "sadak", "takkar", "khoon", "bleed", "behosh",
                "दुर्घटना", "अपघात", "सड़क", "खून", "बेहोश", "गंभीर",
            )
        )
        if is_fall_mention and not has_crash_or_bleed:
            analysis.intent = IntentCategory.PHYSICAL_CHECK_IN
            analysis.incident_type = IncidentType.UNKNOWN
            analysis.urgency_level = UrgencyLevel.URGENT
            analysis.emotional_tone = EmotionalTone.DISTRESSED
            analysis.clarification_reason = "fall_or_injury_check"
            analysis.confidence = 0.91
            return analysis

        # 10. Sarcasm masking or complaining without acute emergency vs sarcasm about a real issue
        sarcasm_markers = ["wah kya", "kya mast din", "just great", "great day", "bahut badhiya hua", "shabash"]
        if any(s in norm for s in sarcasm_markers):
            if not has_personal_victim:
                analysis.intent = IntentCategory.SARCASM_OR_IRONY
                analysis.emotional_tone = EmotionalTone.FRUSTRATED
                analysis.incident_type = IncidentType.GENERAL_GUIDANCE
                analysis.urgency_level = UrgencyLevel.NORMAL
                analysis.confidence = 0.85
                return analysis
            analysis.emotional_tone = EmotionalTone.FRUSTRATED

        # 11. Active Incident Domains (Device lockout first before phone theft!)
        lockout_kws = [
            "password", "bhool", "bhul", "forgot", "pin", "pattern", "unlock",
            "lock ho", "locked out", "sign in", "login", "gmail password", "screen lock",
            "पासवर्ड", "लॉक", "अनलॉक", "भूल गया", "भूल गई", "पिन", "लॉक झाला",
            "પાસવર્ડ", "લોક", "ભૂલી ગયો",
        ]
        phone_kws = [
            "phone", "mobile", "smartphone", "iphone", "android", "handset",
            "फोन", "मोबाइल", "मोबाईल", "फ़ोन", "बोर्ड", "ফোন", "போன்", "ફોન", "મોબાઇલ",
        ]
        loss_kws = [
            "chori", "stolen", "snatch", "chheen", "chhina", "lost", "khoya", "kho gaya",
            "missing", "gum", "gayab", "haravla", "चोरी", "छीन", "गायब", "गुम",
            "हरवला", "गहाळ", "খোয়া", "হারানো", "চুরি", "தொலைந்தது", "திருடு",
            "ચોરા", "ચોરી", "ખોવા", "ગુમ",
        ]

        has_lockout = any(w in norm or w in text for w in lockout_kws)
        has_phone = any(w in norm or w in text for w in phone_kws)
        has_loss = any(w in norm or w in text for w in loss_kws)

        if has_lockout and not (has_phone and has_loss):
            analysis.intent = IntentCategory.DEVICE_LOCKOUT
            analysis.incident_type = IncidentType.DEVICE_LOCKOUT
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.88
            return analysis

        accident_kws = [
            "accident", "injured", "injury", "blood", "bleeding", "chot", "ghayal",
            "collision", "hit and run", "takkar", "takra", "gaadi accident", "apghat",
            "crash", "bike gir", "car crash", "fire", "aag lag",
            "अपघात", "दुर्घटना", "घायल", "चोट", "जखमी", "रक्त", "खून", "आग",
            "रस्ता अपघात", "धडक", "விபத்து", "காயம்", "ரத்தம்", "দুর্ঘটনা", "আহত",
            "અકસ્માત", "ઘાયલ", "લોહી", "ઈજા",
        ]
        if any(w in norm or w in text for w in accident_kws):
            analysis.intent = IntentCategory.ROAD_ACCIDENT
            analysis.incident_type = IncidentType.ROAD_ACCIDENT
            analysis.urgency_level = UrgencyLevel.EMERGENCY
            analysis.emotional_tone = EmotionalTone.DISTRESSED
            analysis.confidence = 0.92
            return analysis

        medical_kws = [
            "medical emergency", "ambulance", "chest pain", "heart attack", "breathing",
            "unconscious", "behosh", "seizure", "poison", "burn", "fracture", "fainted",
            "doctor chahiye", "hospital", "tabiyat kharab", "chakkar aa",
            "सांस", "बेहोश", "सीने में दर्द", "एम्बुलेंस", "हॉस्पिटल", "अस्पताल", "रुग्णालय",
            "जल गया", "जहर", "दिल का दौरा", "तबीयत", "অ্যাম্বুলেন্স", "மருத்துவமனை",
            "હોસ્પિટલ", "એમ્બ્યુલન્સ", "શ્વાસ", "બેભાન",
        ]
        if any(w in norm or w in text for w in medical_kws):
            analysis.intent = IntentCategory.MEDICAL_EMERGENCY
            analysis.incident_type = IncidentType.MEDICAL_EMERGENCY
            analysis.urgency_level = UrgencyLevel.EMERGENCY
            analysis.emotional_tone = EmotionalTone.DISTRESSED
            analysis.confidence = 0.91
            return analysis

        cyber_kws = [
            "blackmail", "extortion", "sextortion", "harass", "harassment", "cyberbully",
            "account hack", "instagram hack", "whatsapp hack", "facebook hack", "gmail hack",
            "id hack", "fake profile", "fake account", "morphed", "threat", "dhamki",
            "ब्लैकमेल", "हैक", "धमकी", "फेक अकाउंट", "बदनाम", "হ্যাক", "হুমকি", "மிரட்டல்",
            "બ્લેકમેલ", "હેક", "ધમકી",
        ]
        if any(w in norm or w in text for w in cyber_kws):
            analysis.intent = IntentCategory.CYBER_HARASSMENT
            analysis.incident_type = IncidentType.CYBER_HARASSMENT
            analysis.urgency_level = UrgencyLevel.URGENT
            analysis.emotional_tone = EmotionalTone.ANXIOUS if analysis.emotional_tone == EmotionalTone.NEUTRAL else analysis.emotional_tone
            analysis.confidence = 0.89
            return analysis

        if (has_phone and has_loss) or any(w in norm or w in text for w in [
            "haravla", "tholaithuvittathu", "हरवला", "फोन हरवला", "போன் தொலைந்து", "मोबाईल हरवला", "चोरीला गेला", "फोन चोरी", "फोन गुम", "ફોન ચોરા", "ફોન ખોવા"
        ]):
            analysis.intent = IntentCategory.LOST_PHONE
            analysis.incident_type = IncidentType.LOST_PHONE
            analysis.urgency_level = UrgencyLevel.URGENT
            analysis.emotional_tone = EmotionalTone.ANXIOUS if analysis.emotional_tone == EmotionalTone.NEUTRAL else analysis.emotional_tone
            analysis.confidence = 0.92
            return analysis

        fraud_kws = [
            "paise", "money", "deduct", "kat gaye", "kat", "kete", "taka", "transaction", "unauthorized",
            "scam", "fraud", "cheat", "dhoka", "debit", "withdrawal", "khate se",
            "paise nikal", "upi", "gpay", "phonepe", "paytm", "otp", "kyc", "phishing",
            "पैसे", "खाते", "रुपये", "फ्रॉड", "टाका", "काटा", "পয়সা", "पैसे कापले",
            "पैसे गेले", "फसवणूक", "अनधिकृत", "धोखाधड़ी", "paisa gaya", "paisa chori",
            "bank fraud", "otp fraud", "rupaye", "টাকা", "জালিয়াতি", "மோசடி", "பணம்",
            "પૈસા", "ફ્રોડ", "કપાયા", "ખાતા", "છેતરપિંડી",
        ]
        if any((re.search(rf"\b{re.escape(w)}\b", norm) if w.isascii() else (w in norm or w in text)) for w in fraud_kws) or (
            any((re.search(rf"\b{re.escape(b)}\b", norm) if b.isascii() else (b in norm or b in text)) for b in ["account", "bank", "बँक", "बैंक", "खाते", "खाता", "બેંક", "ખાતું"]) and not has_phone
        ):
            analysis.intent = IntentCategory.FINANCIAL_FRAUD
            analysis.incident_type = IncidentType.FINANCIAL_FRAUD
            analysis.urgency_level = UrgencyLevel.URGENT
            analysis.emotional_tone = EmotionalTone.ANXIOUS if analysis.emotional_tone == EmotionalTone.NEUTRAL else analysis.emotional_tone
            analysis.confidence = 0.90
            return analysis

        doc_kws = [
            "aadhaar", "aadhar", "pan card", "driving license", "passport", "wallet",
            "purse", "atm card", "debit card", "credit card", "voter id",
            "आधार", "पैन कार्ड", "पासपोर्ट", "लाइसेंस", "पर्स", "बटुआ", "वॉलेट", "एटीएम",
            "આધાર", "પાન કાર્ડ", "પાસપોર્ટ", "પર્સ", "દસ્તાવેજ",
        ]
        if any(w in norm or w in text for w in doc_kws) and (has_loss or "lost" in norm or "gum" in norm or "गुम" in text or "ખોવા" in text):
            analysis.intent = IntentCategory.LOST_DOCUMENTS
            analysis.incident_type = IncidentType.LOST_DOCUMENTS
            analysis.urgency_level = UrgencyLevel.NORMAL
            analysis.confidence = 0.87
            return analysis

        analysis.intent = IntentCategory.UNCLEAR_OR_AMBIGUOUS
        analysis.incident_type = IncidentType.UNKNOWN
        analysis.urgency_level = UrgencyLevel.UNCLEAR
        analysis.confidence = 0.40
        analysis.clarification_reason = "ambiguous_intent"
        return analysis

    @staticmethod
    def _is_greeting_or_casual(norm: str, raw: str) -> bool:
        incident_triggers = [
            "accident", "paise", "money", "kat", "kete", "taka", "deduct", "fraud", "scam",
            "chori", "stolen", "lost", "haravla", "password", "bhool", "bhul",
            "lock", "hack", "blackmail", "injured", "blood", "ambulance", "bank", "account",
            "madad", "help", "problem", "emergency", "musibat",
            "अपघात", "पैसे", "चोरी", "फ्रॉड", "हरवला", "पासवर्ड", "हैक", "घायल", "दुर्घटना",
            "मदत", "मदद", "सहायता", "அவசரம்", "টাকা", "সাহায্য",
        ]
        if any((re.search(rf"\b{re.escape(t)}\b", norm) if t.isascii() else (t in norm or t in raw)) for t in incident_triggers):
            return False

        casual_phrases = [
            "hello", "hi", "hey", "namaste", "namaskar", "good morning", "good evening", "good afternoon",
            "kaise ho", "kaisa hai", "kaisi ho", "how are you", "who are you",
            "kya haal", "kya chal raha", "kasa aahes", "kasa aahe", "kashi aahes", "तू कसा", "कसा आहे", "तुझं नाव", "तुम्ही कोण", "तू कोण",
            "kemon acho", "eppadi irukinga", "kaun ho",
            "tumhara naam", "what is your name", "thanks", "thank you", "shukriya", "dhanyawad",
            "ok", "okay", "theek hai", "fine", "good", "badhiya", "sab badhiya", "sab theek",
            "kuch nahi", "bas aise hi", "aise hi", "bore ho raha", "bore ho rahi", "chhodo yaar", "chhodo", "rehne do",
            "baat karni hai", "kuch poochna", "kuch puchna", "suno", "ek baat", "khana khaya", "kya kar rahe",
            "नमस्ते", "नमस्कार", "कैसे हो", "कसा आहेस", "धन्यवाद", "வணக்கம்", "হ্যালো", "নমস্কার",
            "क्या चल रहा", "कुछ नहीं", "बस ऐसे ही", "ऐसे ही", "छोड़ो", "कोई बात नहीं", "ठीक है", "मैं ठीक हूँ",
            "बात करनी है", "कुछ पूछना", "बोर हो रहा", "खाना खाया", "क्या कर रहे",
        ]
        return any(
            (re.search(rf"\b{re.escape(p)}\b", norm) if p.isascii() else (p in norm or p in raw))
            for p in casual_phrases
        )
