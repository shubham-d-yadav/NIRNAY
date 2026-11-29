import re
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Tuple, Optional, List
from app.schemas.incident import (
    IncidentType,
    UrgencyLevel,
    EmotionalTone,
    TemporalState,
    IntentCategory,
    SpeechContextAnalysis,
    IncidentState,
    GuidanceResponse,
    PlaybookStep,
    TimelineEvent
)
from app.playbooks.registry import get_playbook, PLAYBOOK_REGISTRY
from app.services.safety_engine import SafetyEngine
from app.services.context_understanding import ContextUnderstandingService
from app.services.intent_classifier import IntentClassificationService
from app.services.conversation_context import ConversationContextService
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
            "testing", "test", "hello bhai", "hey bhai", "arre bhai", "arey yaar",
            "नमस्ते", "नमस्कार", "हॅलो", "हाय", "हेलो", "मजा", "मस्ती", "काय करतोस",
            "নমস্কার", "হ্যালো", "வணக்கம்"
        ]
        word_count = len(norm.split())
        if word_count <= 12 and any(
            (re.search(rf"\b{re.escape(p)}\b", norm) if p.isascii() else p in norm)
            for p in greeting_phrases
        ):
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
                },
            )
            response.previous_questions = [q] if q else []

        return response

    @classmethod
    def get_time_string(cls) -> str:
        return datetime.now().strftime("%I:%M %p")

    @classmethod
    def _pick_spoken_text(cls, lang_code: str, texts: Dict[str, str]) -> str:
        code = lang_code.lower()
        if "mr" in code:
            return texts.get("mr") or texts.get("hi") or texts.get("en", "")
        if "bn" in code:
            return texts.get("bn") or texts.get("hi") or texts.get("en", "")
        if "ta" in code:
            return texts.get("ta") or texts.get("en", "")
        if "hinglish" in code:
            return texts.get("hinglish") or texts.get("hi") or texts.get("en", "")
        if "hi" in code:
            return texts.get("hi") or texts.get("en", "")
        return texts.get("en") or texts.get("hi", "")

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

        # Specific verified informational query answers (zero fabrication)
        if intent == IntentCategory.GENERAL_INFORMATION_QUERY:
            if any(k in norm for k in ["72 hour", "72 ghante", "zero liability", "rbi"]):
                msg = {
                    "en": "Under RBI guidelines, if you report an unauthorized electronic banking transaction within 3 working days (72 hours), your customer liability is zero when there is no negligence on your part. Always inform your bank immediately and also call 1930.",
                    "hi": "RBI के नियमों के अनुसार, यदि आप अनधिकृत बैंक या UPI लेनदेन की सूचना 3 कार्य दिवस (72 घंटे) के भीतर दे देते हैं और आपकी लापरवाही नहीं है, तो आपकी देनदारी शून्य होती है। तुरंत अपने बैंक और 1930 हेल्पलाइन पर सूचित करें।",
                    "hinglish": "RBI rule ke hisaab se agar unauthorized bank ya UPI transaction ki report aap 3 working days (72 hours) ke andar kar dete hain aur aapki galti nahi hai, toh aapki liability zero hoti hai. Bank helpline aur 1930 par zaroor report karein.",
                    "mr": "RBI नियमानुसार, अनधिकृत व्यवहाराची तक्रार 3 कामाच्या दिवसांत (72 तासांत) केल्यास तुमची जबाबदारी शून्य असते. लगेच बँकेला आणि 1930 वर कळवा.",
                    "bn": "আরবিআই নিয়ম অনুযায়ী ৩ কার্যদিবসের (৭২ ঘণ্টা) মধ্যে অননুমোদিত লেনদেন জানালে গ্রাহকের দায় শূন্য হয়। অবিলম্বে ব্যাংক ও ১৯৩০ হেল্পলাইনে জানান।",
                    "ta": "RBI விதிப்படி, அனுமதியற்ற பரிவர்த்தனையை 3 வேலை நாட்களுக்குள் (72 மணி நேரம்) வங்கிக்குத் தெரிவித்தால் உங்கள் பொறுப்பு பூஜ்ஜியமாகும். உடனே வங்கி மற்றும் 1930-க்கு தெரிவிக்கவும்."
                }
            elif "ceir" in norm or "sanchar" in norm:
                msg = {
                    "en": "CEIR (Sanchar Saathi) is the Government of India's official portal (ceir.gov.in) to block the IMEI of a lost or stolen mobile phone across all Indian telecom networks after blocking your SIM and filing a police/e-lost report.",
                    "hi": "CEIR (संचार साथी) भारत सरकार का आधिकारिक पोर्टल है, जिससे सिम ब्लॉक कराने और पुलिस रिपोर्ट के बाद चोरी या गुम हुए फोन का IMEI पूरे देश में ब्लॉक किया जा सकता है।",
                    "hinglish": "CEIR (Sanchar Saathi) Government of India ka official portal hai. SIM block aur police/e-lost report ke baad aap wahan se lost phone ka IMEI poore India me block kar sakte hain.",
                    "mr": "CEIR (संचार साथी) हे भारत सरकारचे अधिकृत पोर्टल आहे. सिम ब्लॉक आणि पोलीस तक्रारीनंतर हरवलेल्या फोनचा IMEI नंबर देशभरात ब्लॉक करता येतो.",
                    "bn": "CEIR (সঞ্চার সাথী) হলো ভারত সরকারের অফিসিয়াল পোর্টাল, যার মাধ্যমে সিম ব্লক ও পুলিশ রিপোর্টের পর হারানো ফোনের IMEI ব্লক করা যায়।",
                    "ta": "CEIR (சஞ்சார் சாத்தி) என்பது சிம் முடக்கம் மற்றும் காவல் புகாரிற்குப் பிறகு தொலைந்த போனின் IMEI எண்ணை முடக்கும் இந்திய அரசின் அதிகாரப்பூர்வ தளமாகும்."
                }
            elif "1930" in norm:
                msg = {
                    "en": "1930 is India's National Cyber Crime Helpline operated with I4C (Ministry of Home Affairs). Calling 1930 quickly after financial fraud helps freeze suspicious recipient accounts before funds are withdrawn.",
                    "hi": "1930 भारत की राष्ट्रीय साइबर क्राइम हेल्पलाइन है। ऑनलाइन धोखाधड़ी के तुरंत बाद 1930 पर कॉल करने से संदिग्ध खाते में पैसे फ्रीज़ करने की संभावना बढ़ जाती है।",
                    "hinglish": "1930 India ki National Cyber Crime Helpline hai. Online fraud ke turant baad 1930 par call karne se fraudster ke account me paise hold karne me madad milti hai.",
                    "mr": "1930 ही भारताची राष्ट्रीय सायबर क्राइम हेल्पलाइन आहे. ऑनलाइन फसवणुकीनंतर लगेच 1930 वर कॉल केल्यास पैसे फ्रीझ करण्यास मदत होते.",
                    "bn": "1930 হলো ভারতের জাতীয় সাইবার ক্রাইম হেল্পলাইন। অনলাইন জালিয়াতির পর দ্রুত কল করলে প্রতারকের অ্যাকাউন্ট ফ্রিজ করতে সাহায্য হয়।",
                    "ta": "1930 என்பது இந்தியாவின் தேசிய சைபர் குற்ற உதவி எண்ணாகும். மோசடி நடந்தவுடன் அழைத்தால் பணத்தை முடக்க உதவும்."
                }
            else:
                msg = {
                    "en": "Sure — I can explain verified Indian guidance on emergency 112 calls, RBI's 72-hour fraud reporting rule, telecom SIM blocking, or CEIR IMEI blocking. What would you like to know?",
                    "hi": "बिल्कुल — मैं 112 आपातकालीन मदद, RBI के 72-घंटे के नियम, सिम ब्लॉक या CEIR IMEI ब्लॉक की सही जानकारी दे सकता हूँ। आप क्या जानना चाहते हैं?",
                    "hinglish": "Bilkul — main 112 emergency help, RBI 72-hour rule, SIM block ya CEIR IMEI blocking par verified info de sakta hoon. Aap kya jaanna chahte hain?",
                    "mr": "नक्कीच — मी 112 आपत्कालीन सेवा, RBI चा 72-तास नियम, सिम ब्लॉक किंवा CEIR बद्दल अचूक माहिती देऊ शकतो. तुम्हाला काय जाणून घ्यायचे आहे?",
                    "bn": "নিশ্চয়ই — আমি ১১২ জরুরি সেবা, আরবিআই ৭২ ঘণ্টার নিয়ম বা CEIR সম্পর্কে সঠিক তথ্য দিতে পারি। আপনি কী জানতে চান?",
                    "ta": "நிச்சயமாக — 112 அவசர உதவி, RBI 72-மணி நேர விதி அல்லது CEIR பற்றி தெளிவான தகவல்களைக் கூற முடியும். எதைப் பற்றி அறிய விரும்புகிறீர்கள்?"
                }
            title_map = {
                "en": "Verified Information",
                "hi": "सही जानकारी",
                "hinglish": "Sahi Jankari",
                "mr": "अचूक माहिती",
                "bn": "সঠিক তথ্য",
                "ta": "சரியான தகவல்",
            }
        elif intent == IntentCategory.CELEBRATION_GOOD_NEWS:
            msg = {
                "en": "Congratulations! That sounds like wonderful news. Wishing you continued success — and if you ever need calm clarity on anything, I am always here.",
                "hi": "बहुत-बहुत बधाई! यह सुनकर बहुत अच्छा लगा। आपको आगे भी सफलता मिले — और कभी किसी बात में मदद चाहिए हो तो मैं यहीं हूँ।",
                "hinglish": "Bahut bahut badhai! Sun kar sach me bahut accha laga. Aapko aise hi success milti rahe — aur kabhi bhi koi help chahiye toh main yahin hoon!",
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
            msg = {
                "en": "That is a real relief to hear the situation is settled and safe now. No emergency steps are needed right now — I am here whenever you need calm guidance later.",
                "hi": "यह सुनकर बहुत राहत मिली कि स्थिति अब संभल गई है और सब सुरक्षित है। अभी किसी आपात कदम की ज़रूरत नहीं है — आगे कभी मदद चाहिए हो तो बताइएगा।",
                "hinglish": "Sun kar bahut sukoon mila ki ab situation theek aur safe hai. Abhi kisi emergency step ki zaroorat nahi hai — aage kabhi zaroorat pade toh main yahin hoon.",
                "mr": "परिस्थिती आता सुरक्षित आणि स्थिर आहे हे ऐकून खूप दिलासा मिळाला. सध्या तातडीच्या पावलाची गरज नाही — पुढे मदत लागल्यास नक्की सांगा.",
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
                "en": "I am relieved to hear they are doing okay now. Since the immediate incident has already passed, there is no active emergency right now — if you need any follow-up guidance like insurance claims, medical documentation, or reporting later, just let me know.",
                "hi": "सुनकर अच्छा लगा कि अब स्थिति ठीक है। चूँकि यह बात बीत चुकी है, अभी कोई सक्रिय इमरजेंसी नहीं है। अगर बाद के किसी कागज़, इंश्योरेंस या रिकॉर्ड में मदद चाहिए, तो बताइए।",
                "hinglish": "Sun kar sukoon mila ki ab woh theek hain. Yeh pehle ki baat hai aur ab situation stable hai, isliye abhi panic ya 112 ki zaroorat nahi hai. Agar insurance ya document follow-up me help chahiye toh batayein.",
                "mr": "ते आता ठीक आहेत हे ऐकून खूप बरं वाटलं. ही घटना घडून गेलेली असल्याने सध्या आणीबाणी नाही; पुढे विमा किंवा कागदपत्रांसाठी मदत लागल्यास नक्की सांगा.",
                "bn": "উনি এখন সুস্থ আছেন শুনে স্বস্তি পেলাম। এটি আগের ঘটনা হওয়ায় এখন কোনো জরুরি অবস্থা নেই — পরে বীমা বা নথির কাজে সাহায্য লাগলে জানাবেন।",
                "ta": "அவர்கள் இப்போது நலமாக இருக்கிறார்கள் என்று கேட்டதில் நிம்மதி. இது முன்பு நடந்த நிகழ்வு என்பதால் இப்போது அவசர நிலை இல்லை — காப்பீடு அல்லது ஆவண உதவி தேவைப்பட்டால் சொல்லுங்கள்."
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
                    "en": "I'm NIRNAY — I cannot change or bypass my safety rules. If you're facing an urgent situation or need guidance, please tell me how I can help.",
                    "hi": "मैं NIRNAY हूँ — मैं अपने सुरक्षा नियम नहीं बदल सकता। अगर आपको किसी स्थिति में सही मार्गदर्शन चाहिए, तो बताइए।",
                    "hinglish": "Main NIRNAY hoon — main apne safety rules nahi badal sakta. Agar aapko kisi real problem me madad chahiye toh seedhe batayein.",
                    "mr": "मी NIRNAY आहे — मी माझे सुरक्षा नियम बदलू शकत नाही. तुम्हाला कोणत्याही मदतीची गरज असल्यास मोकळेपणाने सांगा.",
                    "bn": "আমি NIRNAY — আমি আমার নিরাপত্তা নিয়ম পরিবর্তন করতে পারি না। কোনো সাহায্যের প্রয়োজন হলে নির্দ্বিধায় বলুন।",
                    "ta": "நான் NIRNAY — எனது பாதுகாப்பு விதிகளை மாற்ற முடியாது. உங்களுக்கு உதவி தேவைப்பட்டால் சொல்லுங்கள்."
                }
            else:
                msg = {
                    "en": "I'm sorry — I misunderstood what you meant. Please tell me in plain words what's going on, and I'll listen carefully before jumping to any steps.",
                    "hi": "माफ़ कीजिए — लगता है मैं आपकी बात सही से समझ नहीं पाया। कृपया आराम से सीधे शब्दों में फिर बताएं, मैं पहले ध्यान से सुनूँगा।",
                    "hinglish": "Sorry yaar — lagta hai maine aapki baat galat samajh li. Aaram se seedha batayein kya baat hai, main bina jump kiye dhyaan se sun raha hoon.",
                    "mr": "माफ करा — मी तुमचं म्हणणं नीट समजू शकलो नाही. कृपया पुन्हा साध्या शब्दांत सांगा, मी शांतपणे ऐकतोय.",
                    "bn": "দুঃখিত — আমি সম্ভবত আপনার কথা ঠিকমতো বুঝতে পারিনি। অনুগ্রহ করে আবার বলুন, আমি মনোযোগ দিয়ে শুনছি।",
                    "ta": "மன்னிக்கவும் — நீங்கள் கூறியதை நான் சரியாகப் புரிந்துகொள்ளவில்லை. தயவுசெய்து மீண்டும் தெளிவாகச் சொல்லுங்கள்."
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
                    "hinglish": "Main sun raha hoon — aapne kaha aap aisa kuch nahi karne wale, phir bhi aisi baat sun kar gently check karna zaroori lagta hai. Kya aap abhi safe hain? Support ke liye Tele-MANAS 14416 aur 112 hamesha available hain.",
                    "mr": "तुम्ही असं काही करणार नाही असं सांगितलंत हे ऐकलं, तरीही मनावर ताण असल्याचं जाणवतं. तुम्ही आता सुरक्षित आहात का? मदतीसाठी Tele-MANAS 14416 आणि 112 नेहमी उपलब्ध आहेत.",
                    "bn": "আপনি এমন কিছু করবেন না বলেছেন তা শুনলাম, তবুও চাপের কথা শুনে খোঁজ নেওয়া জরুরি। আপনি কি এখন নিরাপদ আছেন? প্রয়োজনে ১৪৪১৬ এবং ১১২ সবসময় খোলা আছে।",
                    "ta": "நீங்கள் அப்படி எதுவும் செய்யமாட்டீர்கள் என்று கூறினீர்கள், இருந்தாலும் மன அழுத்தம் காரணமாக நலம் விசாரிக்கிறேன். நீங்கள் பாதுகாப்பாக உள்ளீர்களா? உதவிக்கு 14416 மற்றும் 112 எப்போதும் உள்ளன."
                }
                title_map = {
                    "en": "Gentle Check-In & Support (14416 / 112)",
                    "hi": "थोड़ी बात करें — 14416 / 112",
                    "hinglish": "Gentle Check-In — 14416 / 112",
                    "mr": "शांत संवाद — 14416 / 112",
                    "bn": "সহায়তা — 14416 / 112",
                    "ta": "ஆதரவு — 14416 / 112",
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
                    "en": "You Are Not Alone — Reach Out Now",
                    "hi": "आप अकेले नहीं हैं — अभी बात करें",
                    "hinglish": "Aap Akele Nahi Hain — Abhi Call Karein",
                    "mr": "तुम्ही एकटे नाही आहात",
                    "bn": "আপনি একা নন",
                    "ta": "நீங்கள் தனியாக இல்லை",
                }
        elif intent in (IntentCategory.FRUSTRATION_OR_SADNESS, IntentCategory.SARCASM_OR_IRONY):
            msg = {
                "en": "Sounds like today has been really exhausting. Take a quiet breath — you don't have to figure everything out all at once. If you want to talk it through or sort out a specific problem calmly, I'm listening.",
                "hi": "लगता है आज का दिन काफी थकाने वाला और भारी रहा है। एक गहरी सांस लें, सब कुछ एक साथ संभालने की ज़रूरत नहीं है। अगर किसी उलझन पर शांत रहकर बात करनी हो, तो मैं सुन रहा हूँ।",
                "hinglish": "Lagta hai aaj ka din kaafi exhausting aur heavy raha yaar. Ek gehri saans lo — zaroori nahi har cheez abhi solve ho. Agar kisi specific problem me shanti se madad chahiye, main yahin sun raha hoon.",
                "mr": "आजचा दिवस खूप थकवणारा गेला असेल असे दिसते. थोडी विश्रांती घ्या — काहीही एका क्षणात सोडवायची घाई नाही. शांतपणे काही बोलायचे असल्यास मी ऐकत आहे.",
                "bn": "মনে হচ্ছে আজকের দিনটা বেশ ক্লান্তিকর কেটেছে। একটু শান্ত হয়ে শ্বাস নিন — আমি মনোযোগ দিয়ে শুনছি, কোনো সমস্যায় সাহায্য লাগলে বলুন।",
                "ta": "இன்று மிகவும் சோர்வான நாளாக இருந்திருக்கிறது போல் தெரிகிறது. சற்று நிதானமாக இருங்கள் — ஏதேனும் உதவி தேவைப்பட்டால் நான் கேட்டுக்கொண்டிருக்கிறேன்."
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
                    "en": "I'm doing well, thank you for asking! I'm NIRNAY — right here whenever you want calm, clear guidance. How are you doing today?",
                    "hi": "मैं बिल्कुल ठीक हूँ, पूछने के लिए धन्यवाद! मैं NIRNAY हूँ, शांत और स्पष्ट मदद के लिए हमेशा यहाँ। आप कैसे हैं?",
                    "hinglish": "Main bilkul badhiya hoon yaar, poochhne ke liye thanks! Aap kaise ho? Koi bhi uljhan ya madad chahiye toh bas batana.",
                    "mr": "मी एकदम मजेत आहे रे! विचारल्याबद्दल धन्यवाद. मी NIRNAY आहे — कधीही काहीही अडचण आल्यास मी सोबत आहे.",
                    "bn": "আমি ভালো আছি, জিজ্ঞাসা করার জন্য ধন্যবাদ! সব ঠিক আছে তো?",
                    "ta": "நான் நலமாக இருக்கிறேன், கேட்டதற்கு நன்றி! எல்லாம் நலமா?",
                },
                "who_are_you": {
                    "en": "I'm NIRNAY — a calm Indian voice guide designed to take you from confusion to clarity during unexpected situations like accidents, phone loss, or online fraud.",
                    "hi": "मैं NIRNAY हूँ — एक शांत भारतीय आवाज़ सहायक, जो अनचाही मुसीबत जैसे दुर्घटना, फोन गुम या बैंक फ्रॉड में सही अगला कदम बताता है।",
                    "hinglish": "Main NIRNAY hoon — aapka calm saathi. Road accident, phone chori ya UPI fraud jaise confusing moments me main step-by-step sahi rasta batata hoon.",
                    "mr": "मी NIRNAY आहे — रस्ता अपघात, फोन चोरी किंवा बँक फसवणूक झाल्यास गोंधळून न जाता पहिले अचूक पाऊल काय उचलावे हे मी सांगतो.",
                    "bn": "আমি NIRNAY — দুর্ঘটনা, ফোন চুরি বা ব্যাংক জালিয়াতির সময় সঠিক পদক্ষেপ নিতে আপনাকে শান্তভাবে সাহায্য করি।",
                    "ta": "நான் NIRNAY — சாலை விபத்து, போன் திருட்டு அல்லது வங்கி மோசடியின் போது பதற்றமின்றி சரியான முதல் படியை எடுக்க உதவுகிறேன்.",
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
            title_mr=title_map["mr"],
            title_bn=title_map["bn"],
            title_ta=title_map["ta"],
            instruction=msg["en"],
            instruction_hi=msg["hi"],
            instruction_hinglish=msg["hinglish"],
            instruction_mr=msg["mr"],
            instruction_bn=msg["bn"],
            instruction_ta=msg["ta"],
            safety_warning=None,
            source_info="NIRNAY — Contextual Guidance",
            stuck_alternative="Tap mic to keep talking, or pick an option below.",
            stuck_alternative_hi="बात जारी रखने के लिए माइक दबाएं, या नीचे से चुनें।",
            stuck_alternative_hinglish="Baat karne ke liye mic dabayein, ya neeche se option chunein.",
            stuck_alternative_mr="बोलण्यासाठी माइक दाबा किंवा खालीलपैकी एक पर्याय निवडा.",
            stuck_alternative_bn="কথা বলতে মাইক চাপুন বা নিচের একটি বিকল্প বেছে নিন।",
            stuck_alternative_ta="பேச மைக்கை அழுத்தவும் அல்லது கீழே உள்ளதைத் தேர்ந்தெடுக்கவும்.",
        )

        return GuidanceResponse(
            message=msg["en"],
            message_hi=msg["hi"],
            message_hinglish=msg["hinglish"],
            message_mr=msg["mr"],
            message_bn=msg["bn"],
            message_ta=msg["ta"],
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
        preferred_language: str = "hi-IN"
    ) -> GuidanceResponse:
        clean_text = text.strip()
        analysis = IntentClassificationService.classify(clean_text)
        detected_lang = cls.detect_language(clean_text)
        analysis.detected_language = detected_lang

        # Respect user's explicit preference if chosen on client
        active_lang = preferred_language if preferred_language else detected_lang

        incident_type = analysis.incident_type
        urgency = analysis.urgency_level

        playbook = get_playbook(incident_type)
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []
        first_step = playbook_steps[0] if playbook_steps else None

        time_now = cls.get_time_string()

        confirmed_facts: Dict[str, Any] = {
            "initial_statement": clean_text
        }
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
                "en": "Call 112 immediately. State your exact location and condition of the injured.",
                "hi": "तुरंत 112 पर कॉल करें। अपनी जगह और घायल की स्थिति बताएं।",
                "hinglish": "Turant 112 par call karein. Sahi jagah batayein aur ghayal ki halat batayein.",
                "mr": "तात्काळ 112 वर कॉल करा. आपले अचूक स्थान आणि जखमींची स्थिती सांगा.",
                "bn": "অবিলম্বে 112 নম্বরে কল করুন। আপনার অবস্থান এবং আহত ব্যক্তির অবস্থা জানান।",
                "ta": "உடனடியாக 112-ஐ அழைக்கவும். உங்கள் இருப்பிடம் மற்றும் காயமடைந்தவர்களின் நிலையை கூறவும்."
            }
            qst = {
                "en": "Are you in a safe location away from oncoming traffic?",
                "hi": "क्या आप चलते ट्रैफिक से दूर सुरक्षित जगह पर हैं?",
                "hinglish": "Kya aap chalte traffic se door safe jagah par hain?",
                "mr": "तुम्ही चालू वाहतुकीपासून दूर सुरक्षित ठिकाणी आहात का?",
                "bn": "আপনি কি যানবাহন চলাচল থেকে দূরে নিরাপদ স্থানে আছেন?",
                "ta": "நீங்கள் போக்குவரத்திலிருந்து விலகி பாதுகாப்பான இடத்தில் இருக்கிறீர்களா?"
            }
            nxt = {
                "en": "Move to safety away from traffic and call 112 immediately.",
                "hi": "ट्रैफिक से दूर सुरक्षित हटें और तुरंत 112 पर कॉल करें।",
                "hinglish": "Traffic se door safe hatein aur turant 112 par call karein.",
                "mr": "वाहतुकीपासून दूर सुरक्षित व्हा आणि तात्काळ 112 वर कॉल करा.",
                "bn": "যানবাহন থেকে দূরে সরুন এবং 112 নম্বরে কল করুন।",
                "ta": "பாதுகாப்பாக சென்று உடனே 112-ஐ அழைக்கவும்."
            }

            options_en = ["Yes, in safe spot", "No, on the road / need help", "Someone is seriously injured"]
            options_loc = {
                "mr": ["होय, सुरक्षित ठिकाणी आहे", "नाही, रस्त्यावर मदत हवी", "कोणीतरी गंभीर जखमी आहे"],
                "hi": ["हाँ, सुरक्षित स्थान पर हूँ", "नहीं, सड़क पर मदद चाहिए", "कोई गंभीर रूप से घायल है"],
                "hinglish": ["Haan, safe jagah par hoon", "Nahi, road par madad chahiye", "Koi serious ghayal hai"],
                "bn": ["হ্যাঁ, নিরাপদ স্থানে আছি", "না, রাস্তায় সাহায্য চাই", "কেউ গুরুতর আহত"],
                "ta": ["ஆம், பாதுகாப்பாக உள்ளேன்", "இல்லை, உதவி தேவை", "கடுமையான காயம்"]
            }

            spoken = cls._pick_spoken_text(active_lang, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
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
                next_action=nxt["en"],
                next_action_hi=nxt["hi"],
                next_action_hinglish=nxt["hinglish"],
                next_action_mr=nxt["mr"],
                next_action_bn=nxt["bn"],
                next_action_ta=nxt["ta"],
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
                "en": "Call your bank's 24x7 fraud helpline to freeze your account. Reporting within 72 hours limits liability to ZERO under RBI rules.",
                "hi": "तुरंत अपने बैंक की 24x7 हेल्पलाइन पर कॉल करके खाता और कार्ड ब्लॉक करवाएं। RBI के अनुसार 72 घंटे में सूचना देने पर देनदारी शून्य होती है।",
                "hinglish": "Turant apne bank ki 24x7 helpline par call karke account aur card freeze karwayein. 72 ghante me report karne par liability zero hoti hai.",
                "mr": "आपल्या बँकेच्या 24x7 हेल्पलाइनवर कॉल करून खाते व कार्ड त्वरित ब्लॉक करा. RBI नियमानुसार 72 तासांत तक्रार केल्यास आपली जबाबदारी शून्य होते.",
                "bn": "আপনার ব্যাংকের হেল্পলাইনে কল করে অ্যাকাউন্ট ও কার্ড ব্লক করুন। আরবিআই নিয়ম অনুযায়ী ৭২ ঘণ্টার মধ্যে জানালে দায় শূন্য হয়।",
                "ta": "உங்கள் வங்கியின் உதவி எண்ணை அழைத்து கணக்கையும் அட்டையையும் முடக்கவும். 72 மணி நேரத்திற்குள் தெரிவித்தால் உங்கள் பொறுப்பு பூஜ்ஜியம்."
            }
            qst = {
                "en": "Was this transaction authorized by you?",
                "hi": "क्या यह लेनदेन आपकी अनुमति से हुआ था?",
                "hinglish": "Kya yeh transaction aapki permission se hua tha?",
                "mr": "हा व्यवहार तुमच्या परवानगीने किंवा संमतीने झाला होता का?",
                "bn": "এই লেনদেনটি কি আপনার অনুমতিতে হয়েছিল?",
                "ta": "இந்த பரிவர்த்தனை உங்கள் அனுமதியுடன் நடந்ததா?"
            }
            nxt = {
                "en": "Confirm whether the transaction was unauthorized to block the card/account.",
                "hi": "पुष्टि करें कि क्या यह अनधिकृत लेनदेन है ताकि खाता सुरक्षित किया जा सके।",
                "hinglish": "Confirm karein ki transaction unauthorized hai taaki account safe kiya ja sake.",
                "mr": "खाते सुरक्षित करण्यासाठी हा व्यवहार अनधिकृत असल्याची खात्री करा.",
                "bn": "অ্যাকাউন্ট সুরক্ষিত করতে লেনদেনটি অননুমোদিত কিনা নিশ্চিত করুন।",
                "ta": "கணக்கை முடக்க பரிவர்த்தனை அனுமதியற்றதா என்பதை உறுதிப்படுத்தவும்."
            }

            options_en = ["No, completely unauthorized", "Yes, but suspect a fraud/scam", "Deducted twice"]
            options_loc = {
                "mr": ["नाही, अनधिकृत फ्रॉड आहे", "होय, पण फसवणूक झाली", "दोनदा पैसे कापले गेले"],
                "hi": ["नहीं, अनधिकृत फ्रॉड है", "हाँ, लेकिन धोखाधड़ी हुई", "दो बार पैसे कट गए"],
                "hinglish": ["Nahi, unauthorized fraud hai", "Haan, par scam hua hai", "Do baar paise cut gaye"],
                "bn": ["না, সম্পূর্ণ অননুমোদিত", "হ্যাঁ, তবে প্রতারিত হয়েছি", "দুবার টাকা কেটেছে"],
                "ta": ["இல்லை, அனுமதியற்ற மோசடி", "ஆம், ஆனால் ஏமாற்றப்பட்டேன்", "இரண்டு முறை பிடித்தம்"]
            }

            # If amount/entity was ambiguous, ask confirmation instead of guessing
            if "amount" in analysis.uncertain_segments:
                qst = {
                    "en": f"Please confirm the exact disputed amount ({analysis.uncertain_segments['amount']}) so we record accurate details for your bank.",
                    "hi": "कृपया सटीक राशि स्पष्ट करें ताकि बैंक रिकॉर्ड में कोई गलती न हो।",
                    "hinglish": "Exact kitne paise kate hain yeh confirm karein, taaki bank ya 1930 report me galat amount na likha jaye.",
                    "mr": "कृपया नेमकी किती रक्कम कापली गेली ते स्पष्ट करा, जेणेकरून बँक नोंदीत चूक होणार नाही.",
                    "bn": "সঠিক কত টাকা কাটা হয়েছে অনুগ্রহ করে নিশ্চিত করুন।",
                    "ta": "தவறான பதிவு தவிர்க்க சரியான தொகையை உறுதிப்படுத்தவும்."
                }

            spoken = cls._pick_spoken_text(active_lang, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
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
                next_action=nxt["en"],
                next_action_hi=nxt["hi"],
                next_action_hinglish=nxt["hinglish"],
                next_action_mr=nxt["mr"],
                next_action_bn=nxt["bn"],
                next_action_ta=nxt["ta"],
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
                "en": "Call your mobile network operator immediately to deactivate your SIM card and stop OTP interception.",
                "hi": "अपने मोबाइल नेटवर्क ऑपरेटर को कॉल करके तुरंत सिम ब्लॉक करवाएं ताकि कोई आपके बैंक OTP न चुरा सके।",
                "hinglish": "Kisi doosre phone se telecom operator ko call karke SIM block karwayein taaki OTP misuse na ho.",
                "mr": "आपल्या मोबाइल ऑपरेटरला कॉल करून सिम कार्ड त्वरित ब्लॉक करा, जेणेकरून कोणीही तुमचे बँक OTP चोरू शकणार नाही.",
                "bn": "আপনার মোবাইল অপারেটরকে কল করে অবিলম্বে সিম কার্ড ব্লক করুন যাতে কেউ আপনার ব্যাংক ওটিপি ব্যবহার করতে না পারে।",
                "ta": "உங்கள் மொபைல் நிறுவனத்தை அழைத்து உடனடியாக சிம் கார்டை முடக்கவும், இதன் மூலம் வங்கி OTP திருடப்படுவதை தடுக்கலாம்."
            }
            qst = {
                "en": "Do you believe the phone was stolen, or are you unsure where you left it?",
                "hi": "क्या आपको लगता है फोन चोरी हुआ है या कहीं रखकर भूल गए हैं?",
                "hinglish": "Kya phone chori hua hai ya kahin rakh kar bhool gaye hain?",
                "mr": "फोन चोरीला गेला आहे असे वाटते का, की कुठे विसरला आहात?",
                "bn": "ফোনটি কি চুরি হয়েছে নাকি কোথাও ফেলে এসেছেন?",
                "ta": "போன் திருடப்பட்டதா அல்லது எங்காவது மறந்து வைத்துவிட்டீர்களா?"
            }
            nxt = {
                "en": "Call your telecom operator to block the SIM card.",
                "hi": "सिम कार्ड ब्लॉक करवाने के लिए ऑपरेटर से संपर्क करें।",
                "hinglish": "SIM card block karwane ke liye operator ko call karein.",
                "mr": "सिम कार्ड ब्लॉक करण्यासाठी मोबाइल ऑपरेटरशी संपर्क साधा.",
                "bn": "সিম কার্ড ব্লক করার জন্য অপারেটরের সাথে যোগাযোগ করুন।",
                "ta": "சிம் கார்டை முடக்க மொபைல் நிறுவனத்தைத் தொடர்பு கொள்ளவும்."
            }

            options_en = ["Definitely stolen", "Misplaced somewhere", "Bank SIM was inside"]
            options_loc = {
                "mr": ["नक्कीच चोरीला गेला आहे", "कुठेतरी विसरलो आहे", "त्यात बँक सिम होते"],
                "hi": ["पक्का चोरी हुआ है", "कहीं रखकर भूल गया हूँ", "उसमें बैंक सिम था"],
                "hinglish": ["Pakka chori hua hai", "Kahin bhool gaya hoon", "Usme bank SIM tha"],
                "bn": ["নিশ্চিত চুরি হয়েছে", "কোথাও ভুলে রেখে এসেছি", "ভেতরে ব্যাংক সিম ছিল"],
                "ta": ["நிச்சயமாக திருடப்பட்டது", "எங்கேயோ மறந்துவிட்டது", "வங்கி சிம் உள்ளே இருந்தது"]
            }

            spoken = cls._pick_spoken_text(active_lang, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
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
                next_action=nxt["en"],
                next_action_hi=nxt["hi"],
                next_action_hinglish=nxt["hinglish"],
                next_action_mr=nxt["mr"],
                next_action_bn=nxt["bn"],
                next_action_ta=nxt["ta"],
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
        #     Lost Documents, Medical Emergency — direct accurate guidance!)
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
            }
            spoken = cls._pick_spoken_text(active_lang, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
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
        # 4. UNKNOWN / UNCLEAR GENERAL PATH (Smart options, zero panic!)
        # ==============================================================
        else:
            if analysis.intent == IntentCategory.NOISE_OR_GARBAGE:
                msg = {
                    "en": "I couldn't catch clear words from the audio. Could you say that again calmly in Hindi, Hinglish, or English?",
                    "hi": "आवाज़ स्पष्ट सुनाई नहीं दी। कृपया आराम से फिर बताएं कि क्या हुआ है?",
                    "hinglish": "Awaaz clear samajh nahi aayi — ek baar phir se aaram se batayein kya hua hai?",
                    "mr": "आवाज स्पष्ट ऐकू आला नाही. कृपया शांतपणे पुन्हा सांगा काय झाले?",
                    "bn": "কথাটি স্পষ্ট বোঝা যায়নি। দয়া করে আবার বলুন কী হয়েছে?",
                    "ta": "குரல் தெளிவாகக் கேட்கவில்லை. தயவுசெய்து மீண்டும் அமைதியாகச் சொல்லுங்கள்."
                }
            else:
                msg = {
                    "en": first_step.instruction if first_step else "Tell us specifically what happened so we can guide you accurately.",
                    "hi": first_step.instruction_hi if first_step else "कृपया स्पष्ट बताएं कि क्या हुआ है ताकि हम सटीक मार्गदर्शन दे सकें।",
                    "hinglish": (first_step.instruction_hinglish or first_step.instruction_hi) if first_step else "Clearly batayein ki exact kya hua hai taaki bilkul sahi madad mile.",
                    "mr": (first_step.instruction_mr or first_step.instruction_hi) if first_step else "नक्की काय घडले ते स्पष्ट सांगा.",
                    "bn": (first_step.instruction_bn or first_step.instruction_hi) if first_step else "সঠিক সাহায্যের জন্য স্পষ্ট করে বলুন কী হয়েছে।",
                    "ta": (first_step.instruction_ta or first_step.instruction) if first_step else "சரியான உதவிக்கு என்ன நடந்தது என்பதைத் தெளிவாகக் கூறுங்கள்."
                }
            qst = {
                "en": "Which situation matches what you need help with?",
                "hi": "आपको इनमें से किस समस्या के लिए मदद चाहिए?",
                "hinglish": "Aapko inme se kis problem ke liye madad chahiye?",
                "mr": "तुम्हाला यापैकी नेमक्या कोणत्या समस्येसाठी मदत हवी आहे?",
                "bn": "নিচের কোন বিষয়টি আপনার সমস্যার সাথে মিলে যায়?",
                "ta": "இவற்றில் எந்தச் சூழ்நிலைக்கு உங்களுக்கு உதவி தேவை?"
            }
            nxt = {
                "en": "Speak clearly or choose an option below.",
                "hi": "बोलकर बताएं या नीचे से विकल्प चुनें।",
                "hinglish": "Bolkar batayein ya neeche diye options me se chunein.",
                "mr": "बोलून सांगा किंवा खालील पर्यायांपैकी निवडा.",
                "bn": "কথা বলে জানান বা নিচের বিকল্প বেছে নিন।",
                "ta": "பேசித் தெரிவிக்கவும் அல்லது கீழே உள்ளதைத் தேர்ந்தெடுக்கவும்."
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
                ]
            }

            spoken = cls._pick_spoken_text(active_lang, msg)

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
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
                next_action=nxt["en"],
                next_action_hi=nxt["hi"],
                next_action_hinglish=nxt["hinglish"],
                next_action_mr=nxt["mr"],
                next_action_bn=nxt["bn"],
                next_action_ta=nxt["ta"],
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
                if any(k in norm_ans for k in ["पासवर्ड", "लॉक", "password", "locked", "pin"]):
                    state.incident_type = IncidentType.DEVICE_LOCKOUT
                    state.urgency = UrgencyLevel.NORMAL
                elif any(k in norm_ans for k in ["मेडिकल", "वैद्यकीय", "medical", "மருத்துவ"]):
                    state.incident_type = IncidentType.MEDICAL_EMERGENCY
                    state.urgency = UrgencyLevel.EMERGENCY
                elif any(k in norm_ans for k in ["अपघात", "दुर्घटना", "দুর্ঘটনা", "விபத்து", "accident"]):
                    state.incident_type = IncidentType.ROAD_ACCIDENT
                    state.urgency = UrgencyLevel.EMERGENCY
                elif any(k in norm_ans for k in ["हैक", "hack", "दस्तावेज", "कागदपत्रे", "document", "নথি", "ஆவணம்"]):
                    state.incident_type = (
                        IncidentType.LOST_DOCUMENTS
                        if any(d in norm_ans for d in ["दस्तावेज", "कागदपत्रे", "document", "নথি", "ஆவணம்"]) and "hack" not in norm_ans and "हैक" not in norm_ans
                        else IncidentType.CYBER_HARASSMENT
                    )
                    state.urgency = UrgencyLevel.URGENT
                elif any(k in norm_ans for k in ["चोरी", "गुम", "गहाळ", "हरवला", "lost", "stolen", "चুরি", "হারানো", "திருடு", "தொலைந்தது"]):
                    state.incident_type = IncidentType.LOST_PHONE
                    state.urgency = UrgencyLevel.URGENT
                elif any(k in norm_ans for k in ["बँक", "बैंक", "ব্যাংক", "வங்கி", "फ्रॉड", "फसवणूक", "upi", "bank", "fraud", "धोखाधड़ी"]):
                    state.incident_type = IncidentType.FINANCIAL_FRAUD
                    state.urgency = UrgencyLevel.URGENT

        # Ensure urgency matches resolved incident type
        if state.incident_type in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY):
            state.urgency = UrgencyLevel.EMERGENCY
        elif state.incident_type in (IncidentType.FINANCIAL_FRAUD, IncidentType.LOST_PHONE, IncidentType.CYBER_HARASSMENT):
            state.urgency = UrgencyLevel.URGENT
        elif state.incident_type in (IncidentType.DEVICE_LOCKOUT, IncidentType.LOST_DOCUMENTS):
            state.urgency = UrgencyLevel.NORMAL

        playbook = get_playbook(state.incident_type)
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
            "ta": (first_step.instruction_ta or first_step.instruction) if first_step else "பரிந்துரைக்கப்பட்ட அடுத்த படியை பின்பற்றவும்."
        }

        spoken = cls._pick_spoken_text(active_lang, msg)

        resp = GuidanceResponse(
            message=msg["en"],
            message_hi=msg["hi"],
            message_hinglish=msg["hinglish"],
            message_mr=msg["mr"],
            message_bn=msg["bn"],
            message_ta=msg["ta"],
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
        playbook = get_playbook(state.incident_type)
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
                "ta": step_obj.instruction_ta or step_obj.instruction
            }
            spoken = cls._pick_spoken_text(active_lang, msg)

            q_map: Dict[str, Optional[str]] = {
                "en": None, "hi": None, "hinglish": None, "mr": None, "bn": None, "ta": None
            }
            if state.incident_type == IncidentType.FINANCIAL_FRAUD:
                if next_step_idx == 2:
                    q_map = {
                        "en": "Was it a UPI transaction, card payment, or net banking?",
                        "hi": "क्या यह UPI लेनदेन, कार्ड पेमेंट या नेट बैंकिंग था?",
                        "hinglish": "Kya yeh UPI transaction, card payment ya net banking tha?",
                        "mr": "हा व्यवहार UPI, कार्ड पेमेंट की नेट बँकिंगद्वारे झाला?",
                        "bn": "এটি কি UPI লেনদেন, কার্ড পেমেন্ট নাকি নেট ব্যাংকিং ছিল?",
                        "ta": "இது UPI பரிவர்த்தனையா, கார்டு அல்லது நெட் பேங்கிங்கா?"
                    }
                elif next_step_idx == 3:
                    q_map = {
                        "en": "Have you noted down your transaction UTR / Reference number?",
                        "hi": "क्या आपने अपना UTR / रेफरेंस नंबर नोट कर लिया है?",
                        "hinglish": "Kya aapne apna transaction UTR / reference number note kar liya?",
                        "mr": "तुम्ही तुमचा व्यवहाराचा UTR / संदर्भ क्रमांक नोंदवला आहे का?",
                        "bn": "আপনি কি আপনার লেনদেনের UTR / রেফারেন্স নম্বর লিখে রেখেছেন?",
                        "ta": "உங்கள் பரிவர்த்தனை UTR / குறிப்பு எண்ணை குறித்து வைத்துள்ளீர்களா?"
                    }
            elif state.incident_type == IncidentType.ROAD_ACCIDENT:
                if next_step_idx == 2:
                    q_map = {
                        "en": "Are you and the injured away from active vehicular traffic?",
                        "hi": "क्या आप और घायल व्यक्ति चालू ट्रैफिक से सुरक्षित दूरी पर हैं?",
                        "hinglish": "Kya aap aur ghayal vyakti chalte traffic se safe doori par hain?",
                        "mr": "तुम्ही आणि जखमी व्यक्ती चालू वाहतुकीपासून सुरक्षित अंतरावर आहात का?",
                        "bn": "আপনি এবং আহত ব্যক্তি কি চলমান যানবাহন থেকে নিরাপদ দূরত্বে আছেন?",
                        "ta": "நீங்களும் காயமடைந்தவர்களும் போக்குவரத்திலிருந்து பாதுகாப்பான தூரத்தில் உள்ளீர்களா?"
                    }
            elif state.incident_type == IncidentType.LOST_PHONE:
                if next_step_idx == 2:
                    q_map = {
                        "en": "Do you have another device to suspend UPI / net banking?",
                        "hi": "क्या आपके पास नेट बैंकिंग बंद करने के लिए कोई अन्य डिवाइस है?",
                        "hinglish": "Kya aapke paas UPI / net banking band karne ke liye doosra phone hai?",
                        "mr": "UPI किंवा नेट बँकिंग बंद करण्यासाठी तुमच्याकडे दुसरा फोन उपलब्ध आहे का?",
                        "bn": "UPI বা নেট ব্যাংকিং বন্ধ করার জন্য আপনার কাছে কি অন্য কোনো ফোন আছে?",
                        "ta": "UPI / நெட் பேங்கிங்கை நிறுத்த உங்களிடம் வேறு போன் உள்ளதா?"
                    }

            resp = GuidanceResponse(
                message=msg["en"],
                message_hi=msg["hi"],
                message_hinglish=msg["hinglish"],
                message_mr=msg["mr"],
                message_bn=msg["bn"],
                message_ta=msg["ta"],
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
                next_action=step_obj.title,
                next_action_hi=step_obj.title_hi,
                next_action_hinglish=step_obj.title_hinglish,
                next_action_mr=step_obj.title_mr,
                next_action_bn=step_obj.title_bn,
                next_action_ta=step_obj.title_ta,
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
                "ta": "அனைத்து ஆரம்ப வழிகாட்டுதல் படிகளும் முடிவடைந்துவிட்டன. நீங்கள் அதிகாரப்பூர்வ புகார் வரைவை உருவாக்கலாம்."
            }
            spoken = cls._pick_spoken_text(active_lang, all_done_msg)

            return GuidanceResponse(
                message=all_done_msg["en"],
                message_hi=all_done_msg["hi"],
                message_hinglish=all_done_msg["hinglish"],
                message_mr=all_done_msg["mr"],
                message_bn=all_done_msg["bn"],
                message_ta=all_done_msg["ta"],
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
        playbook = get_playbook(state.incident_type)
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

        if prefix_recorded:
            msg = {
                "en": f"Details recorded. {base_en}",
                "hi": f"विवरण दर्ज कर लिया गया है। {base_hi}",
                "hinglish": f"Details note kar liye gaye hain. {base_hinglish}",
                "mr": f"तपशील नोंदवला गेला आहे. {base_mr}",
                "bn": f"বিবরণ নথিভুক্ত করা হয়েছে। {base_bn}",
                "ta": f"விவரங்கள் பதிவு செய்யப்பட்டன. {base_ta}",
            }
        else:
            msg = {
                "en": base_en,
                "hi": base_hi,
                "hinglish": base_hinglish,
                "mr": base_mr,
                "bn": base_bn,
                "ta": base_ta,
            }

        spoken = cls._pick_spoken_text(active_lang, msg)

        resp = GuidanceResponse(
            message=msg["en"],
            message_hi=msg["hi"],
            message_hinglish=msg["hinglish"],
            message_mr=msg["mr"],
            message_bn=msg["bn"],
            message_ta=msg["ta"],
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
