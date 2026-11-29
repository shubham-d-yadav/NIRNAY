import re
import uuid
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
        clean = text.strip()
        norm = cls._normalize_text(clean)

        if cls._classify_casual_intent(clean) is not None:
            return IncidentType.GENERAL_GUIDANCE

        phone_indicators = [
            "phone", "mobile", "handset", "device", "sim", "smartphone", "iphone",
            "android", "फोन", "मोबाईल", "मोबाइल", "போன்", "கைபேசி", "ফোন"
        ]
        loss_indicators = [
            "missing", "lost", "stolen", "chori", "kho gaya", "kho gayi",
            "gir gaya", "haravla", "tholaithuvittathu", "snatched", "pickpocket",
            "हरवला", "चोरी", "खो गया", "खो गई", "गुम", "தொலைந்து", "காணவில்லை",
            "चोरीला गेला", "नाही सापडत", "gum ho gaya", "gum gaya",
            "nahi mila", "nahi mil raha", "nahi sapat",
            "চুরি", "হারিয়ে গেছে"
        ]
        has_phone = any(w in norm for w in phone_indicators)
        has_loss = any(w in norm for w in loss_indicators)

        # 1. Device Lockout / Forgot Password / PIN / Pattern (CHECK BEFORE LOST_PHONE!)
        lock_creds = [
            "password", "passcode", "passward", "pin", "pattern", "lock", "unlock",
            "screen lock", "face lock", "fingerprint", "apple id", "icloud",
            "पासवर्ड", "पासवॉर्ड", "पिन", "पैटर्न", "लॉक", "अनलॉक", "कोड",
            "পাসওয়ার্ড", "লক", "கடவுச்சொல்"
        ]
        forgot_cues = [
            "forgot", "forget", "bhool", "bhul", "visar", "locked out", "kholna",
            "khul nahi", "open nahi", "reset", "recover", "yaad nahi",
            "भूल", "विसर", "खुल नहीं", "लॉक हो", "अनलॉक", "कैसे खोलें", "कसे उघडायचे",
            "ভুলে", "মறந்து"
        ]
        has_cred = any(w in norm for w in lock_creds)
        has_forgot = any(w in norm for w in forgot_cues)
        if has_cred and (has_forgot or has_phone) and not has_loss:
            return IncidentType.DEVICE_LOCKOUT
        if any(w in norm for w in ["forgot password", "forgot my password", "password bhool", "password bhul", "पासवर्ड भूल", "पिन भूल", "लॉक हो गया"]):
            return IncidentType.DEVICE_LOCKOUT

        # 2. Road Accident Keywords
        accident_kws = [
            "accident", "injured", "injury", "blood", "bleeding", "chot", "ghayal",
            "collision", "hit and run", "takkar", "takra", "gaadi accident", "apghat",
            "khiti", "vibaththu", "casualty", "crash", "thok", "bike gir", "car crash",
            "aag lag", "fire", "अपघात", "दुर्घटना", "घायल", "चोट", "जखमी", "रक्त", "खून", "आग",
            "गाडी अपघात", "रस्ता अपघात", "धडक",
            "maa ka accident", "papa ka accident", "bhai ka accident",
            "meri maa accident", "mere papa accident",
            "விபத்து", "காயம்", "ரத்தம்", "দুর্ঘটনা", "আহত"
        ]
        if any(w in norm for w in accident_kws):
            return IncidentType.ROAD_ACCIDENT

        # 3. Medical & Health Emergency Keywords
        medical_kws = [
            "medical emergency", "ambulance", "chest pain", "heart attack", "breathing",
            "unconscious", "behosh", "seizure", "poison", "burn", "fracture", "fainted",
            "doctor chahiye", "hospital", "tabiyat kharab", "chakkar aa",
            "सांस", "बेहोश", "सीने में दर्द", "एम्बुलेंस", "हॉस्पिटल", "अस्पताल", "रुग्णालय",
            "जल गया", "जहर", "दिल का दौरा", "तबीयत", "अस्वस्थ",
            "অ্যাম্বুলেন্স", "மருத்துவமனை"
        ]
        if any(w in norm for w in medical_kws):
            return IncidentType.MEDICAL_EMERGENCY

        # 4. Cyber Harassment / Account Hacked / Blackmail
        cyber_harass_kws = [
            "blackmail", "extortion", "sextortion", "harass", "harassment", "cyberbully",
            "account hack", "instagram hack", "whatsapp hack", "facebook hack", "gmail hack",
            "id hack", "fake profile", "fake account", "morphed", "threat", "dhamki",
            "ब्लैकमेल", "हैक", "धमकी", "फेक अकाउंट", "बदनाम", "হ্যাক", "হুমকি", "மிரட்டல்"
        ]
        if any(w in norm for w in cyber_harass_kws):
            return IncidentType.CYBER_HARASSMENT

        # 5. Lost / Stolen Phone Keywords (ONLY when loss/theft is actually indicated)
        if has_phone and has_loss:
            return IncidentType.LOST_PHONE

        if any(w in norm for w in [
            "haravla", "tholaithuvittathu", "हरवला", "फोन हरवला",
            "போன் தொலைந்து", "मोबाईल हरवला", "चोरीला गेला", "फोन चोरी", "फोन गुम"
        ]):
            return IncidentType.LOST_PHONE

        # 6. Financial Fraud Keywords
        fraud_kws = [
            "paise", "money", "deduct", "kete", "cut", "kat gaye", "taka",
            "transaction", "unauthorized", "scam", "fraud", "cheat", "dhoka",
            "debit", "withdrawal", "khate se", "paise nikal", "cyber",
            "upi", "gpay", "phonepe", "paytm", "otp", "kyc", "phishing",
            "पैसे", "खाते", "रुपये", "फ्रॉड", "टाका", "काटा", "পয়সা",
            "पैसे कापले", "पैसे गेले", "फसवणूक", "अनधिकृत", "धोखाधड़ी",
            "account mein se", "account se", "online fraud", "upi fraud",
            "paisa gaya", "paisa chori", "bank fraud", "otp fraud",
            "mera account", "mere account", "bank se", "rupee", "rupaye",
            "টাকা", "জালিয়াতি", "மோசடி", "பணம்"
        ]
        if any(w in norm for w in fraud_kws):
            return IncidentType.FINANCIAL_FRAUD

        if ("account" in norm or "bank" in norm or "बँक" in norm or "खाते" in norm or "खाता" in norm) and not has_phone:
            return IncidentType.FINANCIAL_FRAUD

        # 7. Lost Documents / Wallet
        doc_kws = [
            "aadhaar", "aadhar", "pan card", "driving license", "dl", "passport",
            "wallet", "purse", "atm card", "debit card", "credit card", "voter id",
            "आधार", "पैन कार्ड", "पासपोर्ट", "लाइसेंस", "पर्स", "बटुआ", "वॉलेट", "एटीएम"
        ]
        if any(w in norm for w in doc_kws) and (has_loss or "lost" in norm or "chori" in norm or "gum" in norm or "गुम" in norm):
            return IncidentType.LOST_DOCUMENTS

        return IncidentType.UNKNOWN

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
    def process_initial_statement(
        cls,
        text: str,
        preferred_language: str = "hi-IN"
    ) -> GuidanceResponse:
        clean_text = text.strip()
        detected_lang = cls.detect_language(clean_text)

        # Respect user's explicit preference if chosen on client
        active_lang = preferred_language if preferred_language else detected_lang

        incident_type = cls.classify_incident(clean_text)
        if incident_type in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY):
            urgency = UrgencyLevel.EMERGENCY
        elif incident_type in (IncidentType.FINANCIAL_FRAUD, IncidentType.LOST_PHONE, IncidentType.CYBER_HARASSMENT):
            urgency = UrgencyLevel.URGENT
        elif incident_type in (IncidentType.DEVICE_LOCKOUT, IncidentType.LOST_DOCUMENTS, IncidentType.GENERAL_GUIDANCE):
            urgency = UrgencyLevel.NORMAL
        else:
            urgency = SafetyEngine.assess_urgency(clean_text, is_accident=False)

        playbook = get_playbook(incident_type)
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []
        first_step = playbook_steps[0] if playbook_steps else None

        time_now = cls.get_time_string()

        confirmed_facts: Dict[str, Any] = {
            "initial_statement": clean_text
        }
        uncertain_facts: Dict[str, Any] = {}

        incident_label_en = {
            IncidentType.ROAD_ACCIDENT: "an accident",
            IncidentType.FINANCIAL_FRAUD: "unauthorized transaction / fraud",
            IncidentType.LOST_PHONE: "a lost phone",
            IncidentType.DEVICE_LOCKOUT: "a forgotten password / device lockout",
            IncidentType.CYBER_HARASSMENT: "online harassment / hacked account",
            IncidentType.LOST_DOCUMENTS: "lost wallet or official documents",
            IncidentType.MEDICAL_EMERGENCY: "a medical emergency",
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

        # ==============================================================
        # 0. GENERAL / CASUAL CONVERSATION PATH
        # ==============================================================
        if incident_type == IncidentType.GENERAL_GUIDANCE:
            casual_kind = cls._classify_casual_intent(clean_text) or "banter"

            casual_responses = {
                "how_are_you": {
                    "en": "I'm doing great, thank you for asking! I'm NIRNAY — always right here whenever you need a calm hand. Everything okay, or want help with something?",
                    "hi": "मैं बिल्कुल ठीक हूँ, पूछने के लिए धन्यवाद! मैं NIRNAY हूँ, हमेशा आपकी मदद के लिए यहाँ हूँ। बताइए, सब ठीक है या किसी चीज़ में मदद चाहिए?",
                    "hinglish": "Main bilkul badhiya hoon yaar, poochhne ke liye thanks! Sab theek hai na? Agar koi bhi tension ya problem ho toh be-jhijhak batao.",
                    "mr": "मी एकदम मजेत आहे रे! विचारल्याबद्दल धन्यवाद. मी NIRNAY आहे—कधीही काहीही अडचण आली, अपघात, फोन हरवला किंवा बँक फ्रॉड झाला तर मी सोबत आहे. काही मदत हवी का?",
                    "bn": "আমি একদম ভালো আছি, জিজ্ঞাসা করার জন্য ধন্যবাদ! সব ঠিক আছে তো? যেকোনো সমস্যায় আমাকে নির্দ্বিধায় বলুন।",
                    "ta": "நான் நலமாக இருக்கிறேன், கேட்டதற்கு நன்றி! எல்லாம் நலமா? எந்த அவசர உதவியும் தேவைப்பட்டால் தயங்காமல் சொல்லுங்கள்."
                },
                "who_are_you": {
                    "en": "I'm NIRNAY — a calm voice guide built to help people in India take the right first step during road accidents, phone theft, or bank/UPI fraud.",
                    "hi": "मैं NIRNAY हूँ — एक शांत आवाज़ सहायक, जो सड़क दुर्घटना, फोन चोरी या बैंक/UPI धोखाधड़ी के समय सही पहला कदम उठाने में मदद करता है।",
                    "hinglish": "Main NIRNAY hoon — aapka calm saathi. Road accident, phone chori ya UPI fraud jaise panic moments me main step-by-step sahi rasta batata hoon.",
                    "mr": "मी NIRNAY आहे — तुमचा शांत मदतनीस. रस्ता अपघात, फोन चोरी किंवा बँक/UPI फसवणूक झाली तर गोंधळून न जाता पहिले अचूक पाऊल काय उचलावे हे मी सांगतो.",
                    "bn": "আমি NIRNAY — আপনার শান্ত পথপ্রদর্শক। দুর্ঘটনা, ফোন চুরি বা ব্যাংক জালিয়াতির সময় সঠিক পদক্ষেপ নিতে আমি সাহায্য করি।",
                    "ta": "நான் NIRNAY — சாலை விபத்து, போன் திருட்டு அல்லது வங்கி மோசடியின் போது பதற்றமின்றி சரியான முதல் படியை எடுக்க உதவும் வழிகாட்டி."
                },
                "thanks": {
                    "en": "You're always welcome! Stay safe, and just tap the mic anytime you need clarity or help.",
                    "hi": "आपका हमेशा स्वागत है! सुरक्षित रहें, और जब भी किसी मदद की जरूरत हो बस माइक दबाकर बोलें।",
                    "hinglish": "Are koi baat nahi yaar, hamesha welcome! Apna dhyaan rakhna, aur kabhi bhi help chahiye toh bas bol dena.",
                    "mr": "अरे काही हरकत नाही, नेहमीच स्वागत आहे! काळजी घे आणि कधीही मदत लागली तर फक्त माइक दाबून सांग.",
                    "bn": "স্বাগতম! নিরাপদে থাকুন, আর যেকোনো প্রয়োজনে আমাকে বলুন।",
                    "ta": "நல்வரவு! பாதுகாப்பாக இருங்கள், எப்போது உதவி தேவைப்பட்டாலும் என்னிடம் பேசுங்கள்."
                },
                "banter": {
                    "en": "Hey there! I'm NIRNAY, listening calmly. Everything good? Whenever you face an unexpected situation — accident, lost phone, or UPI fraud — just tell me.",
                    "hi": "नमस्ते! मैं NIRNAY हूँ और आराम से सुन रहा हूँ। सब ठीक है? अगर कभी कोई मुसीबत या उलझन हो, तो बस बोल दीजिए।",
                    "hinglish": "Namaste! Main NIRNAY hoon, bilkul ready aur sun raha hoon. Sab badhiya? Koi bhi scene ya emergency ho toh bas bol do, saath milke solve karenge.",
                    "mr": "नमस्कार! मी NIRNAY आहे आणि शांतपणे ऐकत आहे. सगळं ठीक आहे ना? काहीही अडचण किंवा गोंधळ झाला तर नक्की सांग, आपण मिळून मार्ग काढू.",
                    "bn": "নমস্কার! আমি NIRNAY, মনোযোগ দিয়ে শুনছি। সব ঠিক আছে? কোনো সমস্যা হলেই আমাকে বলুন।",
                    "ta": "வணக்கம்! நான் NIRNAY, கவனமாக கேட்கிறேன். எல்லாம் நலமா? எந்த பிரச்சனை என்றாலும் சொல்லுங்கள்."
                }
            }

            msg = casual_responses[casual_kind]
            spoken = cls._pick_spoken_text(active_lang, msg)

            titles = {
                "en": "Always here to listen",
                "hi": "हमेशा सुनने के लिए तैयार",
                "hinglish": "Hamesha aapke saath",
                "mr": "नेहमी तुमच्या सोबत",
                "bn": "সবসময় আপনার পাশে",
                "ta": "எப்போதும் உங்களுடன்"
            }

            comfort_step = PlaybookStep(
                step_number=1,
                title=titles["en"],
                title_hi=titles["hi"],
                title_hinglish=titles["hinglish"],
                title_mr=titles["mr"],
                title_bn=titles["bn"],
                title_ta=titles["ta"],
                instruction=msg["en"],
                instruction_hi=msg["hi"],
                instruction_hinglish=msg["hinglish"],
                instruction_mr=msg["mr"],
                instruction_bn=msg["bn"],
                instruction_ta=msg["ta"],
                safety_warning=None,
                source_info="NIRNAY — Calm Voice Companion",
                stuck_alternative="Tap mic to keep talking, or pick an option below.",
                stuck_alternative_hi="बात जारी रखने के लिए माइक दबाएं, या नीचे से चुनें।",
                stuck_alternative_hinglish="Baat karne ke liye mic dabayein, ya neeche se option chunein.",
                stuck_alternative_mr="बोलण्यासाठी माइक दाबा किंवा खालीलपैकी एक पर्याय निवडा.",
                stuck_alternative_bn="কথা বলতে মাইক চাপুন বা নিচের একটি বিকল্প বেছে নিন।",
                stuck_alternative_ta="பேச மைக்கை அழுத்தவும் அல்லது கீழே உள்ளதைத் தேர்ந்தெடுக்கவும்."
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
                incident_type=incident_type,
                urgency=UrgencyLevel.NORMAL,
                detected_language=detected_lang,
                confirmed_facts=confirmed_facts,
                uncertain_facts=uncertain_facts,
                question=None,
                next_action=None,
                clarification_needed=False,
                clarification_options=[],
                clarification_options_localized={},
                source_references=[],
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=1,
                current_step_data=comfort_step,
                playbook_steps=[comfort_step],
                timeline_events=timeline,
                photos=[]
            )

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

            return GuidanceResponse(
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
                uncertain_facts={"traffic_safety": "Away from active traffic", "location": "Exact location / landmark"},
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
                requires_confirmation=False,
                requires_emergency_escalation=True,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )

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

            spoken = cls._pick_spoken_text(active_lang, msg)

            return GuidanceResponse(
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

            return GuidanceResponse(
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
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )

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

            return GuidanceResponse(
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
                requires_confirmation=False,
                requires_emergency_escalation=(incident_type == IncidentType.MEDICAL_EMERGENCY),
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )

        # ==============================================================
        # 4. UNKNOWN / UNCLEAR GENERAL PATH (Smart options, zero panic!)
        # ==============================================================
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

            return GuidanceResponse(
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
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=len(playbook_steps),
                current_step_data=first_step,
                playbook_steps=playbook_steps,
                timeline_events=timeline,
                photos=[]
            )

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

        # Update facts
        state.confirmed_facts["clarification_answer"] = clean_answer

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

        return GuidanceResponse(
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

            return GuidanceResponse(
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
                requires_confirmation=False,
                requires_emergency_escalation=(state.incident_type in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY)),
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
        state.confirmed_facts[f"detail_step_{state.current_step}_{uuid.uuid4().hex[:8]}"] = clean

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

        return GuidanceResponse(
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
            requires_confirmation=False,
            requires_emergency_escalation=(state.incident_type in (IncidentType.ROAD_ACCIDENT, IncidentType.MEDICAL_EMERGENCY)),
            current_step=state.current_step,
            total_steps=len(playbook_steps),
            current_step_data=current_step_obj,
            completed_steps=state.completed_steps,
            playbook_steps=playbook_steps,
            timeline_events=state.timeline_events,
            photos=state.photos
        )
