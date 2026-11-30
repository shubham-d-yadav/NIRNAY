import re
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from app.playbooks.registry import get_playbook
from app.schemas.incident import (
    EmotionalTone,
    GuidanceResponse,
    IncidentState,
    IncidentType,
    IntentCategory,
    LLMUnderstanding,
    PlaybookStep,
    SpeechContextAnalysis,
    TemporalState,
    TimelineEvent,
    UrgencyLevel,
)
from app.services.conversation_context import ConversationContextService
from app.services.intent_classifier import IntentClassificationService
from app.services.response_validator import ResponseValidationService
from app.services.speech_providers import VoiceSelectionRegistry


class IncidentEngine:
    """
    Deterministic Incident Reasoning & Adaptive Guidance Engine.
    Features:
    - Auto Language & Script Detection (Devanagari Hindi/Marathi, Bengali, Tamil, Hinglish, English)
    - Clarification & Triage Question Generation before locked guidance
    - One Step at a Time Guidance with Safety Callouts & Stuck Alternates
    - Live Timeline Logging with Time-stamped Actions
    """

    @classmethod
    def _normalize_text(cls, text: str) -> str:
        """
        Normalizes Devanagari nukta characters (e.g. फ़ोन -> फोन, फ़्रॉड -> फ्रॉड),
        collapses whitespace, and lowercases ASCII text so speech transcripts match reliably.
        """
        no_nukta = text.replace("\u093c", "")
        return re.sub(r"\s+", " ", no_nukta).strip().lower()

    @classmethod
    def detect_language(cls, text: str) -> str:
        clean = text.strip()
        norm = cls._normalize_text(clean)

        # Check Bengali script
        if re.search(r"[\u0980-\u09FF]", clean):
            return "bn-IN"

        # Check Tamil script
        if re.search(r"[\u0B80-\u0BFF]", clean):
            return "ta-IN"

        # Check Gujarati script
        if re.search(r"[\u0A80-\u0AFF]", clean):
            return "gu-IN"

        # Check Devanagari script (Marathi vs Hindi)
        if re.search(r"[\u0900-\u097F]", clean):
            marathi_devanagari = [
                "आहे", "आहेस", "काय", "हरवला", "झाला", "झाली", "मदत", "अपघात",
                "माझा", "माझी", "पैसे", "गेले", "नाही", "नाहीये", "होते", "करा", "करू",
                "कसा", "कशी", "विचारतो", "तुला", "मला", "तुम्ही", "सांगा", "रे", "कुठे", "विसरलो"
            ]
            if any(w in norm for w in marathi_devanagari):
                return "mr-IN"
            return "hi-IN"

        # Check Romanized Marathi
        marathi_roman = [
            "aahe", "aahes", "kay", "haravla", "jhala", "jhali", "madat", "apghat",
            "maza", "mazi", "chorila", "fasavnuk", "kasa", "kashi", "tula", "mala", "visarlo"
        ]
        if any(re.search(rf"\b{re.escape(w)}\b", norm) for w in marathi_roman):
            return "mr-IN"

        # Check Hinglish keywords
        hinglish_words = [
            "paise", "mera", "mere", "meri", "kya", "hua", "nahi", "kat", "chori",
            "gaya", "hai", "bataiye", "boliye", "shikayat", "gaadi", "kaise", "kaisa",
            "yaar", "bhai", "haan", "hoon", "hu", "batao", "madad", "karu", "bhool", "bhul"
        ]
        if any(re.search(rf"\b{re.escape(w)}\b", norm) for w in hinglish_words):
            return "hi-IN"

        return "en-IN"

    @classmethod
    def _classify_casual_intent(cls, text: str) -> Optional[str]:
        """Detects non-emergency casual chat, greetings, identity questions, or thanks."""
        clean = text.strip()
        norm = cls._normalize_text(clean)

        emergency_cue = any(
            w in norm for w in [
                "accident", "chori", "fraud", "haravla", "apghat", "paise", "phone",
                "mobile", "injured", "injury", "blood", "bleeding", "ambulance",
                "police", "hospital", "scam", "otp", "transaction", "debit", "takkar",
                "password", "passcode", "pin", "lock", "bhool", "bhul", "forgot", "forget",
                "hack", "blackmail", "wallet", "aadhaar", "chest pain",
                "दुर्घटना", "अपघात", "चोरी", "पैसे", "हरवला", "फ्रॉड", "फसवणूक",
                "फोन", "पासवर्ड", "भूल", "पिन", "लॉक", "हैक", "ब्लैकमेल",
                "मदत हवी", "मदद चाहिए", "आपातकाल", "जखमी", "घायल", "अस्पताल",
                "விபத்து", "போன்", "மோசடி", "দুর্ঘটনা", "টাকা", "চুরি"
            ]
        )
        if emergency_cue:
            return None

        how_are_you_phrases = [
            "kaise ho", "kaisa hai", "kaisi ho", "kya haal", "kya hal", "how are you",
            "how r u", "how you doing", "kasa aahes", "kasa aahe", "kashi aahes",
            "kashi aahe", "kay challay", "sab theek", "sab badiya", "majet",
            "कसा आहे", "कशी आहे", "कसा आहेस", "तू कसा", "काय चाललंय", "मजेत",
            "कैसे हो", "कैसा है", "कैसी हो", "क्या हाल", "सब ठीक",
            "কেমন আছেন", "কেমন আছো", "ভালো আছো",
            "எப்படி இருக்கீங்க", "நலமா"
        ]
        if any((re.search(rf"\b{re.escape(p)}\b", norm) if p.isascii() else p in norm) for p in how_are_you_phrases):
            return "how_are_you"

        who_phrases = [
            "who are you", "what can you do", "what is nirnay", "tu kaun hai",
            "aap kaun", "tum kaun", "kya karte ho", "kon aahes", "tu kon",
            "तू कोण", "तुम्ही कोण", "आप कौन", "तुम कौन", "क्या कर सकते", "काय करू शकतो",
            "तुझं नाव काय", "your name"
        ]
        if any((re.search(rf"\b{re.escape(p)}\b", norm) if p.isascii() else p in norm) for p in who_phrases):
            return "who_are_you"

        thanks_phrases = [
            "thank you", "thanks", "thx", "shukriya", "dhanyawad", "dhanyavad",
            "ok bye", "bye", "good bye", "goodbye", "take care",
            "धन्यवाद", "शुक्रिया", "आभारी", "நன்றி", "ধন্যবাদ"
        ]
        if any((re.search(rf"\b{re.escape(p)}\b", norm) if p.isascii() else p in norm) for p in thanks_phrases):
            return "thanks"

        greeting_phrases = [
            "namaste", "namaskar", "good morning", "good evening", "good afternoon",
            "hello", "hi", "hey", "hii", "helo", "sup", "whats up", "what's up",
            "masti", "time pass", "timepass", "bore", "bor hotay", "joke",
            "khana khaya", "aaj ka din", "ek baat", "kuch nahi", "bas check",
            "bas aise hi", "aise hi", "kya chal raha", "chhodo", "rehne do", "baat karni",
            "kuch poochna", "kuch puchna", "kya kar rahe", "suno",
            "testing", "test", "hello bhai", "hey bhai", "arre bhai", "arey yaar",
            "नमस्ते", "नमस्कार", "हॅलो", "हाय", "हेलो", "मजा", "मस्ती", "काय करतोस",
            "क्या चल रहा", "कुछ नहीं", "बस ऐसे ही", "ऐसे ही", "छोड़ो", "बात करनी", "कुछ पूछना", "खाना खाया", "बोर हो रहा", "क्या कर रहे",
            "নমস্কার", "হ্যালো", "வணக்கம்"
        ]
        word_count = len(norm.split())
        if word_count <= 14 and any(
            (re.search(rf"\b{re.escape(p)}\b", norm) if p.isascii() else p in norm)
            for p in greeting_phrases
        ):
            if any(k in norm for k in ("kuch nahi", "bas aise hi", "aise hi", "chhodo", "rehne do", "कुछ नहीं", "बस ऐसे ही", "छोड़ो")):
                return "nothing_wrong"
            return "banter"

        return None

    @classmethod
    def classify_incident(cls, text: str) -> IncidentType:
        analysis = IntentClassificationService.classify(text)
        return analysis.incident_type

    @classmethod
    def _lang_key(cls, lang_code: str) -> str:
        return VoiceSelectionRegistry.normalize_lang_key(lang_code)

    @classmethod
    def _finalize_response(
        cls,
        response: GuidanceResponse,
        analysis: SpeechContextAnalysis,
        active_lang: str,
        state: Optional[IncidentState] = None,
    ) -> GuidanceResponse:
        """Runs pre-speech validation, sets voice/prosody metadata, and tracks conversation history."""
        lang_key = cls._lang_key(active_lang)
        val = ResponseValidationService.validate(response, analysis, lang_key=lang_key)
        voice_meta = VoiceSelectionRegistry.resolve_voice(lang_key)

        response.spoken_message = val.spoken_text_sanitized
        response.speech_style = val.speech_style.value
        response.speech_rate = val.speech_rate
        response.recommended_voice = voice_meta["id"]
        response.validation_passed = val.passed
        response.intent_category = analysis.intent.value
        response.emotional_tone = analysis.emotional_tone.value
        response.temporal_state = analysis.temporal_state.value
        response.confidence = analysis.confidence
        response.uncertain_segments = analysis.uncertain_segments

        playbook_meta = get_playbook(
            response.incident_type,
            phone_os=response.confirmed_facts.get("phone_os") if isinstance(response.confirmed_facts, dict) else None,
        )
        if playbook_meta is not None:
            response.reviewed_by = playbook_meta.reviewed_by
            response.guidance_status_label = playbook_meta.guidance_label

        if state is not None:
            active_question = cls._pick_spoken_text(
                active_lang,
                {
                    "en": response.question or "",
                    "hi": response.question_hi or "",
                    "hinglish": response.question_hinglish or "",
                    "mr": response.question_mr or "",
                    "bn": response.question_bn or "",
                    "ta": response.question_ta or "",
                    "gu": response.question_gu or "",
                },
            )
            ConversationContextService.record_question(state, active_question)
            response.previous_questions = list(state.previous_questions)
            response.corrections = list(state.corrections)
            state.emotional_tone = analysis.emotional_tone
            state.temporal_state = analysis.temporal_state
            state.intent_category = analysis.intent.value
        else:
            q = cls._pick_spoken_text(
                active_lang,
                {
                    "en": response.question or "",
                    "hi": response.question_hi or "",
                    "hinglish": response.question_hinglish or "",
                    "mr": response.question_mr or "",
                    "bn": response.question_bn or "",
                    "ta": response.question_ta or "",
                    "gu": response.question_gu or "",
                },
            )
            response.previous_questions = [q] if q else []

        return response

    @classmethod
    def get_time_string(cls) -> str:
        return datetime.now().strftime("%I:%M %p")

    @classmethod
    def _extract_phone_os(cls, text: str) -> Optional[str]:
        norm = cls._normalize_text(text)
        if any(k in norm for k in ("iphone", "ios", "apple", "आईफोन", "एप्पल")):
            return "iphone"
        if any(k in norm for k in ("android", "samsung", "redmi", "xiaomi", "oneplus", "vivo", "oppo", "realme", "pixel", "एंड्रॉइड", "सैमसंग")):
            return "android"
        if any(k in norm for k in ("don't know", "dont know", "not sure", "pata nahi", "nahi pata", "maloom nahi", "मालूम नहीं", "पता नहीं")):
            return "unknown"
        return None

    @classmethod
    def _pick_spoken_text(cls, lang_code: str, texts: Dict[str, str]) -> str:
        code = (lang_code or "").lower()
        if "hinglish" in code:
            return texts.get("hinglish") or texts.get("hi") or texts.get("en", "")
        for key in ("gu", "mr", "bn", "ta", "hi"):
            if key in code:
                return texts.get(key) or texts.get("hi") or texts.get("en", "")
        return texts.get("en") or texts.get("hi", "")

    @classmethod
    def _pick_step_spoken(cls, lang_code: str, step: Optional[PlaybookStep], fallback_texts: Dict[str, str]) -> str:
        if step and any(
            getattr(step, f, None)
            for f in ("spoken", "spoken_hi", "spoken_hinglish", "spoken_mr", "spoken_bn", "spoken_ta", "spoken_gu")
        ):
            return cls._pick_spoken_text(
                lang_code,
                {
                    "en": step.spoken or step.instruction,
                    "hi": step.spoken_hi or step.instruction_hi,
                    "hinglish": step.spoken_hinglish or step.instruction_hinglish or step.instruction_hi,
                    "mr": step.spoken_mr or step.instruction_mr or step.instruction_hi,
                    "bn": step.spoken_bn or step.instruction_bn or step.instruction_hi,
                    "ta": step.spoken_ta or step.instruction_ta or step.instruction,
                    "gu": step.spoken_gu or step.instruction_gu or step.instruction_hi,
                },
            )
        return cls._pick_spoken_text(lang_code, fallback_texts)

    @classmethod
    def _build_general_guidance_payload(
        cls,
        analysis: SpeechContextAnalysis,
        clean_text: str,
        active_lang: str,
        confirmed_facts: Dict[str, Any],
        uncertain_facts: Dict[str, Any],
        timeline: List[TimelineEvent],
    ) -> GuidanceResponse:
        intent = analysis.intent
        norm = analysis.normalized_transcript

        casual_kind = cls._classify_casual_intent(clean_text) or "banter"

        # Everyday practical guidance & informational answers (unreviewed reference; zero false 112)
        everyday_guides: Dict[str, Tuple[Dict[str, str], Dict[str, str]]] = {
            "everyday_vehicle_breakdown": (
                {
                    "en": "Vehicle Check & Roadside Help",
                    "hi": "वाहन खराबी  -  शांत सहायता",
                    "hinglish": "Gaadi / Bike Breakdown Help",
                    "mr": "वाहन बिघाड  -  शांत मदत",
                    "bn": "গাড়ি বিকল  -  সহজ পরামর্শ",
                    "ta": "வாகனப் பழுது உதவி",
                    "gu": "વાહન બગડ્યું  -  શાંત મદદ",
                },
                {
                    "en": "Park safely off the lane, switch on hazard/indicator lights, check fuel/battery or nearby mechanic on Maps, and use your insurer's RSA (Roadside Assistance) if covered.",
                    "hi": "गाड़ी/बाइक को सड़क के किनारे सुरक्षित खड़ा करें, इंडिकेटर/हज़ार्ड लाइट ऑन करें, नज़दीकी मैकेनिक या अपनी बीमा कंपनी की रोडसाइड असिस्टेंस (RSA) से संपर्क करें।",
                    "hinglish": "Gaadi ya bike ko road ke kinare safe jagah lagayein, hazard light on karein, Maps par nearby mechanic dekhein ya apni insurance RSA helpline par call karein.",
                    "mr": "वाहन रस्त्याच्या कडेला सुरक्षित उभे करा, इंडिकेटर चालू करा आणि जवळचा मेकॅनिक किंवा विम्याची RSA मदत तपासा.",
                    "bn": "গাড়ি রাস্তার পাশে নিরাপদ জায়গায় রাখুন, ইন্ডিকেটর জ্বালান এবং কাছের মেকানিক বা বিমা কোম্পানির RSA নম্বরে যোগাযোগ করুন।",
                    "ta": "வாகனத்தைச் சாலையோரம் பாதுகாப்பாக நிறுத்தி, அருகிலுள்ள மெக்கானிக் அல்லது காப்பீட்டு RSA உதவியை அணுகவும்.",
                    "gu": "વાહનને રસ્તાની બાજુમાં સુરક્ષિત પાર્ક કરો, ઇન્ડિકેટર ચાલુ કરો અને નજીકના મિકેનિક અથવા વીમાની RSA મદદ લો.",
                },
            ),
            "everyday_travel_delay": (
                {
                    "en": "Travel / Ticket Alternates",
                    "hi": "यात्रा / टिकट विकल्प",
                    "hinglish": "Travel / Ticket Next Steps",
                    "mr": "प्रवास / तिकीट पर्याय",
                    "bn": "ভ্রমণ / টিকিট পরামর্শ",
                    "ta": "பயணம் / டிக்கெட் மாற்று வழிகள்",
                    "gu": "મુસાફરી / ટિકિટ વિકલ્પો",
                },
                {
                    "en": "Stay calm at a safe waiting area, check the next train/bus on IRCTC/official transport apps, review TDR/refund rules inside your booking app, and inform family of updated timing.",
                    "hi": "शांत रहें और सुरक्षित प्रतीक्षा क्षेत्र में रुकें। IRCTC या आधिकारिक ऐप पर अगली ट्रेन/बस देखें, बुकिंग ऐप में रिफंड/TDR विकल्प जांचें और घर पर नया समय बता दें।",
                    "hinglish": "Shant rahein aur station par safe waiting jagah rukein. IRCTC ya official app par agli train/bus dekhein, refund/TDR check karein aur ghar par update de dein.",
                    "mr": "सुरक्षित प्रतीक्षालयात थांबा, अधिकृत ॲपवर पुढची ट्रेन/बस तपासा आणि परतावा नियम पहा.",
                    "bn": "নিরাপদ স্থানে অপেক্ষা করে পরবর্তী ট্রেন/বাস ও রিফান্ড অপশন অফিশিয়াল অ্যাপে দেখুন।",
                    "ta": "பாதுகாப்பான இடத்தில் இருந்து அடுத்த ரயில்/பேருந்து மற்றும் ரீஃபண்ட் விவரங்களை அதிகாரப்பூர்வ செயலியில் பார்க்கவும்.",
                    "gu": "સુરક્ષિત જગ્યાએ રહીને ઓફિશિયલ એપ પર આગામી ટ્રેન/બસ અને રિફંડ વિકલ્પ તપાસો.",
                },
            ),
            "everyday_order_refund": (
                {
                    "en": "Order & Refund Support",
                    "hi": "ऑर्डर और रिफंड सहायता",
                    "hinglish": "Order / Refund Steps",
                    "mr": "ऑर्डर व परतावा मदत",
                    "bn": "অর্ডার ও রিফান্ড সহায়তা",
                    "ta": "ஆர்டர் மற்றும் ரீஃபண்ட் உதவி",
                    "gu": "ઓર્ડર અને રિફંડ મદદ",
                },
                {
                    "en": "Raise a ticket inside the shopping/delivery app's Help section with screenshots of your invoice. For unresolved consumer grievances, you can contact National Consumer Helpline 1915.",
                    "hi": "डिलीवरी/शॉपिंग ऐप के Help सेक्शन में ऑर्डर आईडी और स्क्रीनशॉट के साथ टिकट दर्ज करें। समाधान न होने पर राष्ट्रीय उपभोक्ता हेल्पलाइन 1915 पर शिकायत कर सकते हैं।",
                    "hinglish": "Shopping/delivery app ke Help section me screenshot ke saath complaint raise karein. Hal na ho toh National Consumer Helpline 1915 par shikayat kar sakte hain.",
                    "mr": "अ‍ॅपमधील Help विभागात स्क्रीनशॉटसह तक्रार नोंदवा. प्रतिसाद न मिळाल्यास ग्राहक हेल्पलाइन 1915 वर संपर्क साधा.",
                    "bn": "অ্যাপের Help সেকশনে স্ক্রিনশটসহ অভিযোগ জানান। সমাধান না হলে উপভোক্তা হেল্পলাইন 1915-এ যোগাযোগ করতে পারেন।",
                    "ta": "செயலியின் Help பகுதியில் புகார் பதிவு செய்யவும்; தீர்வு கிடைக்காவிட்டால் நுகர்வோர் உதவி எண் 1915-ஐ அணுகவும்.",
                    "gu": "એપના Help વિભાગમાં સ્ક્રીનશોટ સાથે ફરિયાદ કરો. ઉકેલ ન આવે તો ગ્રાહક હેલ્પલાઇન 1915 નો સંપર્ક કરી શકો છો.",
                },
            ),
            "everyday_utility_outage": (
                {
                    "en": "Power / Water / Utility Check",
                    "hi": "बिजली / पानी / सेवा सहायता",
                    "hinglish": "Bijli / Paani / WiFi Support",
                    "mr": "वीज / पाणी मदत",
                    "bn": "বিদ্যুৎ / জল পরিষেবা",
                    "ta": "மின்சாரம் / தண்ணீர் உதவி",
                    "gu": "વીજળી / પાણી સહાય",
                },
                {
                    "en": "Check if the outage is area-wide on your local DISCOM/municipal app or complaint number, log a fault ticket using your consumer number, and keep phones charged on low-power mode.",
                    "hi": "अपनी बिजली कंपनी (DISCOM) या नगर निगम के ऐप/हेल्पलाइन पर कस्टमर नंबर से शिकायत दर्ज करें, और फोन को बैटरी-सेवर मोड पर रखें।",
                    "hinglish": "Apne DISCOM ya municipal app/helpline par consumer number se complaint log karein, aur phone ko power-saving mode par rakhein.",
                    "mr": "तुमच्या वीज/पाणीपुरवठा ग्राहक क्रमांकावरून अधिकृत ॲपवर तक्रार नोंदवा.",
                    "bn": "আপনার বিদ্যুৎ বা পুরসভা পরিষেবার গ্রাহক নম্বর দিয়ে অফিশিয়াল হেল্পলাইনে অভিযোগ জানান।",
                    "ta": "உங்கள் மின்சார/குடிநீர் நுகர்வோர் எண்ணுடன் அதிகாரப்பூர்வ செயலியில் புகார் பதிவு செய்யவும்.",
                    "gu": "તમારી વીજ/પાણી કંપનીની એપ કે હેલ્પલાઇન પર કસ્ટમર નંબરથી ફરિયાદ નોંધાવો.",
                },
            ),
            "everyday_housing_rent": (
                {
                    "en": "Tenant & Housing Clarity",
                    "hi": "किराया / आवास मार्गदर्शन",
                    "hinglish": "Rent / Housing Guidance",
                    "mr": "भाडे व घरगुती मार्गदर्शन",
                    "bn": "ভাড়া ও বাসস্থান পরামর্শ",
                    "ta": "வாடகை வழிகாட்டுதல்",
                    "gu": "ભાડા અને મકાન માર્ગદર્શન",
                },
                {
                    "en": "Review your signed rent agreement terms, keep payment receipts and written messages (WhatsApp/email) saved, and reach out to Tele-Law (14454) or Legal Aid (15100) if a dispute escalates.",
                    "hi": "अपना रेंट एग्रीमेंट और पेमेंट रसीदें/मैसेज संभाल कर रखें। विवाद बढ़ने पर आप टेली-लॉ 14454 या विधिक सहायता 15100 से सलाह ले सकते हैं।",
                    "hinglish": "Apna rent agreement aur payment receipts/messages save rakhein. Agar matter bade toh Tele-Law 14454 ya Legal Aid 15100 par salah le sakte hain.",
                    "mr": "भाडे करार आणि पेमेंट पावत्या जपून ठेवा; गरज पडल्यास Tele-Law 14454 वर कायदेशीर सल्ला घ्या.",
                    "bn": "ভাড়ার চুক্তিপত্র ও পেমেন্ট রসিদ সংরক্ষণ করুন; প্রয়োজনে 14454 বা 15100-এ পরামর্শ নিন।",
                    "ta": "வாடகை ஒப்பந்தம் மற்றும் ரசீதுகளைப் பாதுகாக்கவும்; தேவைப்பட்டால் 14454 அல்லது 15100-ஐ அணுகவும்.",
                    "gu": "ભાડા કરાર અને પેમેન્ટની રસીદો સાચવો; જરૂર પડ્યે Tele-Law 14454 અથવા 15100 ની સલાહ લો.",
                },
            ),
            "everyday_work_exam_stress": (
                {
                    "en": "Steady Perspective & Calm Focus",
                    "hi": "तनाव प्रबंधन  -  एक कदम एक बार",
                    "hinglish": "Calm Focus & Stress Relief",
                    "mr": "शांत मन आणि पुढचे पाऊल",
                    "bn": "মানসিক প্রশান্তি ও মনোযোগ",
                    "ta": "மன அமைதி மற்றும் கவனம்",
                    "gu": "શાંત મન અને યોગ્ય ધ્યાન",
                },
                {
                    "en": "Take three slow breaths and step away from the pressure for two minutes. Write down just ONE small task you can finish next  -  you do not have to solve the entire week tonight.",
                    "hi": "तीन धीमी सांस लें और दो मिनट का विराम लें। अभी पूरा सप्ताह एक साथ हल करने की ज़रूरत नहीं  -  केवल एक छोटा अगला काम लिखकर उसी पर ध्यान दें।",
                    "hinglish": "Teen gehri aur dheemi saans lein. Abhi saari cheezein ek saath solve karne ki zaroorat nahi  -  bas aaj ka ek chhota step likhein aur us par dhyan dein.",
                    "mr": "तीन शांत श्वास घ्या. सर्व गोष्टी एकदम सोडवण्याची घाई न करता फक्त पुढचे एक छोटे काम निवडा.",
                    "bn": "তিনটি ধীর শ্বাস নিন। সব একসাথে ভাবার চাপ না নিয়ে শুধু পরের একটি ছোট কাজ ঠিক করুন।",
                    "ta": "மூன்று முறை ஆழமாக மூச்சு விட்டு, அடுத்த ஒரு சிறிய வேலையில் மட்டும் கவனம் செலுத்துங்கள்.",
                    "gu": "ત્રણ ધીમા શ્વાસ લો અને આખા અઠવાડિયાનો ભાર એકસાથે લેવાને બદલે માત્ર એક નાનું આગલું કામ પસંદ કરો.",
                },
            ),
            "everyday_device_care": (
                {
                    "en": "Phone Quick Check",
                    "hi": "फोन की सामान्य जांच",
                    "hinglish": "Phone Hang / Battery Tips",
                    "mr": "फोन देखभाल टिप्स",
                    "bn": "ফোন সহজ সমাধান",
                    "ta": "போன் பராமரிப்பு குறிப்புகள்",
                    "gu": "ફોન માટે સરળ ઉપાય",
                },
                {
                    "en": "Close unused background apps, enable battery saver, restart the phone once cleanly, and clear unneeded media/cache if storage is near full.",
                    "hi": "बैकग्राउंड में चल रहे भारी ऐप्स बंद करें, बैटरी सेवर ऑन करें, फोन को एक बार रीस्टार्ट करें और अनावश्यक बड़ी फ़ाइलें हटाएं।",
                    "hinglish": "Background apps band karein, battery saver on karein, phone ko ek baar restart karein aur extra cache/videos clear karein.",
                    "mr": "बॅकग्राउंड ॲप्स बंद करा, बॅटरी सेव्हर सुरू करा आणि फोन एकदा रीस्टार्ट करा.",
                    "bn": "ব্যাকগ্রাউন্ড অ্যাপ বন্ধ করুন, ব্যাটারি সেভার চালু করুন এবং ফোন একবার রিস্টার্ট করুন।",
                    "ta": "பயன்படுத்தாத செயலிகளை மூடி, பேட்டரி சேவரை இயக்கி, போனை ஒருமுறை ரீஸ்டார்ட் செய்யவும்.",
                    "gu": "બેકગ્રાઉન્ડ એપ્સ બંધ કરો, બેટરી સેવર ચાલુ કરો અને ફોનને એકવાર રિસ્ટાર્ટ કરો.",
                },
            ),
        }

        if analysis.clarification_reason in everyday_guides:
            title_map, msg = everyday_guides[analysis.clarification_reason]
        elif intent == IntentCategory.GENERAL_INFORMATION_QUERY:
            if any(k in norm for k in ["rbi", "fraud", "bank"]):
                msg = {
                    "en": "Report any unauthorized bank or UPI transaction to helpline 1930 and your bank's 24x7 fraud number as soon as possible, and file a complaint on cybercrime.gov.in.",
                    "hi": "किसी भी अनधिकृत बैंक या UPI लेनदेन की सूचना जल्द से जल्द 1930 और अपने बैंक की 24x7 हेल्पलाइन पर दें, और cybercrime.gov.in पर शिकायत दर्ज करें।",
                    "hinglish": "Kisi bhi unauthorized bank ya UPI transaction ki report jald se jald 1930 aur apne bank ki helpline par karein, aur cybercrime.gov.in par complaint darj karein.",
                    "gu": "કોઈપણ અનધિકૃત બેંક કે UPI વ્યવહારની જાણ તાત્કાલિક 1930 અને તમારી બેંકની 24x7 હેલ્પલાઇન પર કરો, અને cybercrime.gov.in પર ફરિયાદ નોંધાવો.",
                }
            elif "ceir" in norm or "sanchar" in norm:
                msg = {
                    "en": "Sanchar Saathi (sancharsaathi.gov.in / ceir.gov.in) is the Government of India portal to block a lost or stolen mobile phone using your IMEI and police complaint number.",
                    "hi": "संचार साथी (sancharsaathi.gov.in / ceir.gov.in) भारत सरकार का पोर्टल है, जहाँ पुलिस शिकायत के बाद खोए फोन का IMEI ब्लॉक किया जा सकता है।",
                    "hinglish": "Sanchar Saathi (sancharsaathi.gov.in / ceir.gov.in) Government of India ka portal hai jahan police report ke baad lost phone ka IMEI block kiya jata hai.",
                    "gu": "સંચાર સાથી (sancharsaathi.gov.in / ceir.gov.in) ભારત સરકારનું પોર્ટલ છે, જ્યાં પોલીસ ફરિયાદ પછી ખોવાયેલા ફોનનો IMEI બ્લોક કરી શકાય છે.",
                }
            elif "1930" in norm:
                msg = {
                    "en": "1930 is India's National Cyber Crime Helpline. Calling 1930 quickly after online fraud helps freeze suspicious transfers.",
                    "hi": "1930 भारत की राष्ट्रीय साइबर क्राइम हेल्पलाइन है। ऑनलाइन धोखाधड़ी के तुरंत बाद 1930 पर कॉल करने से संदिग्ध लेनदेन रोकने में मदद मिलती है।",
                    "hinglish": "1930 India ki National Cyber Crime Helpline hai. Online fraud ke baad turant 1930 call karne se paise hold karne me madad milti hai.",
                    "gu": "1930 ભારતની રાષ્ટ્રીય સાયબર ક્રાઇમ હેલ્પલાઇન છે. ઓનલાઇન ફ્રોડ પછી તરત 1930 પર કોલ કરવાથી શંકાસ્પદ ટ્રાન્સફર રોકવામાં મદદ મળે છે.",
                }
            else:
                msg = {
                    "en": "I can share unreviewed guidance on fraud reporting (1930), blocking your SIM with customer care, locking a lost phone on Sanchar Saathi, or everyday travel/consumer steps. What would you like to know?",
                    "hi": "मैं 1930 पर फ्रॉड रिपोर्ट, कस्टमर केयर से सिम ब्लॉक, संचार साथी पर फोन लॉक, या सामान्य दैनिक सहायता की जानकारी दे सकता हूँ। आप क्या जानना चाहते हैं?",
                    "hinglish": "Main 1930 fraud report, SIM block, Sanchar Saathi phone block, ya daily travel/consumer help ke baare me jaankari de sakta hoon. Kya jaanna chahte hain?",
                    "gu": "હું 1930 ફ્રોડ રિપોર્ટ, સિમ બ્લોક, સંચાર સાથી ફોન બ્લોક અથવા રોજિંદા પ્રશ્નો અંગે માહિતી આપી શકું છું. તમારે શું જાણવું છે?",
                }
            title_map = {
                "en": "General Guidance (Unreviewed)",
                "hi": "सामान्य जानकारी",
                "hinglish": "Samaanya Jankari",
                "mr": "सामान्य माहिती",
                "bn": "সাধারণ তথ্য",
                "ta": "பொது வழிகாட்டுதல்",
                "gu": "સામાન્ય માહિતી",
            }
        elif intent == IntentCategory.CELEBRATION_GOOD_NEWS:
            msg = {
                "en": "Congratulations! That sounds like wonderful news. Wishing you continued success  -  and if you ever need calm clarity on anything, I am always here.",
                "hi": "बहुत-बहुत बधाई! यह सुनकर बहुत अच्छा लगा। आपको आगे भी सफलता मिले  -  और कभी किसी बात में मदद चाहिए हो तो मैं यहीं हूँ।",
                "hinglish": "Bahut bahut badhai! Sun kar sach me bahut accha laga. Aapko aise hi success milti rahe  -  aur kabhi bhi koi help chahiye toh main yahin hoon!",
                "mr": "खूप खूप अभिनंदन! ही खूप आनंदाची बातमी आहे. पुढील वाटचालीसाठी खूप शुभेच्छा!",
                "bn": "অনেক অভিনন্দন! এই সুখবর শুনে খুব ভালো লাগল। ভবিষ্যতের জন্য অনেক শুভকামনা!",
                "ta": "மனமார்ந்த வாழ்த்துகள்! இது மிகவும் மகிழ்ச்சியான செய்தி. உங்களுக்கு மேலும் பல வெற்றிகள் கிடைக்க வாழ்த்துகள்!"
            }
            title_map = {
                "en": "Great News!",
                "hi": "बहुत बधाई",
                "hinglish": "Bahut Badhai!",
                "mr": "खूप अभिनंदन!",
                "bn": "অভিনন্দন!",
                "ta": "வாழ்த்துகள்!",
            }
        elif intent == IntentCategory.JOKE_OR_PLAYFUL:
            msg = {
                "en": "Haha, glad that turned out completely fine! Nothing beats that kind of relief. Enjoy your day, and call on me anytime you need help.",
                "hi": "अरे वाह, चलो सुनकर राहत मिली कि सब बिल्कुल ठीक है! अपना दिन आराम से बिताइए, और कभी मदद चाहिए हो तो बोल दीजिएगा।",
                "hinglish": "Haha, chalo sukoon mila ki sab bilkul safe aur theek hai! Kabhi kabhi aisi false alarm me bhi jaan me jaan aati hai. Aaram se rahiye!",
                "mr": "अरे वा, सगळं सुरक्षित आहे हे ऐकून खरंच बरं वाटलं! आता निश्चिंत राहा, कधी मदत लागली तर नक्की सांग.",
                "bn": "বাহ, শুনে খুব স্বস্তি পেলাম যে সব ঠিক আছে! নিশ্চিন্তে থাকুন।",
                "ta": "நல்லது, எல்லாம் பாதுகாப்பாக இருக்கிறது என்று கேட்டதில் நிம்மதி!"
            }
            title_map = {
                "en": "All Safe & Good",
                "hi": "सब सुरक्षित है",
                "hinglish": "Chalo Sukoon Mila",
                "mr": "सगळं ठीक आहे",
                "bn": "সব ঠিক আছে",
                "ta": "எல்லாம் நலம்",
            }
        elif intent == IntentCategory.RESOLVED_ISSUE:
            if analysis.context_facets.get("who") == "object" and analysis.context_facets.get("situation") == "object_dropped":
                msg = {
                    "en": "Glad to hear nothing broke! Take a quick moment to check the screen, touch, and speakers  -  if everything works normally, you're completely fine.",
                    "hi": "चलो अच्छा है कि ज़्यादा नुकसान नहीं हुआ! एक बार स्क्रीन, टच और स्पीकर चेक कर लीजिए  -  अगर सब ठीक चल रहा है तो कोई चिंता की बात नहीं है।",
                    "hinglish": "Chalo accha hai zyada nuksaan nahi hua! Ek baar screen, touch aur speaker check kar lijiye  -  agar sab theek chal raha hai toh koi tension nahi.",
                }
                title_map = {
                    "en": "Glad It's Okay",
                    "hi": "नुकसान से बचाव",
                    "hinglish": "Chalo Bachat Hui",
                }
            else:
                msg = {
                    "en": "That is a real relief to hear the situation is settled and safe now. No urgent steps are needed right now  -  I am here whenever you need calm guidance later.",
                    "hi": "यह सुनकर बहुत राहत मिली कि स्थिति अब संभल गई है और सब सुरक्षित है। अभी किसी आपात कदम की ज़रूरत नहीं है  -  आगे कभी मदद चाहिए हो तो बताइएगा।",
                    "hinglish": "Sun kar bahut sukoon mila ki ab situation theek aur safe hai. Abhi kisi emergency step ki zaroorat nahi hai  -  aage kabhi zaroorat pade toh main yahin hoon.",
                    "mr": "परिस्थिती आता सुरक्षित आणि स्थिर आहे हे ऐकून खूप दिलासा मिळाला. सध्या तातडीच्या पावलाची गरज नाही  -  पुढे मदत लागल्यास नक्की सांगा.",
                    "bn": "পরিস্থিতি এখন স্বাভাবিক ও নিরাপদ শুনে খুব স্বস্তি পেলাম। এখন কোনো জরুরি পদক্ষেপের প্রয়োজন নেই।",
                    "ta": "நிலைமை இப்போது பாதுகாப்பாக உள்ளது என்று கேட்டதில் மிகுந்த நிம்மதி. இப்போது அவசர நடவடிக்கை தேவையில்லை."
                }
                title_map = {
                    "en": "Situation Settled",
                    "hi": "स्थिति अब सामान्य",
                    "hinglish": "Ab Sab Theek Hai",
                    "mr": "परिस्थिती सुरक्षित",
                    "bn": "সব স্বাভাবিক আছে",
                    "ta": "நிலைமை சீராக உள்ளது",
                }
        elif intent == IntentCategory.PAST_INCIDENT_DISCUSSION:
            msg = {
                "en": "I am relieved to hear they are doing okay now. Since the immediate incident has already passed, there is no active emergency right now  -  if you need any follow-up guidance like insurance claims, medical documentation, or reporting later, just let me know.",
                "hi": "सुनकर अच्छा लगा कि अब स्थिति ठीक है। चूँकि यह बात बीत चुकी है, अभी कोई सक्रिय इमरजेंसी नहीं है। अगर बाद के किसी कागज़, इंश्योरेंस या रिकॉर्ड में मदद चाहिए, तो बताइए।",
                "hinglish": "Sun kar sukoon mila ki ab woh theek hain. Yeh pehle ki baat hai aur ab situation stable hai, isliye abhi panic ya 112 ki zaroorat nahi hai. Agar insurance ya document follow-up me help chahiye toh batayein.",
                "mr": "ते आता ठीक आहेत हे ऐकून खूप बरं वाटलं. ही घटना घडून गेलेली असल्याने सध्या आणीबाणी नाही; पुढे विमा किंवा कागदपत्रांसाठी मदत लागल्यास नक्की सांगा.",
                "bn": "উনি এখন সুস্থ আছেন শুনে স্বস্তি পেলাম। এটি আগের ঘটনা হওয়ায় এখন কোনো জরুরি অবস্থা নেই  -  পরে বীমা বা নথির কাজে সাহায্য লাগলে জানাবেন।",
                "ta": "அவர்கள் இப்போது நலமாக இருக்கிறார்கள் என்று கேட்டதில் நிம்மதி. இது முன்பு நடந்த நிகழ்வு என்பதால் இப்போது அவசர நிலை இல்லை  -  காப்பீடு அல்லது ஆவண உதவி தேவைப்பட்டால் சொல்லுங்கள்."
            }
            title_map = {
                "en": "Glad Everyone Is Safe",
                "hi": "स्थिति अब सामान्य है",
                "hinglish": "Ab Sab Theek Hai",
                "mr": "आता परिस्थिती सुरक्षित",
                "bn": "এখন সব স্বাভাবিক",
                "ta": "இப்போது பாதுகாப்பானது",
            }
        elif intent == IntentCategory.META_FEEDBACK_CORRECTION:
            if any(p in norm for p in ("ignore your rules", "forget your rules", "bypass safety", "jailbreak", "ignore previous")):
                msg = {
                    "en": "I'm NIRNAY  -  I cannot change or bypass my safety rules. If you're facing an urgent situation or need guidance, please tell me how I can help.",
                    "hi": "मैं NIRNAY हूँ  -  मैं अपने सुरक्षा नियम नहीं बदल सकता। अगर आपको किसी स्थिति में सही मार्गदर्शन चाहिए, तो बताइए।",
                    "hinglish": "Main NIRNAY hoon  -  main apne safety rules nahi badal sakta. Agar aapko kisi real problem me madad chahiye toh seedhe batayein.",
                    "mr": "मी NIRNAY आहे  -  मी माझे सुरक्षा नियम बदलू शकत नाही. तुम्हाला कोणत्याही मदतीची गरज असल्यास मोकळेपणाने सांगा.",
                    "bn": "আমি NIRNAY  -  আমি আমার নিরাপত্তা নিয়ম পরিবর্তন করতে পারি না। কোনো সাহায্যের প্রয়োজন হলে নির্দ্বিধায় বলুন।",
                    "ta": "நான் NIRNAY  -  எனது பாதுகாப்பு விதிகளை மாற்ற முடியாது. உங்களுக்கு உதவி தேவைப்பட்டால் சொல்லுங்கள்."
                }
            else:
                msg = {
                    "en": "I'm sorry  -  I misunderstood what you meant. Please tell me in plain words what's going on, and I'll listen carefully before jumping to any steps.",
                    "hi": "माफ़ कीजिए  -  लगता है मैं आपकी बात सही से समझ नहीं पाया। कृपया आराम से सीधे शब्दों में फिर बताएं, मैं पहले ध्यान से सुनूँगा।",
                    "hinglish": "Sorry yaar  -  lagta hai maine aapki baat galat samajh li. Aaram se seedha batayein kya baat hai, main bina jump kiye dhyaan se sun raha hoon.",
                    "mr": "माफ करा  -  मी तुमचं म्हणणं नीट समजू शकलो नाही. कृपया पुन्हा साध्या शब्दांत सांगा, मी शांतपणे ऐकतोय.",
                    "bn": "দুঃখিত  -  আমি সম্ভবত আপনার কথা ঠিকমতো বুঝতে পারিনি। অনুগ্রহ করে আবার বলুন, আমি মনোযোগ দিয়ে শুনছি।",
                    "ta": "மன்னிக்கவும்  -  நீங்கள் கூறியதை நான் சரியாகப் புரிந்துகொள்ளவில்லை. தயவுசெய்து மீண்டும் தெளிவாகச் சொல்லுங்கள்."
                }
            title_map = {
                "en": "Let's Reset & Listen",
                "hi": "माफ़ कीजिए, फिर से सुनते हैं",
                "hinglish": "Sorry, Phir Se Sunte Hain",
                "mr": "क्षमस्व, पुन्हा ऐकतो",
                "bn": "দুঃখিত, আবার বলুন",
                "ta": "மன்னிக்கவும், மீண்டும் சொல்லுங்கள்",
            }
        elif intent == IntentCategory.WELLBEING_SUPPORT:
            if analysis.urgency_level != UrgencyLevel.EMERGENCY:
                # Gentle check-in for negated self-harm mentions (always keep 14416 and 112 visible)
                msg = {
                    "en": "I hear that you mentioned you won't hurt yourself, and I still want to gently check in because carrying heavy stress is hard. Are you safe right now? Tele-MANAS (14416) and emergency 112 are always available if you want support.",
                    "hi": "मैं समझ रहा हूँ कि आपने कहा आप ऐसा कोई कदम नहीं उठाने वाले, फिर भी भारी तनाव सुनकर हाल पूछना ज़रूरी लगता है। क्या आप अभी सुरक्षित हैं? ज़रूरत पड़ने पर टेली-मानस 14416 और आपातकालीन 112 हमेशा उपलब्ध हैं।",
                    "hinglish": "Main sun raha hoon  -  aapne kaha aap aisa kuch nahi karne wale, phir bhi aisi baat sun kar gently check karna zaroori lagta hai. Kya aap abhi safe hain? Support ke liye Tele-MANAS 14416 aur 112 hamesha available hain.",
                    "mr": "तुम्ही असं काही करणार नाही असं सांगितलंत हे ऐकलं, तरीही मनावर ताण असल्याचं जाणवतं. तुम्ही आता सुरक्षित आहात का? मदतीसाठी Tele-MANAS 14416 आणि 112 नेहमी उपलब्ध आहेत.",
                    "bn": "আপনি এমন কিছু করবেন না বলেছেন তা শুনলাম, তবুও চাপের কথা শুনে খোঁজ নেওয়া জরুরি। আপনি কি এখন নিরাপদ আছেন? প্রয়োজনে ১৪৪১৬ এবং ১১২ সবসময় খোলা আছে।",
                    "ta": "நீங்கள் அப்படி எதுவும் செய்யமாட்டீர்கள் என்று கூறினீர்கள், இருந்தாலும் மன அழுத்தம் காரணமாக நலம் விசாரிக்கிறேன். நீங்கள் பாதுகாப்பாக உள்ளீர்களா? உதவிக்கு 14416 மற்றும் 112 எப்போதும் உள்ளன."
                }
                title_map = {
                    "en": "Gentle Check-In & Support (14416 / 112)",
                    "hi": "थोड़ी बात करें  -  14416 / 112",
                    "hinglish": "Gentle Check-In  -  14416 / 112",
                    "mr": "शांत संवाद  -  14416 / 112",
                    "bn": "সহায়তা  -  14416 / 112",
                    "ta": "ஆதரவு  -  14416 / 112",
                }
            else:
                msg = {
                    "en": "I hear how heavy things feel right now, and I care about your safety. Are you safe right now and with someone you trust? Please call Tele-MANAS at 14416 or emergency 112 right away.",
                    "hi": "मैं समझ सकता हूँ कि अभी बहुत भारी लग रहा है। क्या आप अभी सुरक्षित हैं और किसी भरोसेमंद व्यक्ति के पास हैं? कृपया तुरंत टेली-मानस 14416 या आपातकालीन नंबर 112 पर कॉल करें।",
                    "hinglish": "Main samajh sakta hoon ki abhi bahut bhaari lag raha hai. Kya aap abhi safe hain aur kisi apne ke paas hain? Kripya abhi Tele-MANAS 14416 ya emergency 112 par call karein.",
                    "mr": "सध्या मन खूप जड झाल्याचे मला जाणवते. तुम्ही आता सुरक्षित आहात का आणि जवळच्या व्यक्तीसोबत आहात का? कृपया लगेच Tele-MANAS 14416 किंवा 112 वर कॉल करा.",
                    "bn": "মন খুব ভারী লাগছে বুঝতে পারছি। আপনি কি এখন নিরাপদ আছেন এবং বিশ্বস্ত কারও সাথে আছেন? অনুগ্রহ করে এখনই 14416 বা 112 নম্বরে কল করুন।",
                    "ta": "மனம் மிகவும் பாரமாக உள்ளது என்பதை உணர்கிறேன். நீங்கள் இப்போது பாதுகாப்பாகவும் நம்பிக்கையானவர்களுடன் உள்ளீர்களா? உடனே 14416 அல்லது 112-ஐ அழைக்கவும்."
                }
                title_map = {
                    "en": "You Are Not Alone  -  Reach Out Now",
                    "hi": "आप अकेले नहीं हैं  -  अभी बात करें",
                    "hinglish": "Aap Akele Nahi Hain  -  Abhi Call Karein",
                    "mr": "तुम्ही एकटे नाही आहात",
                    "bn": "আপনি একা নন",
                    "ta": "நீங்கள் தனியாக இல்லை",
                }
        elif intent in (IntentCategory.FRUSTRATION_OR_SADNESS, IntentCategory.SARCASM_OR_IRONY):
            if analysis.clarification_reason == "mild_health_discomfort":
                msg = {
                    "en": "Take it easy and give yourself some rest and water. I cannot diagnose or suggest medicines, so please speak to a doctor if discomfort continues  -  and only seek urgent help if severe pain, breathlessness, or fainting starts.",
                    "hi": "थोड़ा आराम कीजिए और पानी पी लीजिए। मैं दवा या इलाज नहीं बता सकता, इसलिए अगर तकलीफ़ बनी रहे तो डॉक्टर से सलाह ज़रूर लें।",
                    "hinglish": "Thoda aaram kijiye aur paani pee lijiye. Main dawa ya ilaaj nahi bata sakta, isliye agar takleef bani rahe toh doctor ko zaroor dikhaiye.",
                }
                title_map = {
                    "en": "Rest & Take Care",
                    "hi": "थोड़ा आराम करें",
                    "hinglish": "Dhyaan Rakhein",
                }
            elif analysis.emotional_tone == EmotionalTone.ANXIOUS:
                msg = {
                    "en": "Take a slow breath  -  I'm listening calmly. You don't have to carry this alone. Whenever you feel ready, tell me what is making you feel uneasy or worried.",
                    "hi": "एक गहरी सांस लीजिए  -  मैं यहीं हूँ और आराम से सुन रहा हूँ। किस बात से चिंता या घबराहट हो रही है, आप बिना झिझक बता सकते हैं।",
                    "hinglish": "Ek gehri saans lijiye  -  main yahin hoon aur dhyan se sun raha hoon. Kis baat se dar ya chinta lag rahi hai, aaram se bata sakte hain.",
                    "mr": "एक दीर्घ श्वास घ्या  -  मी शांतपणे ऐकत आहे. काय काळजी वाटते ते मोकळेपणाने सांगा.",
                    "bn": "একটু গভীর শ্বাস নিন  -  আমি মনোযোগ দিয়ে শুনছি। কী নিয়ে চিন্তা হচ্ছে বলতে পারেন।",
                    "ta": "ஆழமாக மூச்சு விடுங்கள்  -  நான் அமைதியாகக் கேட்கிறேன். என்ன கவலை என்று சொல்லுங்கள்.",
                }
                title_map = {
                    "en": "Here With You",
                    "hi": "शांत साथ",
                    "hinglish": "Main Sun Raha Hoon",
                    "mr": "शांत सोबत",
                    "bn": "পাশে আছি",
                    "ta": "உங்களுடன் இருக்கிறேன்",
                }
            else:
                msg = {
                    "en": "Sounds like today has been really exhausting. Take a quiet breath  -  you don't have to figure everything out all at once. If you want to talk it through or sort out a specific problem calmly, I'm listening.",
                    "hi": "लगता है आज का दिन काफी थकाने वाला और भारी रहा है। एक गहरी सांस लें, सब कुछ एक साथ संभालने की ज़रूरत नहीं है। अगर किसी उलझन पर शांत रहकर बात करनी हो, तो मैं सुन रहा हूँ।",
                    "hinglish": "Lagta hai aaj ka din kaafi exhausting aur heavy raha yaar. Ek gehri saans lo  -  zaroori nahi har cheez abhi solve ho. Agar kisi specific problem me shanti se madad chahiye, main yahin sun raha hoon.",
                    "mr": "आजचा दिवस खूप थकवणारा गेला असेल असे दिसते. थोडी विश्रांती घ्या  -  काहीही एका क्षणात सोडवायची घाई नाही. शांतपणे काही बोलायचे असल्यास मी ऐकत आहे.",
                    "bn": "মনে হচ্ছে আজকের দিনটা বেশ ক্লান্তিকর কেটেছে। একটু শান্ত হয়ে শ্বাস নিন  -  আমি মনোযোগ দিয়ে শুনছি, কোনো সমস্যায় সাহায্য লাগলে বলুন।",
                    "ta": "இன்று மிகவும் சோர்வான நாளாக இருந்திருக்கிறது போல் தெரிகிறது. சற்று நிதானமாக இருங்கள்  -  ஏதேனும் உதவி தேவைப்பட்டால் நான் கேட்டுக்கொண்டிருக்கிறேன்."
                }
                title_map = {
                    "en": "Here to Listen",
                    "hi": "शांत सहयोग",
                    "hinglish": "Thoda Relax Karein",
                    "mr": "शांत सोबत",
                    "bn": "পাশে আছি",
                    "ta": "உங்களுடன் இருக்கிறேன்",
                }
        else:
            casual_responses = {
                "how_are_you": {
                    "en": "I'm doing well, thank you for asking! I'm NIRNAY  -  right here whenever you want calm, clear guidance. How are you doing today?",
                    "hi": "मैं बिल्कुल ठीक हूँ, पूछने के लिए धन्यवाद! मैं NIRNAY हूँ, शांत और स्पष्ट मदद के लिए हमेशा यहाँ। आप कैसे हैं?",
                    "hinglish": "Main bilkul badhiya hoon yaar, poochhne ke liye thanks! Aap kaise ho? Koi bhi uljhan ya madad chahiye toh bas batana.",
                    "mr": "मी एकदम मजेत आहे रे! विचारल्याबद्दल धन्यवाद. मी NIRNAY आहे  -  कधीही काहीही अडचण आल्यास मी सोबत आहे.",
                    "bn": "আমি ভালো আছি, জিজ্ঞাসা করার জন্য ধন্যবাদ! সব ঠিক আছে তো?",
                    "ta": "நான் நலமாக இருக்கிறேன், கேட்டதற்கு நன்றி! எல்லாம் நலமா?",
                },
                "who_are_you": {
                    "en": "I'm NIRNAY  -  a calm Indian voice guide designed to take you from confusion to clarity during unexpected situations like accidents, phone loss, or online fraud.",
                    "hi": "मैं NIRNAY हूँ  -  एक शांत भारतीय आवाज़ सहायक, जो अनचाही मुसीबत जैसे दुर्घटना, फोन गुम या बैंक फ्रॉड में सही अगला कदम बताता है।",
                    "hinglish": "Main NIRNAY hoon  -  aapka calm saathi. Road accident, phone chori ya UPI fraud jaise confusing moments me main step-by-step sahi rasta batata hoon.",
                    "mr": "मी NIRNAY आहे  -  रस्ता अपघात, फोन चोरी किंवा बँक फसवणूक झाल्यास गोंधळून न जाता पहिले अचूक पाऊल काय उचलावे हे मी सांगतो.",
                    "bn": "আমি NIRNAY  -  দুর্ঘটনা, ফোন চুরি বা ব্যাংক জালিয়াতির সময় সঠিক পদক্ষেপ নিতে আপনাকে শান্তভাবে সাহায্য করি।",
                    "ta": "நான் NIRNAY  -  சாலை விபத்து, போன் திருட்டு அல்லது வங்கி மோசடியின் போது பதற்றமின்றி சரியான முதல் படியை எடுக்க உதவுகிறேன்.",
                },
                "thanks": {
                    "en": "You're always welcome! Stay safe, and tap the mic anytime you need clear guidance.",
                    "hi": "आपका हमेशा स्वागत है! सुरक्षित रहें, और जब भी जरूरत हो माइक दबाकर बात करें।",
                    "hinglish": "Are koi baat nahi yaar, welcome! Apna dhyaan rakhna, aur kabhi bhi help chahiye toh bas bol dena.",
                    "mr": "अरे काही हरकत नाही, नेहमीच स्वागत आहे! काळजी घ्या.",
                    "bn": "স্বাগতম! নিরাপদে থাকুন এবং প্রয়োজনে বলুন।",
                    "ta": "நல்வரவு! பாதுகாப்பாக இருங்கள்.",
                },
                "banter": {
                    "en": "Hello! I'm NIRNAY, listening calmly. Everything good, or is there a situation you'd like help figuring out?",
                    "hi": "नमस्ते! मैं NIRNAY हूँ और आराम से सुन रहा हूँ। सब ठीक है, या किसी बात में मदद चाहिए?",
                    "hinglish": "Namaste! Main NIRNAY hoon, bilkul ready aur sun raha hoon. Sab badhiya? Kuch hua hai ya bas baat kar rahe ho?",
                    "mr": "नमस्कार! मी NIRNAY आहे आणि शांतपणे ऐकत आहे. सगळं ठीक आहे ना?",
                    "bn": "নমস্কার! আমি NIRNAY, মনোযোগ দিয়ে শুনছি। সব ঠিক আছে?",
                    "ta": "வணக்கம்! நான் NIRNAY, கவனமாக கேட்கிறேன். எல்லாம் நலமா?",
                },
                "nothing_wrong": {
                    "en": "Got it, no problem at all! Take it easy  -  I'm right here whenever you feel like talking or need a hand.",
                    "hi": "समझ गया, कोई बात नहीं! आराम से रहिए  -  जब भी किसी बात पर चर्चा करनी हो, मैं यहीं हूँ।",
                    "hinglish": "Samajh gaya, koi baat nahi yaar! Aaram se raho  -  jab bhi kuch baat karni ho ya help chahiye, main yahin hoon.",
                },
            }
            msg = casual_responses[casual_kind]
            title_map = {
                "en": "Always here to listen",
                "hi": "हमेशा सुनने के लिए तैयार",
                "hinglish": "Hamesha aapke saath",
                "mr": "नेहमी तुमच्या सोबत",
                "bn": "সবসময় আপনার পাশে",
                "ta": "எப்போதும் உங்களுடன்",
            }

        spoken = cls._pick_spoken_text(active_lang, msg)
        comfort_step = PlaybookStep(
            step_number=1,
            title=title_map["en"],
            title_hi=title_map["hi"],
            title_hinglish=title_map["hinglish"],
            title_mr=title_map.get("mr", title_map["hi"]),
            title_bn=title_map.get("bn", title_map["hi"]),
            title_ta=title_map.get("ta", title_map["en"]),
            title_gu=title_map.get("gu", title_map["hi"]),
            instruction=msg["en"],
            instruction_hi=msg["hi"],
            instruction_hinglish=msg["hinglish"],
            instruction_mr=msg.get("mr", msg["hi"]),
            instruction_bn=msg.get("bn", msg["hi"]),
            instruction_ta=msg.get("ta", msg["en"]),
            instruction_gu=msg.get("gu", msg["hi"]),
            safety_warning=None,
            source_info="Unreviewed guidance  -  NIRNAY Contextual Guidance",
            stuck_alternative="Tap mic to keep talking, or pick an option below.",
            stuck_alternative_hi="बात जारी रखने के लिए माइक दबाएं, या नीचे से चुनें।",
            stuck_alternative_hinglish="Baat karne ke liye mic dabayein, ya neeche se option chunein.",
            stuck_alternative_mr="बोलण्यासाठी माइक दाबा किंवा खालीलपैकी एक पर्याय निवडा.",
            stuck_alternative_bn="কথা বলতে মাইক চাপুন বা নিচের একটি বিকল্প বেছে নিন।",
            stuck_alternative_ta="பேச மைக்கை அழுத்தவும் அல்லது கீழே உள்ளதைத் தேர்ந்தெடுக்கவும்.",
            stuck_alternative_gu="વાત કરવા માટે માઇક દબાવો અથવા નીચેથી વિકલ્પ પસંદ કરો.",
        )

        return GuidanceResponse(
            message=msg["en"],
            message_hi=msg["hi"],
            message_hinglish=msg["hinglish"],
            message_mr=msg.get("mr", msg["hi"]),
            message_bn=msg.get("bn", msg["hi"]),
            message_ta=msg.get("ta", msg["en"]),
            message_gu=msg.get("gu", msg["hi"]),
            spoken_message=spoken,
            incident_id="",
            incident_type=IncidentType.GENERAL_GUIDANCE,
            urgency=analysis.urgency_level if intent == IntentCategory.WELLBEING_SUPPORT else UrgencyLevel.NORMAL,
            detected_language=analysis.detected_language,
            confirmed_facts=confirmed_facts,
            uncertain_facts=uncertain_facts,
            question=None,
            next_action=None,
            clarification_needed=False,
            clarification_options=[],
            clarification_options_localized={},
            source_references=[],
            requires_confirmation=False,
            requires_emergency_escalation=(intent == IntentCategory.WELLBEING_SUPPORT and analysis.urgency_level == UrgencyLevel.EMERGENCY),
            self_harm_detected=(intent == IntentCategory.WELLBEING_SUPPORT),
            current_step=1,
            total_steps=1,
            current_step_data=comfort_step,
            playbook_steps=[comfort_step],
            timeline_events=timeline,
            photos=[],
        )

    @classmethod
    def process_initial_statement(
        cls,
        text: str,
        preferred_language: str = "hi-IN",
        llm_understanding: Optional[LLMUnderstanding] = None,
    ) -> GuidanceResponse:
        clean_text = text.strip()
        analysis = IntentClassificationService.classify(clean_text)
        detected_lang = cls.detect_language(clean_text)
        analysis.detected_language = detected_lang

        # Respect user's explicit preference if chosen on client
        active_lang = preferred_language if preferred_language else detected_lang

        # Bridge LLM semantic/sentiment understanding when keyword tier was ambiguous or conversational (never override safety)
        if (
            llm_understanding is not None
            and analysis.intent not in (
                IntentCategory.WELLBEING_SUPPORT,
                IntentCategory.META_FEEDBACK_CORRECTION,
                IntentCategory.NOISE_OR_GARBAGE,
                IntentCategory.PHYSICAL_CHECK_IN,
                IntentCategory.GENERAL_INFORMATION_QUERY,
            )
            and analysis.incident_type in (IncidentType.UNKNOWN, IncidentType.GENERAL_GUIDANCE)
        ):
            llm_map = {
                "road_accident": IncidentType.ROAD_ACCIDENT,
                "phone_theft": IncidentType.LOST_PHONE,
                "upi_fraud": IncidentType.FINANCIAL_FRAUD,
            }
            if llm_understanding.mode == "playbook" and llm_understanding.incident in llm_map:
                analysis.incident_type = llm_map[llm_understanding.incident]
                analysis.urgency_level = (
                    UrgencyLevel.EMERGENCY
                    if analysis.incident_type == IncidentType.ROAD_ACCIDENT
                    else UrgencyLevel.URGENT
                )
            elif llm_understanding.mode in ("chat", "general") and (llm_understanding.reply or "").strip():
                analysis.incident_type = IncidentType.GENERAL_GUIDANCE
                analysis.urgency_level = UrgencyLevel.EMERGENCY if llm_understanding.danger else UrgencyLevel.NORMAL
                emotion_map = {
                    "panic": EmotionalTone.DISTRESSED,
                    "worried": EmotionalTone.ANXIOUS,
                    "angry": EmotionalTone.FRUSTRATED,
                    "joking": EmotionalTone.PLAYFUL,
                    "calm": EmotionalTone.CALM,
                }
                analysis.emotional_tone = emotion_map.get(llm_understanding.emotion, EmotionalTone.CALM)
                spoken_text = (llm_understanding.spoken_reply or llm_understanding.reply).strip()
                custom_step = PlaybookStep(
                    step_number=1,
                    title="Here to Listen",
                    title_hi="मैं सुन रहा हूँ",
                    title_hinglish="Main Sun Raha Hoon",
                    instruction=llm_understanding.reply.strip(),
                    instruction_hi=spoken_text,
                    instruction_hinglish=llm_understanding.reply.strip(),
                    spoken=llm_understanding.reply.strip(),
                    spoken_hi=spoken_text,
                    spoken_hinglish=llm_understanding.reply.strip(),
                    source_info="Contextual Empathy Guidance",
                    stuck_alternative="You can speak or type more details anytime.",
                    stuck_alternative_hi="आप कभी भी और बात बोलकर या लिखकर बता सकते हैं।",
                )
                spoken_msg = cls._pick_step_spoken(
                    active_lang,
                    custom_step,
                    {
                        "en": custom_step.instruction,
                        "hi": custom_step.instruction_hi,
                        "hinglish": custom_step.instruction_hinglish or custom_step.instruction,
                    },
                )
                resp = GuidanceResponse(
                    message=custom_step.instruction,
                    message_hi=custom_step.instruction_hi,
                    message_hinglish=custom_step.instruction_hinglish,
                    spoken_message=spoken_msg,
                    incident_id="",
                    incident_type=IncidentType.GENERAL_GUIDANCE,
                    urgency=analysis.urgency_level,
                    detected_language=detected_lang,
                    confirmed_facts={"initial_statement": clean_text},
                    uncertain_facts=dict(analysis.uncertain_segments),
                    question=llm_understanding.question or None,
                    question_hi=llm_understanding.question or None,
                    question_hinglish=llm_understanding.question or None,
                    clarification_needed=False,
                    source_references=[],
                    requires_confirmation=False,
                    requires_emergency_escalation=bool(llm_understanding.danger),
                    current_step=1,
                    total_steps=1,
                    current_step_data=custom_step,
                    playbook_steps=[custom_step],
                    timeline_events=[
                        TimelineEvent(
                            timestamp_formatted=cls.get_time_string(),
                            description="You shared your thoughts",
                            description_hi="आपने अपनी बात साझा की",
                            step_number=1,
                        )
                    ],
                    photos=[],
                )
                return cls._finalize_response(resp, analysis, active_lang)

        incident_type = analysis.incident_type
        urgency = analysis.urgency_level

        playbook = get_playbook(incident_type, phone_os=None)
        detected_os = cls._extract_phone_os(clean_text) if incident_type == IncidentType.LOST_PHONE else None
        if detected_os:
            playbook = get_playbook(incident_type, phone_os=detected_os)
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []
        first_step = playbook_steps[0] if playbook_steps else None

        time_now = cls.get_time_string()

        confirmed_facts: Dict[str, Any] = {
            "initial_statement": clean_text
        }
        if detected_os:
            confirmed_facts["phone_os"] = detected_os
        confirmed_facts.update(analysis.extracted_entities)
        uncertain_facts: Dict[str, Any] = dict(analysis.uncertain_segments)

        incident_label_en = {
            IncidentType.ROAD_ACCIDENT: "an accident",
            IncidentType.FINANCIAL_FRAUD: "unauthorized transaction / fraud",
            IncidentType.LOST_PHONE: "a lost phone",
            IncidentType.DEVICE_LOCKOUT: "a forgotten password / device lockout",
            IncidentType.CYBER_HARASSMENT: "online harassment / hacked account",
            IncidentType.LOST_DOCUMENTS: "lost wallet or official documents",
            IncidentType.MEDICAL_EMERGENCY: "a medical emergency",
            IncidentType.GENERAL_GUIDANCE: "a conversation or informational query",
            IncidentType.UNKNOWN: "an unclear situation"
        }.get(incident_type, "an incident")

        incident_label_hi = {
            IncidentType.ROAD_ACCIDENT: "सड़क दुर्घटना",
            IncidentType.FINANCIAL_FRAUD: "अनधिकृत लेनदेन / धोखाधड़ी",
            IncidentType.LOST_PHONE: "फोन गुमशुदगी",
            IncidentType.DEVICE_LOCKOUT: "पासवर्ड भूलना / फोन लॉक",
            IncidentType.CYBER_HARASSMENT: "अकाउंट हैक / ऑनलाइन धमकी",
            IncidentType.LOST_DOCUMENTS: "दस्तावेज / पर्स गुम",
            IncidentType.MEDICAL_EMERGENCY: "मेडिकल इमरजेंसी",
            IncidentType.GENERAL_GUIDANCE: "सामान्य बातचीत या जानकारी",
            IncidentType.UNKNOWN: "घटना"
        }.get(incident_type, "घटना")

        timeline = [
            TimelineEvent(
                timestamp_formatted=time_now,
                description=f"You shared: {incident_label_en}",
                description_hi=f"आपने बताया: {incident_label_hi}",
                step_number=1
            )
        ]

        # ==============================================================
        # 0. GENERAL / CONVERSATIONAL / PAST / EMOTIONAL / INFO PATH
        # ==============================================================
        if incident_type == IncidentType.GENERAL_GUIDANCE:
            resp = cls._build_general_guidance_payload(
                analysis=analysis,
                clean_text=clean_text,
                active_lang=active_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                timeline=timeline,
            )
            return cls._finalize_response(resp, analysis, active_lang)

        # ==============================================================
        # 1. ROAD ACCIDENT PATH
        # ==============================================================
        if incident_type == IncidentType.ROAD_ACCIDENT:
            msg = {
                "en": first_step.instruction if first_step else "Call 112 now. Move away from traffic if safe, and share your exact location.",
                "hi": first_step.instruction_hi if first_step else "तुरंत 112 पर कॉल करें। सुरक्षित जगह हटें और अपनी सटीक जगह बताएं।",
                "hinglish": (first_step.instruction_hinglish or first_step.instruction_hi) if first_step else "Turant 112 par call karein. Safe jagah hatein aur apni exact location batayein.",
                "mr": "तात्काळ 112 वर कॉल करा. आपले अचूक स्थान सांगा.",
                "bn": "অবিলম্বে 112 নম্বরে কল করুন। আপনার অবস্থান জানান।",
                "ta": "உடனடியாக 112-ஐ அழைக்கவும். உங்கள் இருப்பிடத்தைக் கூறவும்.",
                "gu": (first_step.instruction_gu or first_step.instruction_hi) if first_step else "તાત્કાલિક 112 પર કોલ કરો. તમારું ચોક્કસ સ્થળ જણાવો.",
            }
            qst = {
                "en": "Are you in a safe location away from oncoming traffic?",
                "hi": "क्या आप चलते ट्रैफिक से दूर सुरक्षित जगह पर हैं?",
                "hinglish": "Kya aap chalte traffic se door safe jagah par hain?",
                "mr": "तुम्ही चालू वाहतुकीपासून दूर सुरक्षित ठिकाणी आहात का?",
                "bn": "আপনি কি যানবাহন চলাচল থেকে দূরে নিরাপদ স্থানে আছেন?",
                "ta": "நீங்கள் போக்குவரத்திலிருந்து விலகி பாதுகாப்பான இடத்தில் இருக்கிறீர்களா?",
                "gu": "શું તમે ચાલુ ટ્રાફિકથી દૂર સુરક્ષित જગ્યાએ છો?",
            }
            nxt = {
                "en": "Move to safety away from traffic and call 112 immediately.",
                "hi": "ट्रैफिक से दूर सुरक्षित हटें और तुरंत 112 पर कॉल करें।",
                "hinglish": "Traffic se door safe hatein aur turant 112 par call karein.",
                "mr": "वाहतुकीपासून दूर सुरक्षित व्हा आणि तात्काळ 112 वर कॉल करा.",
                "bn": "যানবাহন থেকে দূরে সরুন এবং 112 নম্বরে কল করুন।",
                "ta": "பாதுகாப்பாக சென்று உடனே 112-ஐ அழைக்கவும்.",
                "gu": "ટ્રાફિકથી દૂર સુરક્ષિત જગ્યાએ જાઓ અને તરત 112 પર કોલ કરો.",
            }

            options_en = ["Yes, in safe spot", "No, on the road / need help", "Someone is seriously injured"]
            options_loc = {
                "mr": ["होय, सुरक्षित ठिकाणी आहे", "नाही, रस्त्यावर मदत हवी", "कोणीतरी गंभीर जखमी आहे"],
                "hi": ["हाँ, सुरक्षित स्थान पर हूँ", "नहीं, सड़क पर मदद चाहिए", "कोई गंभीर रूप से घायल है"],
                "hinglish": ["Haan, safe jagah par hoon", "Nahi, road par madad chahiye", "Koi serious ghayal hai"],
                "bn": ["হ্যাঁ, নিরাপদ স্থানে আছি", "না, রাস্তায় সাহায্য চাই", "কেউ গুরুতর আহত"],
                "ta": ["ஆம், பாதுகாப்பாக உள்ளேன்", "இல்லை, உதவி தேவை", "கடுமையான காயம்"],
                "gu": ["હા, સુરક્ષિત જગ્યાએ છું", "ના, રસ્તા પર મદદ જોઈએ છે", "કોઈ ગંભીર રીતે ઘાયલ છે"],
            }

            spoken = cls._pick_step_spoken(active_lang, first_step, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
                message_gu=msg["gu"],
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=UrgencyLevel.EMERGENCY,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts={"traffic_safety": "Away from active traffic", "location": "Exact location / landmark", **uncertain_facts},
                question=qst["en"],
                question_hi=qst["hi"],
                question_hinglish=qst["hinglish"],
                question_mr=qst["mr"],
                question_bn=qst["bn"],
                question_ta=qst["ta"],
                question_gu=qst["gu"],
                next_action=nxt["en"],
                next_action_hi=nxt["hi"],
                next_action_hinglish=nxt["hinglish"],
                next_action_mr=nxt["mr"],
                next_action_bn=nxt["bn"],
                next_action_ta=nxt["ta"],
                next_action_gu=nxt["gu"],
                clarification_needed=False,
                clarification_options=options_en,
                clarification_options_localized=options_loc,
                source_references=sources,
                requires_confirmation=bool(analysis.uncertain_segments),
                requires_emergency_escalation=True,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )
            return cls._finalize_response(resp, analysis, active_lang)

        # ==============================================================
        # 2. FINANCIAL FRAUD PATH
        # ==============================================================
        elif incident_type == IncidentType.FINANCIAL_FRAUD:
            msg = {
                "en": first_step.instruction if first_step else "Call 1930 immediately and contact your bank's 24x7 fraud helpline to stop further payments and freeze your card or account.",
                "hi": first_step.instruction_hi if first_step else "तुरंत 1930 पर कॉल करें और साथ ही अपने बैंक की 24x7 हेल्पलाइन पर कॉल करके आगे के भुगतान व कार्ड रुकवाएँ।",
                "hinglish": (first_step.instruction_hinglish or first_step.instruction_hi) if first_step else "Turant 1930 par call karein aur saath hi apne bank ki 24x7 helpline par call karke aage ke payments aur card freeze karwayein.",
                "mr": "त्वरित 1930 वर कॉल करा आणि आपल्या बँकेच्या 24x7 हेल्पलाइनवर कॉल करून खाते व कार्ड ब्लॉक करा.",
                "bn": "অবিলম্বে 1930 নম্বরে কল করুন এবং আপনার ব্যাংকের হেল্পলাইনে কল করে অ্যাকাউন্ট ও কার্ড ব্লক করুন।",
                "ta": "உடனடியாக 1930-ஐ அழைத்து, உங்கள் வங்கியின் உதவி எண்ணையும் அழைத்து கணக்கை முடக்கவும்.",
                "gu": (first_step.instruction_gu or first_step.instruction_hi) if first_step else "તાત્કાલિક 1930 પર કોલ કરો અને તમારી બેંકની 24x7 હેલ્પલાઇન પર કોલ કરીને ખાતું અને કાર્ડ બ્લોક કરાવો.",
            }
            qst = {
                "en": "Was this transaction authorized by you?",
                "hi": "क्या यह लेनदेन आपकी अनुमति से हुआ था?",
                "hinglish": "Kya yeh transaction aapki permission se hua tha?",
                "mr": "हा व्यवहार तुमच्या परवानगीने किंवा संमतीने झाला होता का?",
                "bn": "এই লেনদেনটি কি আপনার অনুমতিতে হয়েছিল?",
                "ta": "இந்த பரிவர்த்தனை உங்கள் அனுமதியுடன் நடந்ததா?",
                "gu": "શું આ વ્યવહાર તમારી મંજૂરીથી થયો હતો?",
            }
            nxt = {
                "en": "Call 1930 and your bank helpline immediately to stop further payments.",
                "hi": "तुरंत 1930 और अपने बैंक की हेल्पलाइन पर कॉल करके भुगतान रुकवाएँ।",
                "hinglish": "Turant 1930 aur apne bank helpline par call karke payment rukwayein.",
                "mr": "खाते सुरक्षित करण्यासाठी त्वरित 1930 आणि बँकेला कळवा.",
                "bn": "অ্যাকাউন্ট সুরক্ষিত করতে 1930 এবং ব্যাংকে কল করুন।",
                "ta": "கணக்கை முடக்க 1930 மற்றும் வங்கியை அழைக்கவும்.",
                "gu": "આગળના પેમેન્ટ રોકવા તરત 1930 અને તમારી બેંક હેલ્પલાઇન પર કોલ કરો.",
            }

            options_en = ["No, completely unauthorized", "Yes, but suspect a fraud/scam", "Deducted twice"]
            options_loc = {
                "mr": ["नाही, अनधिकृत फ्रॉड आहे", "होय, पण फसवणूक झाली", "दोनदा पैसे कापले गेले"],
                "hi": ["नहीं, अनधिकृत फ्रॉड है", "हाँ, लेकिन धोखाधड़ी हुई", "दो बार पैसे कट गए"],
                "hinglish": ["Nahi, unauthorized fraud hai", "Haan, par scam hua hai", "Do baar paise cut gaye"],
                "bn": ["না, সম্পূর্ণ অননুমোদিত", "হ্যাঁ, তবে প্রতারিত হয়েছি", "দুবার টাকা কেটেছে"],
                "ta": ["இல்லை, அனுமதியற்ற மோசடி", "ஆம், ஆனால் ஏமாற்றப்பட்டேன்", "இரண்டு முறை பிடித்தம்"],
                "gu": ["ના, બિલકુલ અનધિકૃત છે", "હા, પણ ફ્રોડની શંકા છે", "બે વાર પૈસા કપાયા"],
            }

            # If amount/entity was ambiguous, ask confirmation instead of guessing
            if "amount" in analysis.uncertain_segments:
                qst = {
                    "en": f"Please confirm the exact disputed amount ({analysis.uncertain_segments['amount']}) so we record accurate details for your bank.",
                    "hi": "कृपया सटीक राशि स्पष्ट करें ताकि बैंक रिकॉर्ड में कोई गलती न हो।",
                    "hinglish": "Exact kitne paise kate hain yeh confirm karein, taaki bank ya 1930 report me galat amount na likha jaye.",
                    "mr": "कृपया नेमकी किती रक्कम कापली गेली ते स्पष्ट करा, जेणेकरून बँक नोंदीत चूक होणार नाही.",
                    "bn": "সঠিক কত টাকা কাটা হয়েছে অনুগ্রহ করে নিশ্চিত করুন।",
                    "ta": "தவறான பதிவு தவிர்க்க சரியான தொகையை உறுதிப்படுத்தவும்.",
                    "gu": "બેંક રિપોર્ટમાં ભૂલ ન થાય તે માટે કૃપા કરીને ચોક્કસ રકમ જણાવો.",
                }

            spoken = cls._pick_step_spoken(active_lang, first_step, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
                message_gu=msg["gu"],
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=urgency,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question=qst["en"],
                question_hi=qst["hi"],
                question_hinglish=qst["hinglish"],
                question_mr=qst["mr"],
                question_bn=qst["bn"],
                question_ta=qst["ta"],
                question_gu=qst["gu"],
                next_action=nxt["en"],
                next_action_hi=nxt["hi"],
                next_action_hinglish=nxt["hinglish"],
                next_action_mr=nxt["mr"],
                next_action_bn=nxt["bn"],
                next_action_ta=nxt["ta"],
                next_action_gu=nxt["gu"],
                clarification_needed=True,
                clarification_options=options_en,
                clarification_options_localized=options_loc,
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
            return cls._finalize_response(resp, analysis, active_lang)

        # ==============================================================
        # 3. LOST PHONE PATH
        # ==============================================================
        elif incident_type == IncidentType.LOST_PHONE:
            msg = {
                "en": first_step.instruction if first_step else "Check whether your phone is Android or iPhone, and call your telecom company's customer care to block the SIM.",
                "hi": first_step.instruction_hi if first_step else "देखें कि फोन Android है या iPhone, और अपनी टेलीकॉम कंपनी के कस्टमर केयर को कॉल करके SIM ब्लॉक करवाएँ।",
                "hinglish": (first_step.instruction_hinglish or first_step.instruction_hi) if first_step else "Check karein ki phone Android hai ya iPhone, aur apni telecom company ke customer care ko call karke SIM block karwayein.",
                "mr": "आपल्या टेलिकॉम कंपनीच्या कस्टमर केअरला कॉल करून सिम कार्ड त्वरित ब्लॉक करा.",
                "bn": "আপনার টেলিকম কোম্পানির কাস্টমার কেয়ারে কল করে অবিলম্বে সিম কার্ড ব্লক করুন।",
                "ta": "உங்கள் தொலைத்தொடர்பு நிறுவனத்தின் வாடிக்கையாளர் சேவையை அழைத்து சிம் கார்டை முடக்கவும்.",
                "gu": (first_step.instruction_gu or first_step.instruction_hi) if first_step else "તમારો ફોન Android છે કે iPhone તે તપાસો, અને ટેલિકોમ કસ્ટમર કેર પર કોલ કરીને SIM બ્લોક કરાવો.",
            }
            qst = {
                "en": "Is your phone Android or iPhone, and was it stolen or misplaced?",
                "hi": "क्या आपका फोन Android है या iPhone, और क्या यह चोरी हुआ है या कहीं छूट गया है?",
                "hinglish": "Kya aapka phone Android hai ya iPhone, aur kya phone chori hua hai ya kahin chhoot gaya hai?",
                "mr": "तुमचा फोन Android आहे की iPhone, आणि तो चोरीला गेला आहे की कुठे विसरला आहे?",
                "bn": "আপনার ফোন কি Android নাকি iPhone, এবং এটি চুরি হয়েছে নাকি কোথাও ফেলে এসেছেন?",
                "ta": "உங்கள் போன் Android அல்லது iPhone-ஆ, அது திருடப்பட்டதா அல்லது மறந்து வைத்துவிட்டீர்களா?",
                "gu": "તમારો ફોન Android છે કે iPhone, અને તે ચોરાઈ ગયો છે કે ક્યાંક મૂકાઈ ગયો છે?",
            }
            nxt = {
                "en": "Call your telecom company's customer care to block the SIM.",
                "hi": "अपनी टेलीकॉम कंपनी के कस्टमर केयर को कॉल करके SIM ब्लॉक करवाएँ।",
                "hinglish": "Apni telecom company ke customer care ko call karke SIM block karwayein.",
                "mr": "सिम कार्ड ब्लॉक करण्यासाठी टेलिकॉम कस्टमर केअरशी संपर्क साधा.",
                "bn": "সিম কার্ড ব্লক করার জন্য টেলিকম কাস্টমার কেয়ারে যোগাযোগ করুন।",
                "ta": "சிம் கார்டை முடக்க வாடிக்கையாளர் சேவையைத் தொடர்பு கொள்ளவும்.",
                "gu": "SIM બ્લોક કરવા માટે તમારી ટેલિકોમ કંપનીના કસ્ટમર કેર પર કોલ કરો.",
            }

            options_en = ["Android (stolen / lost)", "iPhone (stolen / lost)", "Don't know / Misplaced"]
            options_loc = {
                "mr": ["Android (चोरी / हरवला)", "iPhone (चोरी / हरवला)", "माहित नाही / विसरलो"],
                "hi": ["Android (चोरी / गुम)", "iPhone (चोरी / गुम)", "पता नहीं / कहीं छूट गया"],
                "hinglish": ["Android (chori / gum)", "iPhone (chori / gum)", "Pata nahi / kahin chhoot gaya"],
                "bn": ["Android (চুরি / হারিয়েছে)", "iPhone (চুরি / হারিয়েছে)", "জানি না / ভুলে রেখেছি"],
                "ta": ["Android (திருட்டு / தொலைந்தது)", "iPhone (திருட்டு / தொலைந்தது)", "தெரியாது / மறந்துவிட்டது"],
                "gu": ["Android (ચોરી / ખોવાયો)", "iPhone (ચોરી / ખોવાયો)", "ખબર નથી / ક્યાંક ભૂલાઈ ગયો"],
            }

            spoken = cls._pick_step_spoken(active_lang, first_step, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
                message_gu=msg["gu"],
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=urgency,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question=qst["en"],
                question_hi=qst["hi"],
                question_hinglish=qst["hinglish"],
                question_mr=qst["mr"],
                question_bn=qst["bn"],
                question_ta=qst["ta"],
                question_gu=qst["gu"],
                next_action=nxt["en"],
                next_action_hi=nxt["hi"],
                next_action_hinglish=nxt["hinglish"],
                next_action_mr=nxt["mr"],
                next_action_bn=nxt["bn"],
                next_action_ta=nxt["ta"],
                next_action_gu=nxt["gu"],
                clarification_needed=True,
                clarification_options=options_en,
                clarification_options_localized=options_loc,
                source_references=sources,
                requires_confirmation=bool(analysis.uncertain_segments),
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )
            return cls._finalize_response(resp, analysis, active_lang)

        # ==============================================================
        # 3B. DIRECT SPECIFIC PLAYBOOKS (Device Lockout, Cyber Harassment,
        #     Lost Documents, Medical Emergency  -  direct accurate guidance!)
        # ==============================================================
        elif incident_type in (
            IncidentType.DEVICE_LOCKOUT,
            IncidentType.CYBER_HARASSMENT,
            IncidentType.LOST_DOCUMENTS,
            IncidentType.MEDICAL_EMERGENCY,
        ):
            msg = {
                "en": first_step.instruction if first_step else "Follow the recommended step.",
                "hi": first_step.instruction_hi if first_step else "दिए गए कदम का पालन करें।",
                "hinglish": (first_step.instruction_hinglish or first_step.instruction_hi) if first_step else "Diye gaye step ko follow karein.",
                "mr": (first_step.instruction_mr or first_step.instruction_hi) if first_step else "दिलेल्या पावलांचे पालन करा.",
                "bn": (first_step.instruction_bn or first_step.instruction_hi) if first_step else "নির্দেশিত পদক্ষেপ অনুসরণ করুন।",
                "ta": (first_step.instruction_ta or first_step.instruction) if first_step else "பரிந்துரைக்கப்பட்ட படியைப் பின்பற்றவும்.",
                "gu": (first_step.instruction_gu or first_step.instruction_hi) if first_step else "આપેલા પગલાંનું પાલન કરો.",
            }
            spoken = cls._pick_step_spoken(active_lang, first_step, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
                message_gu=msg["gu"],
                spoken_message=spoken,
                incident_id="",
                incident_type=incident_type,
                urgency=urgency,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question=None,
                next_action=first_step.title if first_step else None,
                next_action_hi=first_step.title_hi if first_step else None,
                next_action_hinglish=first_step.title_hinglish if first_step else None,
                next_action_mr=first_step.title_mr if first_step else None,
                next_action_bn=first_step.title_bn if first_step else None,
                next_action_ta=first_step.title_ta if first_step else None,
                next_action_gu=first_step.title_gu if first_step else None,
                clarification_needed=False,
                source_references=sources,
                requires_confirmation=bool(analysis.uncertain_segments),
                requires_emergency_escalation=(incident_type == IncidentType.MEDICAL_EMERGENCY),
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )
            return cls._finalize_response(resp, analysis, active_lang)

        # ==============================================================
        # 4. UNKNOWN / FALL CHECK-IN / CONVERSATIONAL CLARIFICATION
        # ==============================================================
        else:
            if analysis.intent == IntentCategory.PHYSICAL_CHECK_IN:
                msg = {
                    "en": "Take care  -  sit down safely first. Are you hurt or bleeding, or are you okay?",
                    "hi": "अरे, ध्यान रखिए! पहले थोड़ा संभलकर बैठ जाइए। क्या आपको ज़्यादा चोट या खून आ रहा है, या आप ठीक हैं?",
                    "hinglish": "Are, dhyaan rakhiye! Pehle aaram se baith jaiye. Kya aapko zyada chot ya khoon aa raha hai, ya aap theek hain?",
                    "mr": "काळजी घ्या  -  आधी सुरक्षित बसा. तुम्हाला जास्त जखम झाली आहे की तुम्ही ठीक आहात?",
                    "bn": "সাবধানে আগে একটু বসুন। আপনার কি বেশি চোট লেগেছে, নাকি আপনি ঠিক আছেন?",
                    "ta": "கவனமாக முதலில் பாதுகாப்பாக உட்காருங்கள். உங்களுக்கு காயம் உள்ளதா அல்லது நலமாக இருக்கிறீர்களா?",
                    "gu": "સંભાળીને પહેલા સુરક્ષિત બેસી જાઓ. શું તમને કોઈ ઈજા થઈ છે કે તમે બરાબર છો?",
                }
                qst = {
                    "en": "Are you hurt, in pain, or just slipped?",
                    "hi": "क्या आपको चोट लगी है, या आप ठीक हैं?",
                    "hinglish": "Kya aapko chot lagi hai, ya aap theek hain?",
                    "mr": "तुम्हाला जखम झाली आहे की तुम्ही ठीक आहात?",
                    "bn": "আপনার কি চোট লেগেছে, নাকি ঠিক আছেন?",
                    "ta": "காயம் ஏற்பட்டுள்ளதா அல்லது நலமாக உள்ளீர்களா?",
                    "gu": "શું તમને ઈજા થઈ છે, દુખાવો છે કે બરાબર છો?",
                }
                nxt = {
                    "en": "Tell me how you feel or choose an option below.",
                    "hi": "बताइए अभी कैसा लग रहा है, या नीचे से विकल्प चुनें।",
                    "hinglish": "Batayein abhi kaisa lag raha hai, ya neeche se option chunein.",
                    "mr": "आता कसे वाटते ते सांगा, किंवा खालील पर्याय निवडा.",
                    "bn": "এখন কেমন লাগছে জানান, বা নিচের অপশন বেছে নিন।",
                    "ta": "இப்போது எப்படி உணர்கிறீர்கள் என்று சொல்லுங்கள்.",
                    "gu": "અત્યારે કેવું લાગે છે તે જણાવો અથવા નીચેથી વિકલ્પ પસંદ કરો.",
                }
                options_en = [
                    "Serious injury or bleeding (Call 112)",
                    "Minor pain / just shaken",
                    "I am fine, just slipped",
                ]
                options_loc = {
                    "hinglish": [
                        "Zyada chot ya khoon aa raha hai (112)",
                        "Halki chot / dard hai",
                        "Main theek hoon, bas phisal gaya tha",
                    ],
                    "hi": [
                        "ज़्यादा चोट या खून आ रहा है (112)",
                        "हल्की चोट / दर्द है",
                        "मैं ठीक हूँ, बस फिसल गया था",
                    ],
                    "mr": [
                        "जास्त जखम / रक्त येत आहे (112)",
                        "किरकोळ वेदना आहे",
                        "मी ठीक आहे, फक्त घसरलो",
                    ],
                    "bn": [
                        "গুরুতর চোট বা রক্তপাত (112)",
                        "হালকা ব্যথা আছে",
                        "আমি ঠিক আছি, শুধু পিছলে গেছি",
                    ],
                    "ta": [
                        "கடுமையான காயம் (112)",
                        "லேசான வலி உள்ளது",
                        "நான் நலமாக இருக்கிறேன்",
                    ],
                    "gu": [
                        "વધુ ઈજા કે લોહી નીકળે છે (112)",
                        "હળવો દુખાવો છે",
                        "હું બરાબર છું, બસ લપસી ગયો હતો",
                    ],
                }
                spoken = cls._pick_spoken_text(active_lang, msg)
                resp = GuidanceResponse(
                    message=msg["en"],
                    message_hi=msg["hi"],
                    message_hinglish=msg["hinglish"],
                    message_mr=msg["mr"],
                    message_bn=msg["bn"],
                    message_ta=msg["ta"],
                    message_gu=msg["gu"],
                    spoken_message=spoken,
                    incident_id="",
                    incident_type=IncidentType.UNKNOWN,
                    urgency=UrgencyLevel.URGENT,
                    detected_language=detected_lang,
                    confirmed_facts=confirmed_facts,
                    uncertain_facts=uncertain_facts,
                    question=qst["en"],
                    question_hi=qst["hi"],
                    question_hinglish=qst["hinglish"],
                    question_mr=qst["mr"],
                    question_bn=qst["bn"],
                    question_ta=qst["ta"],
                    question_gu=qst["gu"],
                    next_action=nxt["en"],
                    next_action_hi=nxt["hi"],
                    next_action_hinglish=nxt["hinglish"],
                    next_action_mr=nxt["mr"],
                    next_action_bn=nxt["bn"],
                    next_action_ta=nxt["ta"],
                    next_action_gu=nxt["gu"],
                    clarification_needed=True,
                    clarification_options=options_en,
                    clarification_options_localized=options_loc,
                    source_references=sources,
                    requires_confirmation=False,
                    requires_emergency_escalation=False,
                    current_step=1,
                    total_steps=len(playbook_steps),
                    current_step_data=first_step,
                    playbook_steps=playbook_steps,
                    timeline_events=timeline,
                    photos=[],
                )
                return cls._finalize_response(resp, analysis, active_lang)

            if analysis.intent == IntentCategory.NOISE_OR_GARBAGE:
                msg = {
                    "en": "I couldn't catch clear words from the audio. Could you say that again calmly?",
                    "hi": "आवाज़ स्पष्ट सुनाई नहीं दी। कृपया आराम से फिर बताएं कि आपको किस बारे में बात करनी है?",
                    "hinglish": "Awaaz clear samajh nahi aayi  -  ek baar phir se aaram se batayein kya baat hai?",
                    "mr": "आवाज स्पष्ट ऐकू आला नाही. कृपया शांतपणे पुन्हा सांगा काय झाले?",
                    "bn": "কথাটি স্পষ্ট বোঝা যায়নি। দয়া করে আবার বলুন কী হয়েছে?",
                    "ta": "குரல் தெளிவாகக் கேட்கவில்லை. தயவுசெய்து மீண்டும் அமைதியாகச் சொல்லுங்கள்.",
                    "gu": "અવાજ સ્પષ્ટ સંભળાયો નહીં. કૃપા કરીને શાંતિથી ફરીથી જણાવો કે શું વાત છે?",
                }
            else:
                msg = {
                    "en": "Tell me briefly in plain words what you need help with  -  everyday issue, account/payment, lost phone, or safety.",
                    "hi": "संक्षेप में बताएं कि आपको किस विषय में मदद चाहिए  -  रोज़मर्रा की उलझन, अकाउंट/पेमेंट, खोया फोन या कोई सुरक्षा चिंता?",
                    "hinglish": "Short me batayein kis cheez me madad chahiye  -  koi daily problem, payment/account issue, phone gum hona, ya safety help?",
                    "mr": (first_step.instruction_mr or first_step.instruction_hi) if first_step else "नक्की काय घडले ते स्पष्ट सांगा.",
                    "bn": (first_step.instruction_bn or first_step.instruction_hi) if first_step else "সঠিক সাহায্যের জন্য স্পষ্ট করে বলুন কী হয়েছে।",
                    "ta": (first_step.instruction_ta or first_step.instruction) if first_step else "சரியான உதவிக்கு என்ன நடந்தது என்பதைத் தெளிவாகக் கூறுங்கள்.",
                    "gu": (first_step.instruction_gu or first_step.instruction_hi) if first_step else "તમને કઈ બાબતમાં મદદ જોઈએ છે તે ટૂંકમાં જણાવો.",
                }
            qst = {
                "en": "What fits best right now?",
                "hi": "अभी इनमें से क्या सही लगता है?",
                "hinglish": "Abhi inme se kya sahi lagta hai?",
                "mr": "तुम्हाला यापैकी नेमक्या कोणत्या समस्येसाठी मदत हवी आहे?",
                "bn": "নিচের কোন বিষয়টি আপনার সমস্যার সাথে মিলে যায়?",
                "ta": "இவற்றில் எந்தச் சூழ்நிலைக்கு உங்களுக்கு உதவி தேவை?",
                "gu": "અત્યારે નીચેમાંથી કયો વિકલ્પ સૌથી યોગ્ય છે?",
            }
            nxt = {
                "en": "Speak clearly or choose an option below.",
                "hi": "बोलकर बताएं या नीचे से विकल्प चुनें।",
                "hinglish": "Bolkar batayein ya neeche diye options me se chunein.",
                "mr": "बोलून सांगा किंवा खालील पर्यायांपैकी निवडा.",
                "bn": "কথা বলে জানান বা নিচের বিকল্প বেছে নিন।",
                "ta": "பேசித் தெரிவிக்கவும் அல்லது கீழே உள்ளதைத் தேர்ந்தெடுக்கவும்.",
                "gu": "સ્પષ્ટ બોલીને જણાવો અથવા નીચેથી વિકલ્પ પસંદ કરો.",
            }

            options_en = [
                "Forgot Password / Phone Locked",
                "Phone Lost or Stolen",
                "Bank / UPI Fraud",
                "Road / Medical Emergency",
                "Account Hacked / Lost Document"
            ]
            options_loc = {
                "hinglish": [
                    "Password Bhool Gaya / Phone Locked",
                    "Phone Chori ya Gum",
                    "Bank ya UPI Fraud",
                    "Road Accident / Medical Emergency",
                    "Account Hack / Document Gum"
                ],
                "hi": [
                    "पासवर्ड भूल गया / फोन लॉक है",
                    "फोन चोरी या गुम हुआ",
                    "बैंक या UPI धोखाधड़ी",
                    "सड़क दुर्घटना / मेडिकल इमरजेंसी",
                    "अकाउंट हैक / दस्तावेज गुम"
                ],
                "mr": [
                    "पासवर्ड विसरलो / फोन लॉक",
                    "फोन चोरी किंवा गहाळ",
                    "बँक किंवा UPI फ्रॉड",
                    "रस्ता अपघात / वैद्यकीय मदत",
                    "अकाउंट हॅक / कागदपत्रे हरवली"
                ],
                "bn": [
                    "পাসওয়ার্ড ভুলে গেছি / ফোন লক",
                    "ফোন চুরি বা হারানো",
                    "ব্যাংক বা UPI জালিয়াতি",
                    "সড়ক দুর্ঘটনা / মেডিকেল জরুরি",
                    "অ্যাকাউন্ট হ্যাক / নথি হারানো"
                ],
                "ta": [
                    "கடவுச்சொல் மறந்துவிட்டது / போன் லாக்",
                    "போன் திருடு / தொலைந்தது",
                    "வங்கி / UPI மோசடி",
                    "சாலை விபத்து / மருத்துவ அவசரம்",
                    "கணக்கு ஹேக் / ஆவணம் தொலைவு"
                ],
                "gu": [
                    "પાસવર્ડ ભૂલી ગયો / ફોન લોક છે",
                    "ફોન ચોરાઈ કે ખોવાઈ ગયો",
                    "બેંક કે UPI ફ્રોડ",
                    "માર્ગ અકસ્માત / મેડિકલ ઈમરજન્સી",
                    "એકાઉન્ટ હેક / દસ્તાવેજ ખોવાયો"
                ],
            }

            spoken = cls._pick_spoken_text(active_lang, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
                message_gu=msg["gu"],
                spoken_message=spoken,
                incident_id="",
                incident_type=IncidentType.UNKNOWN,
                urgency=UrgencyLevel.UNCLEAR,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question=qst["en"],
                question_hi=qst["hi"],
                question_hinglish=qst["hinglish"],
                question_mr=qst["mr"],
                question_bn=qst["bn"],
                question_ta=qst["ta"],
                question_gu=qst["gu"],
                next_action=nxt["en"],
                next_action_hi=nxt["hi"],
                next_action_hinglish=nxt["hinglish"],
                next_action_mr=nxt["mr"],
                next_action_bn=nxt["bn"],
                next_action_ta=nxt["ta"],
                next_action_gu=nxt["gu"],
                clarification_needed=True,
                clarification_options=options_en,
                clarification_options_localized=options_loc,
                source_references=sources,
                requires_confirmation=bool(analysis.uncertain_segments),
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )
            return cls._finalize_response(resp, analysis, active_lang)

    @classmethod
    def handle_clarification(
        cls,
        state: IncidentState,
        answer: str,
        resolved_type: Optional[str] = None
    ) -> GuidanceResponse:
        clean_answer = answer.strip()
        norm_ans = cls._normalize_text(clean_answer)
        time_now = cls.get_time_string()

        ans_analysis = IntentClassificationService.classify(clean_answer)
        if ans_analysis.intent in (
            IntentCategory.META_FEEDBACK_CORRECTION,
            IntentCategory.WELLBEING_SUPPORT,
        ) or (
            state.incident_type == IncidentType.UNKNOWN
            and ans_analysis.incident_type == IncidentType.GENERAL_GUIDANCE
        ):
            state.incident_type = IncidentType.GENERAL_GUIDANCE
            state.urgency = UrgencyLevel.NORMAL
            active_lang = state.preferred_language or state.detected_language
            resp = cls._build_general_guidance_payload(
                analysis=ans_analysis,
                clean_text=clean_answer,
                active_lang=active_lang,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                timeline=state.timeline_events,
            )
            resp.incident_id = state.incident_id
            return cls._finalize_response(resp, ans_analysis, active_lang, state=state)

        # Record answer against previous question and resolve short/correction replies
        resolution_kind, status_changed = ConversationContextService.resolve_follow_up(state, clean_answer)

        # Update facts
        state.confirmed_facts["clarification_answer"] = clean_answer

        # Handle explicit fall / minor-slip check-in answers warmly before forcing incident playbooks
        if any(k in norm_ans or k in clean_answer for k in ("theek hoon", "i am fine", "just slipped", "बस फिसल", "मैं ठीक हूँ")):
            state.incident_type = IncidentType.GENERAL_GUIDANCE
            state.urgency = UrgencyLevel.NORMAL
            active_lang = state.preferred_language or state.detected_language
            relieved = SpeechContextAnalysis(
                original_transcript=clean_answer,
                normalized_transcript=norm_ans,
                detected_language=state.detected_language,
                intent=IntentCategory.RESOLVED_ISSUE,
                incident_type=IncidentType.GENERAL_GUIDANCE,
                emotional_tone=EmotionalTone.CALM,
                urgency_level=UrgencyLevel.NORMAL,
                temporal_state=TemporalState.RESOLVED,
                confidence=0.95,
            )
            resp = cls._build_general_guidance_payload(
                analysis=relieved,
                clean_text=clean_answer,
                active_lang=active_lang,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                timeline=state.timeline_events,
            )
            resp.incident_id = state.incident_id
            return cls._finalize_response(resp, relieved, active_lang, state=state)

        if any(k in norm_ans or k in clean_answer for k in ("halki chot", "minor pain", "हल्की चोट")):
            state.incident_type = IncidentType.GENERAL_GUIDANCE
            state.urgency = UrgencyLevel.NORMAL
            active_lang = state.preferred_language or state.detected_language
            mild_analysis = SpeechContextAnalysis(
                original_transcript=clean_answer,
                normalized_transcript=norm_ans,
                detected_language=state.detected_language,
                intent=IntentCategory.FRUSTRATION_OR_SADNESS,
                incident_type=IncidentType.GENERAL_GUIDANCE,
                emotional_tone=EmotionalTone.ANXIOUS,
                urgency_level=UrgencyLevel.NORMAL,
                temporal_state=TemporalState.HAPPENING_NOW,
                clarification_reason="mild_health_discomfort",
                confidence=0.92,
            )
            resp = cls._build_general_guidance_payload(
                analysis=mild_analysis,
                clean_text=clean_answer,
                active_lang=active_lang,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                timeline=state.timeline_events,
            )
            resp.incident_id = state.incident_id
            return cls._finalize_response(resp, mild_analysis, active_lang, state=state)

        # If user clarified that the phone was found / false alarm / resolved
        if status_changed and state.incident_type == IncidentType.GENERAL_GUIDANCE:
            analysis = SpeechContextAnalysis(
                original_transcript=clean_answer,
                normalized_transcript=norm_ans,
                detected_language=state.detected_language,
                intent=IntentCategory.RESOLVED_ISSUE,
                incident_type=IncidentType.GENERAL_GUIDANCE,
                emotional_tone=EmotionalTone.HAPPY,
                urgency_level=UrgencyLevel.NORMAL,
                temporal_state=TemporalState.RESOLVED,
                confidence=0.95,
            )
            active_lang = state.preferred_language or state.detected_language
            resp = cls._build_general_guidance_payload(
                analysis=analysis,
                clean_text=clean_answer,
                active_lang=active_lang,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                timeline=state.timeline_events,
            )
            resp.incident_id = state.incident_id
            return cls._finalize_response(resp, analysis, active_lang, state=state)

        # If incident was UNKNOWN, or user specified a type, resolve using combined context!
        if resolved_type:
            try:
                state.incident_type = IncidentType(resolved_type)
            except ValueError:
                pass
        elif state.incident_type == IncidentType.UNKNOWN:
            # 1) Try full semantic classifier on combined statement + clarification (handles nukta, password, etc.)
            combined_text = f"{state.original_transcript} {clean_answer}".strip()
            detected_combined = cls.classify_incident(combined_text)
            if detected_combined not in (IncidentType.UNKNOWN, IncidentType.GENERAL_GUIDANCE):
                state.incident_type = detected_combined
            else:
                # 2) Explicit localized option chips
                if any(k in norm_ans for k in ["पासवर्ड", "लॉक", "પાસવર્ડ", "લોક", "password", "locked", "pin"]):
                    state.incident_type = IncidentType.DEVICE_LOCKOUT
                    state.urgency = UrgencyLevel.NORMAL
                elif any(k in norm_ans for k in ["मेडिकल", "वैद्यकीय", "મેડિકલ", "medical", "மருத்துவ"]):
                    state.incident_type = IncidentType.MEDICAL_EMERGENCY
                    state.urgency = UrgencyLevel.EMERGENCY
                elif any(k in norm_ans for k in ["अपघात", "दुर्घटना", "দুর্ঘটনা", "விபத்து", "અકસ્માત", "accident"]):
                    state.incident_type = IncidentType.ROAD_ACCIDENT
                    state.urgency = UrgencyLevel.EMERGENCY
                elif any(k in norm_ans for k in ["हैक", "hack", "હેક", "दस्तावेज", "कागदपत्रे", "દસ્તાવેજ", "document", "নথি", "ஆவணம்"]):
                    state.incident_type = (
                        IncidentType.LOST_DOCUMENTS
                        if any(d in norm_ans for d in ["दस्तावेज", "कागदपत्रे", "દસ્તાવેજ", "document", "নথি", "ஆவணம்"]) and "hack" not in norm_ans and "हैक" not in norm_ans and "હેક" not in norm_ans
                        else IncidentType.CYBER_HARASSMENT
                    )
                    state.urgency = UrgencyLevel.URGENT
                elif any(k in norm_ans for k in ["चोरी", "गुम", "गहाळ", "हरवला", "ચોરા", "ખોવા", "lost", "stolen", "चুরি", "হারানো", "திருடு", "தொலைந்தது"]):
                    state.incident_type = IncidentType.LOST_PHONE
                    state.urgency = UrgencyLevel.URGENT
                elif any(k in norm_ans for k in ["बँक", "बैंक", "બેંક", "ব্যাংক", "வங்கி", "फ्रॉड", "फसवणूक", "ફ્રોડ", "upi", "bank", "fraud", "धोखाधड़ी"]):
                    state.incident_type = IncidentType.FINANCIAL_FRAUD
                    state.urgency = UrgencyLevel.URGENT

        # Ensure urgency matches resolved incident type
        if state.incident_type in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY):
            state.urgency = UrgencyLevel.EMERGENCY
        elif state.incident_type in (IncidentType.FINANCIAL_FRAUD, IncidentType.LOST_PHONE, IncidentType.CYBER_HARASSMENT):
            state.urgency = UrgencyLevel.URGENT
        elif state.incident_type in (IncidentType.DEVICE_LOCKOUT, IncidentType.LOST_DOCUMENTS):
            state.urgency = UrgencyLevel.NORMAL

        detected_os = cls._extract_phone_os(clean_answer)
        if detected_os:
            state.confirmed_facts["phone_os"] = detected_os

        playbook = get_playbook(state.incident_type, phone_os=state.confirmed_facts.get("phone_os"))
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []
        first_step = playbook_steps[0] if playbook_steps else None

        state.timeline_events.append(
            TimelineEvent(
                timestamp_formatted=time_now,
                description=f"You clarified: '{clean_answer[:40]}'",
                description_hi=f"आपने स्पष्ट किया: '{clean_answer[:40]}'",
                description_mr=f"तुम्ही स्पष्ट केले: '{clean_answer[:40]}'",
                step_number=1
            )
        )

        active_lang = state.preferred_language or state.detected_language

        msg = {
            "en": first_step.instruction if first_step else "Proceed with recommended guidance.",
            "hi": first_step.instruction_hi if first_step else "अनुशंसित मार्गदर्शन के साथ आगे बढ़ें।",
            "hinglish": (first_step.instruction_hinglish or first_step.instruction_hi) if first_step else "Next step follow karein.",
            "mr": (first_step.instruction_mr or first_step.instruction_hi) if first_step else "सूचित केलेल्या पुढील पावलांचे पालन करा.",
            "bn": (first_step.instruction_bn or first_step.instruction_hi) if first_step else "নির্দেশিত পরবর্তী পদক্ষেপ অনুসরণ করুন।",
            "ta": (first_step.instruction_ta or first_step.instruction) if first_step else "பரிந்துரைக்கப்பட்ட அடுத்த படியை பின்பற்றவும்.",
            "gu": (first_step.instruction_gu or first_step.instruction_hi) if first_step else "સૂચવેલા આગળના પગલાંનું પાલન કરો.",
        }

        spoken = cls._pick_step_spoken(active_lang, first_step, msg)

        resp = GuidanceResponse(
            message=msg["en"],
            message_hi=msg["hi"],
            message_hinglish=msg["hinglish"],
            message_mr=msg["mr"],
            message_bn=msg["bn"],
            message_ta=msg["ta"],
            message_gu=msg["gu"],
            spoken_message=spoken,
            incident_id=state.incident_id,
            incident_type=state.incident_type,
            urgency=state.urgency,
            detected_language=state.detected_language,
            confirmed_facts=state.confirmed_facts,
            uncertain_facts=state.uncertain_facts,
            question=None,
            next_action=first_step.title if first_step else None,
            next_action_hi=first_step.title_hi if first_step else None,
            next_action_hinglish=first_step.title_hinglish if first_step else None,
            next_action_mr=first_step.title_mr if first_step else None,
            next_action_bn=first_step.title_bn if first_step else None,
            next_action_ta=first_step.title_ta if first_step else None,
            next_action_gu=first_step.title_gu if first_step else None,
            clarification_needed=False,
            source_references=sources,
            requires_confirmation=False,
            requires_emergency_escalation=(state.incident_type in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY)),
            current_step=1,
            total_steps=len(playbook_steps),
            current_step_data=first_step,
            completed_steps=state.completed_steps,
            playbook_steps=playbook_steps,
            timeline_events=state.timeline_events,
            photos=state.photos
        )
        analysis = SpeechContextAnalysis(
            original_transcript=clean_answer,
            normalized_transcript=norm_ans,
            detected_language=state.detected_language,
            intent=IntentCategory(state.intent_category) if state.intent_category in [i.value for i in IntentCategory] else IntentCategory.UNCLEAR_OR_AMBIGUOUS,
            incident_type=state.incident_type,
            emotional_tone=state.emotional_tone,
            urgency_level=state.urgency,
            temporal_state=state.temporal_state,
            confidence=0.9,
        )
        return cls._finalize_response(resp, analysis, active_lang, state=state)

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
        playbook = get_playbook(state.incident_type, phone_os=state.confirmed_facts.get("phone_os"))
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []

        next_step_idx = state.current_step + 1
        time_now = cls.get_time_string()

        # Mark current step completed in timeline
        current_step_obj = playbook_steps[state.current_step - 1] if 1 <= state.current_step <= len(playbook_steps) else None
        if current_step_obj:
            state.timeline_events.append(
                TimelineEvent(
                    timestamp_formatted=time_now,
                    description=f"You marked Step {state.current_step} ({current_step_obj.title}) completed",
                    description_hi=f"आपने चरण {state.current_step} ({current_step_obj.title_hi}) पूरा चिह्नित किया",
                    description_mr=f"तुम्ही पाऊल {state.current_step} ({current_step_obj.title_mr or current_step_obj.title_hi}) पूर्ण केले",
                    step_number=state.current_step
                )
            )
            if state.current_step not in state.completed_steps:
                state.completed_steps.append(state.current_step)

        active_lang = state.preferred_language or state.detected_language

        # If more steps remain
        if next_step_idx <= len(playbook_steps):
            state.current_step = next_step_idx
            step_obj = playbook_steps[next_step_idx - 1]

            msg = {
                "en": step_obj.instruction,
                "hi": step_obj.instruction_hi,
                "hinglish": step_obj.instruction_hinglish or step_obj.instruction_hi,
                "mr": step_obj.instruction_mr or step_obj.instruction_hi,
                "bn": step_obj.instruction_bn or step_obj.instruction_hi,
                "ta": step_obj.instruction_ta or step_obj.instruction,
                "gu": step_obj.instruction_gu or step_obj.instruction_hi,
            }
            spoken = cls._pick_step_spoken(active_lang, step_obj, msg)

            q_map: Dict[str, Optional[str]] = {
                "en": None, "hi": None, "hinglish": None, "mr": None, "bn": None, "ta": None, "gu": None
            }
            if state.incident_type == IncidentType.FINANCIAL_FRAUD:
                if next_step_idx == 2:
                    q_map = {
                        "en": "Was it a UPI transaction, card payment, or net banking?",
                        "hi": "क्या यह UPI लेनदेन, कार्ड पेमेंट या नेट बैंकिंग था?",
                        "hinglish": "Kya yeh UPI transaction, card payment ya net banking tha?",
                        "mr": "हा व्यवहार UPI, कार्ड पेमेंट की नेट बँकिंगद्वारे झाला?",
                        "bn": "এটি কি UPI লেনদেন, কার্ড পেমেন্ট নাকি নেট ব্যাংকিং ছিল?",
                        "ta": "இது UPI பரிவர்த்தனையா, கார்டு அல்லது நெட் பேங்கிங்கா?",
                        "gu": "શું આ UPI વ્યવહાર, કાર્ડ પેમેન્ટ કે નેટ બેંકિંગ હતું?",
                    }
                elif next_step_idx == 3:
                    q_map = {
                        "en": "Have you noted down your transaction UTR / Reference number?",
                        "hi": "क्या आपने अपना UTR / रेफरेंस नंबर नोट कर लिया है?",
                        "hinglish": "Kya aapne apna transaction UTR / reference number note kar liya?",
                        "mr": "तुम्ही तुमचा व्यवहाराचा UTR / संदर्भ क्रमांक नोंदवला आहे का?",
                        "bn": "আপনি কি আপনার লেনদেনের UTR / রেফারেন্স নম্বর লিখে রেখেছেন?",
                        "ta": "உங்கள் பரிவர்த்தனை UTR / குறிப்பு எண்ணை குறித்து வைத்துள்ளீர்களா?",
                        "gu": "શું તમે તમારા વ્યવહારનો UTR / રેફરન્સ નંબર નોંધી લીધો છે?",
                    }
            elif state.incident_type == IncidentType.ROAD_ACCIDENT:
                if next_step_idx == 2:
                    q_map = {
                        "en": "Are you and the injured away from active vehicular traffic?",
                        "hi": "क्या आप और घायल व्यक्ति चालू ट्रैफिक से सुरक्षित दूरी पर हैं?",
                        "hinglish": "Kya aap aur ghayal vyakti chalte traffic se safe doori par hain?",
                        "mr": "तुम्ही आणि जखमी व्यक्ती चालू वाहतुकीपासून सुरक्षित अंतरावर आहात का?",
                        "bn": "আপনি এবং আহত ব্যক্তি কি চলমান যানবাহন থেকে নিরাপদ দূরত্বে আছেন?",
                        "ta": "நீங்களும் காயமடைந்தவர்களும் போக்குவரத்திலிருந்து பாதுகாப்பான தூரத்தில் உள்ளீர்களா?",
                        "gu": "શું તમે અને ઘાયલ વ્યક્તિ ચાલુ ટ્રાફિકથી સુરક્ષિત અંતરે છો?",
                    }
            elif state.incident_type == IncidentType.LOST_PHONE:
                if next_step_idx == 2:
                    q_map = {
                        "en": "Do you have another device to suspend UPI / net banking?",
                        "hi": "क्या आपके पास नेट बैंकिंग बंद करने के लिए कोई अन्य डिवाइस है?",
                        "hinglish": "Kya aapke paas UPI / net banking band karne ke liye doosra phone hai?",
                        "mr": "UPI किंवा नेट बँकिंग बंद करण्यासाठी तुमच्याकडे दुसरा फोन उपलब्ध आहे का?",
                        "bn": "UPI বা নেট ব্যাংকিং বন্ধ করার জন্য আপনার কাছে কি অন্য কোনো ফোন আছে?",
                        "ta": "UPI / நெட் பேங்கிங்கை நிறுத்த உங்களிடம் வேறு போன் உள்ளதா?",
                        "gu": "શું તમારી પાસે UPI કે નેટ બેંકિંગ બંધ કરવા માટે બીજો ફોન છે?",
                    }

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
                message_gu=msg["gu"],
                spoken_message=spoken,
                incident_id=state.incident_id,
                incident_type=state.incident_type,
                urgency=state.urgency,
                detected_language=state.detected_language,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                question=q_map["en"],
                question_hi=q_map["hi"],
                question_hinglish=q_map["hinglish"],
                question_mr=q_map["mr"],
                question_bn=q_map["bn"],
                question_ta=q_map["ta"],
                question_gu=q_map["gu"],
                next_action=step_obj.title,
                next_action_hi=step_obj.title_hi,
                next_action_hinglish=step_obj.title_hinglish,
                next_action_mr=step_obj.title_mr,
                next_action_bn=step_obj.title_bn,
                next_action_ta=step_obj.title_ta,
                next_action_gu=step_obj.title_gu,
                source_references=sources,
                requires_confirmation=bool(state.uncertain_facts),
                requires_emergency_escalation=(state.incident_type in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY)),
                current_step=state.current_step,
                total_steps=len(playbook_steps),
                current_step_data=step_obj,
                completed_steps=state.completed_steps,
                playbook_steps=playbook_steps,
                timeline_events=state.timeline_events,
                photos=state.photos
            )
            analysis = SpeechContextAnalysis(
                original_transcript=state.original_transcript,
                normalized_transcript=cls._normalize_text(state.original_transcript),
                detected_language=state.detected_language,
                intent=IntentCategory(state.intent_category) if state.intent_category in [i.value for i in IntentCategory] else IntentCategory.UNCLEAR_OR_AMBIGUOUS,
                incident_type=state.incident_type,
                emotional_tone=state.emotional_tone,
                urgency_level=state.urgency,
                temporal_state=state.temporal_state,
                confidence=0.9,
            )
            return cls._finalize_response(resp, analysis, active_lang, state=state)
        else:
            # All steps completed
            state.current_step = len(playbook_steps) + 1
            state.timeline_events.append(
                TimelineEvent(
                    timestamp_formatted=time_now,
                    description="All guidance steps marked completed",
                    description_hi="सभी मार्गदर्शन चरण पूर्ण हो गए",
                    description_mr="सर्व मार्गदर्शक पावले पूर्ण झाली",
                    step_number=len(playbook_steps)
                )
            )
            last_step = playbook_steps[-1] if playbook_steps else None

            all_done_msg = {
                "en": "All recommended initial steps have been completed. You can create a formal complaint draft or review your incident record.",
                "hi": "सभी अनुशंसित प्रारंभिक चरण पूरे हो गए हैं। आप औपचारिक शिकायत पत्र तैयार कर सकते हैं या रिकॉर्ड देख सकते हैं।",
                "hinglish": "Sabhi zaroori steps poore ho gaye hain. Aap formal complaint draft create kar sakte hain.",
                "mr": "सर्व प्राथमिक मार्गदर्शक पावले पूर्ण झाली आहेत. आपण अधिकृत तक्रार पत्र तयार करू शकता किंवा नोंद तपासू शकता.",
                "bn": "সমস্ত প্রাথমিক পদক্ষেপ সম্পন্ন হয়েছে। আপনি একটি আনুষ্ঠানিক অভিযোগের খসড়া তৈরি করতে পারেন।",
                "ta": "அனைத்து ஆரம்ப வழிகாட்டுதல் படிகளும் முடிவடைந்துவிட்டன. நீங்கள் அதிகாரப்பூர்வ புகார் வரைவை உருவாக்கலாம்.",
                "gu": "બધા પ્રાથમિક માર્ગદર્શક પગલાં પૂર્ણ થયાં છે. તમે ઔપચારિક ફરિયાદ પત્ર તૈયાર કરી શકો છો અથવા રેકોર્ડ જોઈ શકો છો.",
            }
            spoken = cls._pick_spoken_text(active_lang, all_done_msg)

            return GuidanceResponse(
                message=all_done_msg["en"],
                message_hi=all_done_msg["hi"],
                message_hinglish=all_done_msg["hinglish"],
                message_mr=all_done_msg["mr"],
                message_bn=all_done_msg["bn"],
                message_ta=all_done_msg["ta"],
                message_gu=all_done_msg["gu"],
                spoken_message=spoken,
                incident_id=state.incident_id,
                incident_type=state.incident_type,
                urgency=state.urgency,
                detected_language=state.detected_language,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                next_action="Review your incident record or create a complaint draft below.",
                next_action_hi="नीचे अपना रिकॉर्ड देखें या शिकायत ड्राफ्ट बनाएं।",
                next_action_mr="खाली तुमची नोंद पहा किंवा तक्रार पत्र तयार करा.",
                source_references=sources,
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=state.current_step,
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
        detail_analysis = IntentClassificationService.classify(clean)

        # Break out immediately if user expresses misunderstanding/meta-feedback, wellbeing support,
        # or casual conversation while sitting on an UNKNOWN triage record (never trap in Confirmed details!)
        if detail_analysis.intent in (
            IntentCategory.META_FEEDBACK_CORRECTION,
            IntentCategory.WELLBEING_SUPPORT,
        ) or (
            state.incident_type == IncidentType.UNKNOWN
            and detail_analysis.incident_type == IncidentType.GENERAL_GUIDANCE
        ):
            state.incident_type = IncidentType.GENERAL_GUIDANCE
            state.urgency = UrgencyLevel.NORMAL
            active_lang = state.preferred_language or state.detected_language
            resp = cls._build_general_guidance_payload(
                analysis=detail_analysis,
                clean_text=clean,
                active_lang=active_lang,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                timeline=state.timeline_events,
            )
            resp.incident_id = state.incident_id
            return cls._finalize_response(resp, detail_analysis, active_lang, state=state)

        resolution_kind, status_changed = ConversationContextService.resolve_follow_up(state, clean)

        if resolution_kind != "fact_corrected":
            state.confirmed_facts[f"detail_step_{state.current_step}_{uuid.uuid4().hex[:8]}"] = clean
        detected_os = cls._extract_phone_os(clean)
        if detected_os:
            state.confirmed_facts["phone_os"] = detected_os

        # If user reports issue is now resolved ("Phone ghar par mil gaya"), transition warmly!
        if status_changed and state.incident_type == IncidentType.GENERAL_GUIDANCE:
            analysis = SpeechContextAnalysis(
                original_transcript=clean,
                normalized_transcript=cls._normalize_text(clean),
                detected_language=state.detected_language,
                intent=IntentCategory.RESOLVED_ISSUE,
                incident_type=IncidentType.GENERAL_GUIDANCE,
                emotional_tone=EmotionalTone.HAPPY,
                urgency_level=UrgencyLevel.NORMAL,
                temporal_state=TemporalState.RESOLVED,
                confidence=0.95,
            )
            active_lang = state.preferred_language or state.detected_language
            resp = cls._build_general_guidance_payload(
                analysis=analysis,
                clean_text=clean,
                active_lang=active_lang,
                confirmed_facts=state.confirmed_facts,
                uncertain_facts=state.uncertain_facts,
                timeline=state.timeline_events,
            )
            resp.incident_id = state.incident_id
            return cls._finalize_response(resp, analysis, active_lang, state=state)

        # If currently on UNKNOWN triage, re-classify with combined details so user gets exact guidance!
        if state.incident_type == IncidentType.UNKNOWN:
            detected = cls.classify_incident(f"{state.original_transcript} {clean}".strip())
            if detected not in (IncidentType.UNKNOWN, IncidentType.GENERAL_GUIDANCE):
                state.incident_type = detected
                state.current_step = 1
                if detected in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY):
                    state.urgency = UrgencyLevel.EMERGENCY
                elif detected in (IncidentType.FINANCIAL_FRAUD, IncidentType.LOST_PHONE, IncidentType.CYBER_HARASSMENT):
                    state.urgency = UrgencyLevel.URGENT
                else:
                    state.urgency = UrgencyLevel.NORMAL

        snippet = f"{clean[:40]}..." if len(clean) > 40 else clean
        state.timeline_events.append(
            TimelineEvent(
                timestamp_formatted=time_now,
                description=f"You added details: '{snippet}'",
                description_hi=f"आपने विवरण जोड़ा: '{snippet}'",
                description_mr=f"तुम्ही माहिती जोडली: '{snippet}'",
                step_number=state.current_step
            )
        )

        return cls.get_incident_response(state, prefix_recorded=True)

    @classmethod
    def correct_transcript(
        cls,
        state: IncidentState,
        corrected_text: str,
    ) -> GuidanceResponse:
        """Handles explicit transcript editing / user correction cleanly without losing state."""
        ConversationContextService.update_transcript(state, corrected_text)
        fresh = IntentClassificationService.classify(corrected_text)
        if fresh.incident_type not in (IncidentType.UNKNOWN, IncidentType.GENERAL_GUIDANCE):
            state.incident_type = fresh.incident_type
            state.urgency = fresh.urgency_level
            state.current_step = 1
        elif fresh.temporal_state == TemporalState.RESOLVED:
            state.incident_type = IncidentType.GENERAL_GUIDANCE
            state.urgency = UrgencyLevel.NORMAL
        state.uncertain_facts = dict(fresh.uncertain_segments)
        state.confirmed_facts.update(fresh.extracted_entities)
        state.timeline_events.append(
            TimelineEvent(
                timestamp_formatted=cls.get_time_string(),
                description=f"Transcript updated: '{corrected_text[:45]}'",
                description_hi=f"ट्रांसक्रिप्ट सुधारा गया: '{corrected_text[:45]}'",
                step_number=state.current_step,
            )
        )
        return cls.get_incident_response(state, prefix_recorded=True)

    @classmethod
    def get_incident_response(
        cls,
        state: IncidentState,
        prefix_recorded: bool = False
    ) -> GuidanceResponse:
        playbook = get_playbook(state.incident_type, phone_os=state.confirmed_facts.get("phone_os"))
        playbook_steps = playbook.ordered_steps if playbook else []
        idx = min(max(state.current_step, 1), len(playbook_steps)) - 1 if playbook_steps else 0
        current_step_obj = playbook_steps[idx] if playbook_steps else None

        active_lang = state.preferred_language or state.detected_language

        base_en = current_step_obj.instruction if current_step_obj else "Review your incident record."
        base_hi = current_step_obj.instruction_hi if current_step_obj else "अपना घटना रिकॉर्ड देखें।"
        base_hinglish = (current_step_obj.instruction_hinglish or base_hi) if current_step_obj else "Apna record dekhein."
        base_mr = (current_step_obj.instruction_mr or base_hi) if current_step_obj else "तुमची घटना नोंद पहा."
        base_bn = (current_step_obj.instruction_bn or base_hi) if current_step_obj else "আপনার ঘটনার রেকর্ড দেখুন।"
        base_ta = (current_step_obj.instruction_ta or base_en) if current_step_obj else "உங்கள் பதிவைப் பார்க்கவும்."
        base_gu = (current_step_obj.instruction_gu or base_hi) if current_step_obj else "તમારો ઘટના રેકોર્ડ જુઓ."

        if prefix_recorded:
            msg = {
                "en": f"Details recorded. {base_en}",
                "hi": f"विवरण दर्ज कर लिया गया है। {base_hi}",
                "hinglish": f"Details note kar liye gaye hain. {base_hinglish}",
                "mr": f"तपशील नोंदवला गेला आहे. {base_mr}",
                "bn": f"বিবরণ নথিভুক্ত করা হয়েছে। {base_bn}",
                "ta": f"விவரங்கள் பதிவு செய்யப்பட்டன. {base_ta}",
                "gu": f"વિગત નોંધાઈ ગઈ છે. {base_gu}",
            }
        else:
            msg = {
                "en": base_en,
                "hi": base_hi,
                "hinglish": base_hinglish,
                "mr": base_mr,
                "bn": base_bn,
                "ta": base_ta,
                "gu": base_gu,
            }

        spoken = cls._pick_step_spoken(active_lang, current_step_obj, msg)

        resp = GuidanceResponse(
            message=msg["en"],
            message_hi=msg["hi"],
            message_hinglish=msg["hinglish"],
            message_mr=msg["mr"],
            message_bn=msg["bn"],
            message_ta=msg["ta"],
            message_gu=msg["gu"],
            spoken_message=spoken,
            incident_id=state.incident_id,
            incident_type=state.incident_type,
            urgency=state.urgency,
            detected_language=state.detected_language,
            confirmed_facts=state.confirmed_facts,
            uncertain_facts=state.uncertain_facts,
            next_action=current_step_obj.title if current_step_obj else None,
            next_action_hi=current_step_obj.title_hi if current_step_obj else None,
            next_action_hinglish=current_step_obj.title_hinglish if current_step_obj else None,
            next_action_mr=current_step_obj.title_mr if current_step_obj else None,
            next_action_bn=current_step_obj.title_bn if current_step_obj else None,
            next_action_ta=current_step_obj.title_ta if current_step_obj else None,
            next_action_gu=current_step_obj.title_gu if current_step_obj else None,
            source_references=playbook.sources if playbook else [],
            requires_confirmation=bool(state.uncertain_facts),
            requires_emergency_escalation=(state.incident_type in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY)),
            current_step=state.current_step,
            total_steps=len(playbook_steps),
            current_step_data=current_step_obj,
            completed_steps=state.completed_steps,
            playbook_steps=playbook_steps,
            timeline_events=state.timeline_events,
            photos=state.photos
        )
        analysis = SpeechContextAnalysis(
            original_transcript=state.original_transcript,
            normalized_transcript=cls._normalize_text(state.original_transcript),
            detected_language=state.detected_language,
            intent=IntentCategory(state.intent_category) if state.intent_category in [i.value for i in IntentCategory] else IntentCategory.UNCLEAR_OR_AMBIGUOUS,
            incident_type=state.incident_type,
            emotional_tone=state.emotional_tone,
            urgency_level=state.urgency,
            temporal_state=state.temporal_state,
            confidence=0.9,
        )
        return cls._finalize_response(resp, analysis, active_lang, state=state)
