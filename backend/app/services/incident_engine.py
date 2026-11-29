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
    - Auto Language & Script Detection (Devanagari Hindi/Marathi, Bengali, Tamil, Hinglish, English)
    - Clarification & Triage Question Generation before locked guidance
    - One Step at a Time Guidance with Safety Callouts & Stuck Alternates
    - Live Timeline Logging with Time-stamped Actions
    """

    @classmethod
    def detect_language(cls, text: str) -> str:
        clean = text.strip()
        lower = clean.lower()

        # Check Bengali script
        if re.search(r"[\u0980-\u09FF]", clean):
            return "bn-IN"

        # Check Tamil script
        if re.search(r"[\u0B80-\u0BFF]", clean):
            return "ta-IN"

        # Check Devanagari script (Marathi vs Hindi)
        if re.search(r"[\u0900-\u097F]", clean):
            marathi_devanagari = ["आहे", "काय", "हरवला", "झाला", "झाली", "मदत", "अपघात", "माझा", "माझी", "पैसे", "गेले", "नाही", "होते", "करा", "करू"]
            if any(w in clean for w in marathi_devanagari):
                return "mr-IN"
            return "hi-IN"

        # Check Romanized Marathi
        marathi_roman = ["aahe", "kay", "haravla", "jhala", "jhali", "madat", "apghat", "maza", "mazi", "chorila", "fasavnuk"]
        if any(re.search(rf"\b{re.escape(w)}\b", lower) for w in marathi_roman):
            return "mr-IN"

        # Check Hinglish keywords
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
            "khiti", "vibaththu", "casualty", "अपघात", "दुर्घटना", "घायल", "चोट", "विபத்து",
            "गाडी अपघात", "रस्ता अपघात", "धडक"
        ]
        if any(w in lower or w in clean for w in accident_kws):
            return IncidentType.ROAD_ACCIDENT

        # 2. Lost / Stolen Phone Keywords
        phone_indicators = [
            "phone", "mobile", "handset", "device", "sim", "फोन", "मोबाईल", "போன்", "கைபேசி"
        ]
        loss_indicators = [
            "missing", "lost", "stolen", "chori", "kho gaya", "gir gaya", "haravla",
            "tholaithuvittathu", "हरवला", "चोरी", "खो गया", "தொலைந்து", "காணவில்லை",
            "चोरीला गेला", "नाही सापडत"
        ]

        has_phone = any(w in lower or w in clean for w in phone_indicators)
        has_loss = any(w in lower or w in clean for w in loss_indicators)

        if has_phone and has_loss:
            return IncidentType.LOST_PHONE

        if any(w in lower or w in clean for w in ["haravla", "tholaithuvittathu", "हरवला", "फोन हरवला", "போன் தொலைந்து", "मोबाईल हरवला", "चोरीला गेला"]):
            return IncidentType.LOST_PHONE

        # 3. Financial Fraud Keywords
        fraud_kws = [
            "paise", "money", "deduct", "kete", "cut", "kat gaye", "taka",
            "transaction", "unauthorized", "scam", "fraud",
            "debit", "withdrawal", "khate se", "paise nikal",
            "पैसे", "खाते", "रुपये", "फ्रॉड", "टाका", "काटा", "পয়সা",
            "पैसे कापले", "पैसे गेले", "फसवणूक", "अनधिकृत"
        ]
        if any(w in lower or w in clean for w in fraud_kws):
            return IncidentType.FINANCIAL_FRAUD

        if ("account" in lower or "bank" in lower or "बँक" in clean or "खाते" in clean) and not has_phone:
            return IncidentType.FINANCIAL_FRAUD

        if has_phone:
            return IncidentType.LOST_PHONE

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
        urgency = SafetyEngine.assess_urgency(clean_text, is_accident=(incident_type == IncidentType.ROAD_ACCIDENT))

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
        # 4. UNKNOWN / UNCLEAR GENERAL PATH (Never 0 steps!)
        # ==============================================================
        else:
            msg = {
                "en": "I am right here with you. Tell me what happened so we can take immediate action.",
                "hi": "घबराइए मत, मैं आपके साथ हूँ। मुझे बताइए क्या हुआ है ताकि हम तुरंत सही कदम उठा सकें।",
                "hinglish": "Ghabraiye mat, main aapke saath hoon. Mujhe bataiye kya hua hai taaki hum turant sahi kadam utha sakein.",
                "mr": "काळजी करू नका, मी सोबत आहे. नक्की काय अडचण आली आहे ते सांगा, जेणेकरून आपण योग्य पाऊल उचलू शकू.",
                "bn": "ভয় পাবেন না, আমি আপনার পাশে আছি। কী হয়েছে বলুন যাতে আমরা দ্রুত ব্যবস্থা নিতে পারি।",
                "ta": "பயப்பட வேண்டாம், நான் உங்களுடன் இருக்கிறேன். என்ன நடந்தது என்று கூறுங்கள், உடனே நடவடிக்கை எடுப்போம்."
            }
            qst = {
                "en": "What type of emergency or situation are you facing?",
                "hi": "आपको किस प्रकार की आपातकालीन समस्या का सामना करना पड़ रहा है?",
                "hinglish": "Aapko kis prakaar ki emergency ya samasya aayi hai?",
                "mr": "तुम्हाला नेमकी कोणत्या प्रकारची अडचण किंवा आणीबाणी आली आहे?",
                "bn": "আপনি কোন ধরনের জরুরি পরিস্থিতির সম্মুখীন হচ্ছেন?",
                "ta": "நீங்கள் எந்த வகையான அவசர நிலையை எதிர்கொள்கிறீர்கள்?"
            }
            nxt = {
                "en": "Tap and speak or select an incident type below.",
                "hi": "माइक दबाकर बोलें या नीचे दिए गए विकल्पों में से चुनें।",
                "hinglish": "Mic dabakar bolein ya neeche diye options me se chunein.",
                "mr": "माइक दाबून बोला किंवा खालील पर्यायांपैकी एक निवडा.",
                "bn": "মাইক চেপে কথা বলুন বা নিচের বিকল্প থেকে বেছে নিন।",
                "ta": "மைக் அழுத்தி பேசவும் அல்லது கீழே உள்ளவற்றை தேர்ந்தெடுக்கவும்."
            }

            options_en = ["Road Accident", "Lost or Stolen Phone", "Bank / UPI Fraud", "Civic / Other Emergency"]
            options_loc = {
                "mr": ["रस्ता अपघात", "फोन चोरी किंवा गहाळ", "बँक किंवा UPI फ्रॉड", "इतर आणीबाणी"],
                "hi": ["सड़क दुर्घटना", "फोन चोरी या गुम", "बैंक या UPI फ्रॉड", "अन्य आपातकाल"],
                "hinglish": ["Road Accident", "Phone Chori ya Gum", "Bank ya UPI Fraud", "Kuchh Aur Emergency"],
                "bn": ["সড়ক দুর্ঘটনা", "ফোন চুরি বা হারানো", "ব্যাংক বা UPI জালিয়াতি", "অন্যান্য জরুরি"],
                "ta": ["சாலை விபத்து", "போன் திருடு", "வங்கி மோசடி", "பிற அவசர உதவி"]
            }

            spoken = cls._pick_spoken_text(active_lang, msg)

            default_step = PlaybookStep(
                step_number=1,
                title="Identify Your Emergency",
                title_hi="समस्या स्पष्ट करें",
                title_hinglish="Problem Clear Karein",
                title_mr="परिस्थिती स्पष्ट करा",
                title_bn="পরিস্থিতি স্পষ্ট করুন",
                title_ta="நிலையை தெளிவுபடுத்தவும்",
                instruction=msg["en"],
                instruction_hi=msg["hi"],
                instruction_hinglish=msg["hinglish"],
                instruction_mr=msg["mr"],
                instruction_bn=msg["bn"],
                instruction_ta=msg["ta"],
                safety_warning="Take a deep breath. We will guide you step by step.",
                safety_warning_hi="घबराएं नहीं। हम आपको चरणबद्ध मार्गदर्शन देंगे।",
                safety_warning_hinglish="Ghabraiye mat. Hum aapko step-by-step guide karenge.",
                safety_warning_mr="काळजी करू नका. आम्ही तुम्हाला टप्प्याटप्प्याने मार्गदर्शन करू.",
                safety_warning_bn="ভয় পাবেন না। আমরা আপনাকে ধাপে ধাপে সাহায্য করব।",
                safety_warning_ta="பயப்பட வேண்டாம். நாங்கள் படிப்படியாக வழிகாட்டுவோம்.",
                source_info="Source: NIRNAY AI Triage Protocol",
                stuck_alternative="Tap one of the four categories on the screen.",
                stuck_alternative_hi="स्क्रीन पर दिए गए चार विकल्पों में से एक चुनें।",
                stuck_alternative_hinglish="Screen par diye gaye chaar options me se ek chunein.",
                stuck_alternative_mr="स्क्रीनवरील चार पर्यायांपैकी एक निवडा.",
                stuck_alternative_bn="পর্দার চারটি বিকল্পের একটি বেছে নিন।",
                stuck_alternative_ta="திரையில் உள்ள நான்கு விருப்பங்களில் ஒன்றைத் தேர்ந்தெடுக்கவும்."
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
                source_references=[],
                requires_confirmation=False,
                requires_emergency_escalation=False,
                current_step=1,
                total_steps=3,
                current_step_data=default_step,
                playbook_steps=[default_step],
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
        time_now = cls.get_time_string()

        # Update facts
        state.confirmed_facts["clarification_answer"] = clean_answer

        # If incident was UNKNOWN, or user specified a type, update it
        if resolved_type:
            try:
                state.incident_type = IncidentType(resolved_type)
            except ValueError:
                pass
        elif state.incident_type == IncidentType.UNKNOWN:
            detected = cls.classify_incident(clean_answer)
            if detected != IncidentType.UNKNOWN:
                state.incident_type = detected

        playbook = get_playbook(state.incident_type)
        playbook_steps = playbook.ordered_steps if playbook else []
        sources = playbook.sources if playbook else []
        first_step = playbook_steps[0] if playbook_steps else None

        state.timeline_events.append(
            TimelineEvent(
                timestamp_formatted=time_now,
                description=f"You clarified: '{clean_answer[:40]}'",
                description_hi=f"आपने स्पष्ट किया: '{clean_answer[:40]}'",
                step_number=1
            )
        )

        active_lang = state.preferred_language or state.detected_language

        msg = {
            "en": first_step.instruction if first_step else "Proceed with recommended guidance.",
            "hi": first_step.instruction_hi if first_step else "अनुशंसित मार्गदर्शन के साथ आगे बढ़ें।",
            "hinglish": first_step.instruction_hinglish if first_step else "Next step follow karein.",
            "mr": first_step.instruction_mr if first_step and first_step.instruction_mr else (first_step.instruction_hi if first_step else ""),
            "bn": first_step.instruction_bn if first_step and first_step.instruction_bn else (first_step.instruction_hi if first_step else ""),
            "ta": first_step.instruction_ta if first_step and first_step.instruction_ta else (first_step.instruction if first_step else "")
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
            clarification_needed=False,
            source_references=sources,
            requires_confirmation=False,
            requires_emergency_escalation=(state.incident_type == IncidentType.ROAD_ACCIDENT),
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

        active_lang = state.preferred_language or state.detected_language

        msg = {
            "en": f"Details recorded. {current_step_obj.instruction if current_step_obj else ''}",
            "hi": f"विवरण दर्ज कर लिया गया है। {current_step_obj.instruction_hi if current_step_obj else ''}",
            "hinglish": f"Details note kar liye gaye hain. {current_step_obj.instruction_hinglish if current_step_obj else ''}",
            "mr": f"तपशील नोंदवला गेला आहे. {current_step_obj.instruction_mr if current_step_obj and current_step_obj.instruction_mr else (current_step_obj.instruction_hi if current_step_obj else '')}",
            "bn": f"বিবরণ নথিভুক্ত করা হয়েছে। {current_step_obj.instruction_bn if current_step_obj and current_step_obj.instruction_bn else ''}",
            "ta": f"விவரங்கள் பதிவு செய்யப்பட்டன. {current_step_obj.instruction_ta if current_step_obj and current_step_obj.instruction_ta else ''}"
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
