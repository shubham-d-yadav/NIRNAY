import re
import unicodedata
from typing import Any, Dict, Optional, Tuple

from app.schemas.incident import (
    EmotionalTone,
    SpeechContextAnalysis,
    TemporalState,
    UrgencyLevel,
)


class ContextUnderstandingService:
    """
    Multilingual contextual understanding engine for NIRNAY.
    Performs transcript validation, language detection, temporal tense analysis
    (live vs past vs resolved vs hypothetical), emotional tone separation,
    entity extraction, ambiguity/contradiction detection, and uncertainty flagging.
    """

    @classmethod
    def normalize_text(cls, text: str) -> str:
        """
        Normalizes Unicode Devanagari nukta sequences (e.g. फ़ -> फ, ज़ -> ज)
        and folds whitespace for consistent Indian multilingual matching.
        """
        nfd = unicodedata.normalize("NFD", text or "")
        without_nukta = nfd.replace("\u093c", "")
        nfc = unicodedata.normalize("NFC", without_nukta)
        collapsed = re.sub(r"\s+", " ", nfc).strip()
        return collapsed.lower()

    @classmethod
    def detect_language(cls, text: str) -> str:
        norm = cls.normalize_text(text)

        if any("\u0980" <= c <= "\u09FF" for c in text):
            return "bn-IN"
        if any("\u0B80" <= c <= "\u0BFF" for c in text):
            return "ta-IN"
        if any("\u0A80" <= c <= "\u0AFF" for c in text):
            return "gu-IN"

        has_devanagari = any("\u0900" <= c <= "\u097F" for c in text)
        if has_devanagari:
            marathi_tokens = [
                "आहे", "नाही", "झाले", "हरवला", "गेले", "माझे", "तुम्ही", "कापले",
                "अडकला", "पाहिजे", "मदत", "सांगा", "होते", "माझा", "काय", "कसे", "मला", "रे"
            ]
            if any(w in text for w in marathi_tokens):
                return "mr-IN"
            return "hi-IN"

        hinglish_markers = [
            "mera", "mere", "meri", "bhai", "yaar", "kaise", "kaisa", "kya", "hua",
            "ho gaya", "gaya", "gayi", "kat", "paise", "paisa", "nahi", "haan",
            "kuch", "samajh", "madad", "batao", "batayein", "chori", "khoya",
            "bhool", "bhul", "kal", "abhi", "theek", "thik", "ghar", "tha", "thi",
            "khush", "mazaak", "mazak", "bekar", "bekaar", "thak", "pareshan",
            "aaj", "mujhe", "hum", "aap", "tum", "sirf", "bas", "bahut", "mil gayi",
            "mil gaya", "kaam", "dost"
        ]
        words = set(re.findall(r"[a-zA-Z]+", norm))
        if any(
            (m in words if " " not in m else m in norm)
            for m in hinglish_markers
        ):
            return "hinglish"

        return "en-IN"

    @classmethod
    def validate_transcript(cls, text: str) -> Tuple[bool, Optional[str], Dict[str, str]]:
        """
        Checks transcript sanity before acting on it.
        Detects empty/noise/garbage transcripts, fragmented unclear speech markers,
        conflicting numbers/amounts, and self-contradictions.
        """
        raw = (text or "").strip()
        norm = cls.normalize_text(raw)
        uncertain: Dict[str, str] = {}

        if not raw or len(raw) < 2:
            return False, "empty_or_too_short", {"transcript": "Speech was too short to understand"}

        # Pure punctuation, symbols, filler noises, or keyboard mashing
        alpha_tokens = re.findall(r"[a-zA-Z\u0900-\u097F\u0980-\u09FF\u0A80-\u0AFF\u0B80-\u0BFF]+", raw)
        filler_noise = {"um", "umm", "uh", "uhh", "hmm", "hmmm", "ah", "aaa", "shh", "xyz", "asdf", "test", "testing"}
        if not alpha_tokens or (len(alpha_tokens) <= 2 and all(t.lower() in filler_noise for t in alpha_tokens)):
            return False, "empty_or_noise", {"transcript": "Only background noise or filler words detected"}

        # Detect repeated single character or keyboard spam (e.g. "aaaaa", "kjhdfkjhdf")
        if len(alpha_tokens) == 1 and len(alpha_tokens[0]) >= 5:
            tok = alpha_tokens[0].lower()
            if len(set(tok)) <= 2:
                return False, "empty_or_noise", {"transcript": "Unrecognized vocal sound"}
            if tok.isascii() and not re.search(r"[aeiou]", tok):
                return False, "empty_or_noise", {"transcript": "Unclear consonant string"}

        # Speech cutoff / explicit ASR uncertainty markers
        if any(m in norm for m in ["[unclear]", "[inaudible]", "???", "samajh nahi aaya", "cut ho gaya", "awaaz kat"]):
            uncertain["speech_clarity"] = "Some part of the speech sounded cut off or unclear"

        # Detect cut-off trailing ellipses / incomplete sentences like "mera phone..." or "paise..."
        if raw.endswith("...") and len(alpha_tokens) <= 4:
            uncertain["incomplete_sentence"] = raw

        # Conflicting or ambiguous financial amounts (e.g., "5000 ya 15000", "5 ya 50 hazaar", "5000 or 15000")
        ambiguous_amt_match = re.search(
            r"(\d+(?:,\d+)*)\s*(?:ya|or|toh|nahi|maybe|shayad|/|-)\s*(\d+(?:,\d+)*)\s*(?:hazaar|hazar|k|lakh|rs|rupaye|rupees)?",
            norm,
        )
        if ambiguous_amt_match:
            a1, a2 = ambiguous_amt_match.group(1), ambiguous_amt_match.group(2)
            if a1 != a2:
                uncertain["amount"] = f"Ambiguous amount mentioned ({a1} vs {a2})  -  needs confirmation"

        # Explicit user uncertainty phrases around numbers/dates/places
        if any(p in norm for p in ["shayad", "maybe", "approx", "lagbhag", "confirm nahi", "yaad nahi", "pata nahi kitne", "5 ya", "10 ya", "kuch hazaar"]):
            if any(k in norm for k in ["paise", "rupaye", "hazaar", "hazar", "amount", "₹", "rs"]):
                uncertain.setdefault("amount", "User expressed uncertainty about the exact amount")
            elif any(k in norm for k in ["jagah", "location", "road", "place", "kahan"]):
                uncertain.setdefault("location", "Exact location was uncertain in speech")
            elif any(k in norm for k in ["kab", "time", "baje", "date", "kal", "parso"]):
                uncertain.setdefault("timing", "Timing/date sounded approximate or uncertain")

        # Self-contradiction in the same statement (e.g. "phone chori ho gaya... actually ghar par mil gaya")
        contradiction_pairs = [
            (["chori", "lost", "khoya", "gum"], ["mil gaya", "found", "ghar mein", "ghar par", "pocket mein", "jeeb mein", "yahi hai", "paas hi"]),
            (["accident", "injured", "chot"], ["theek hai", "thik hai", "theek hoon", "mazaak", "kuch nahi hua", "safe"]),
            (["paise kat", "fraud", "chori"], ["mazaak", "wapas aa gaye", "refund ho gaya", "glti se"]),
        ]
        has_contradiction = False
        for pos_group, neg_group in contradiction_pairs:
            if any(p in norm for p in pos_group) and any(n in norm for n in neg_group):
                if any(marker in norm for marker in ["actually", "wait", "nahi", "sorry", "arrey", "arey", "ab ", "lekin", "par ", "but ", "toh ", "mazaak", "haha"]):
                    has_contradiction = True
                    uncertain["contradiction"] = "Statement contains conflicting details (situation may already be resolved)"
                    break

        if has_contradiction:
            return True, "contradiction", uncertain
        if "speech_clarity" in uncertain or "incomplete_sentence" in uncertain:
            return True, "fragmented", uncertain
        if uncertain:
            return True, "ambiguous_entities", uncertain

        return True, None, {}

    @classmethod
    def analyze_temporal_state(cls, text: str) -> TemporalState:
        """Distinguishes past/resolved incidents & hypothetical questions from live incidents."""
        norm = cls.normalize_text(text)

        resolved_markers = [
            "ab woh theek hai", "ab wo theek hai", "ab theek hai", "ab theek hoon",
            "main theek hoon", "mein theek hoon", "sab theek hai", "koi dikkat nahi",
            "ab sab theek", "he is fine now", "she is fine now", "they are fine",
            "now fine", "all good now", "mil gaya", "mil gayi", "ghar mein hi tha",
            "ghar par hi tha", "pocket mein tha", "sort ho gaya", "solve ho gaya",
            "bach gaye", "wapas mil gaya", "wapas aa gaya", "ab koi dikkat nahi",
            "kuch nahi hua", "toota nahi", "tooti nahi", "chal raha hai",
            "अब ठीक है", "अब वह ठीक है", "मैं ठीक हूँ", "सब ठीक है", "मिल गया",
            "घर में ही था", "बच गए", "कुछ नहीं हुआ", "टूटा नहीं", "सब बढ़िया",
        ]
        past_markers = [
            "kal ", "pichle hafte", "pichle mahine", "last week", "last month",
            "yesterday", "do din pehle", "ek hafte pehle", "bahut pehle", "pehle hua tha",
            "ho gaya tha", "ho gayi thi", "hua tha", "hui thi", "gaya tha", "gayi thi",
            "tha ab", "thi ab", "had an accident", "happened yesterday", "happened last",
            "कल ", "हुआ था", "हो गया था", "पिछले हफ्ते", "पहले हुआ",
        ]
        # Avoid falsely tagging "abhi 5 minute pehle" / "just now" as distant past
        immediate_markers = [
            "abhi", "just now", "right now", "turant", "5 min", "10 min", "minute pehle",
            "minutes ago", "अभी", "तुरंत", "मिनट पहले",
        ]
        # Prioritize explicit past narrative ("kal ... ho gaya tha") BEFORE generic resolved check
        if any(m in norm or m in text for m in past_markers) and not any(im in norm or im in text for im in immediate_markers):
            return TemporalState.PAST_EVENT

        if any(m in norm or m in text for m in resolved_markers):
            return TemporalState.RESOLVED

        hypothetical_markers = [
            "agar kabhi", "agar kisi ka", "what if", "suppose", "maano agar",
            "in case", "kya hota hai jab", "kya karna chahiye agar",
            "अगर कभी", "क्या करना चाहिए अगर",
        ]
        if any(m in norm or m in text for m in hypothetical_markers):
            return TemporalState.HYPOTHETICAL

        if any(im in norm or im in text for im in immediate_markers):
            return TemporalState.HAPPENING_NOW

        return TemporalState.GENERAL

    @classmethod
    def detect_emotional_tone(cls, text: str) -> EmotionalTone:
        norm = cls.normalize_text(text)

        if any(k in norm for k in [
            "haha", "hehe", "lol", "lmao", "rofl", "mazaak", "mazak", "joking", "just kidding", "jk", "hahaha"
        ]):
            return EmotionalTone.PLAYFUL

        if any(k in norm or k in text for k in [
            "job mil gayi", "selected", "pass ho gaya", "pass ho gayi", "promotion",
            "good news", "khush", "bahut khushi", "celebrate", "congrat", "jeeta", "जीत",
            "नौकरी मिल", "खुशखबरी", "बधाई", "passed my exam", "got the job",
        ]):
            return EmotionalTone.HAPPY

        if any(k in norm or k in text for k in [
            "bekaar din", "bekar din", "bahut bekaar", "bahut bekar", "worst day", "terrible day",
            "thak gaya", "thak gayi", "pareshan hoon", "bahut pareshan", "frustrated", "fed up", "mood off",
            "dimag kharab", "dimaag kharab", "udaas", "sad feel", "mann nahi", "tired of",
            "bura lag raha", "akela lag raha", "akeli lag rahi", "mann bhaari", "man bhaari", "rona aa",
            "neend nahi", "exam ki tension", "padhai ki tension", "job ki tension", "paise ki dikkat",
            "झगड़ा हो", "jhagda ho", "stress hai", "stressed", "overwhelmed",
            "थक गया", "थक गई", "बेकार दिन", "उदास", "परेशान हूँ", "बहुत परेशान", "मूड ऑफ",
            "बुरा लग रहा", "अकेला लग रहा", "अकेली लग रही", "मन भारी", "रोना आ", "नींद नहीं",
        ]):
            return EmotionalTone.FRUSTRATED if any(f in norm or f in text for f in ["bekaar", "bekar", "frustrated", "dimag", "dimaag", "worst", "fed up", "jhagda", "बेकार", "परेशान", "झगड़ा"]) else EmotionalTone.SAD

        if any(k in norm or k in text for k in [
            "panic", "ghabra", "dar lag", "please help", "jaldi", "turant", "bachao",
            "blood", "bleeding", "injured", "behosh", "unconscious", "dard ho", "chot lag",
            "खून", "घायल", "बचाओ", "दर्द हो", "चोट लग",
        ]):
            return EmotionalTone.DISTRESSED

        # Only treat fall as DISTRESSED when it isn't obviously an object like "phone/glass gir gaya"
        if any(k in norm or k in text for k in ["गिर गया", "गिर गई", "gir gaya", "gir gayi", "phisal", "slipped", "fell down"]):
            object_words = ("phone", "mobile", "iphone", "glass", "cup", "plate", "laptop", "watch", "chashma", "bottle", "फोन", "मोबाइल", "गिलास", "चश्मा", "लैपटॉप")
            if not any(o in norm or o in text for o in object_words):
                return EmotionalTone.DISTRESSED

        if any(k in norm or k in text for k in [
            "tension", "samajh nahi", "confused", "scared", "worried", "dar hai", "chinta",
            "dar lag raha", "ghabrahat", "nervous", "डर लग रहा", "चिंता", "टेंशन", "समझ नहीं आ रहा",
        ]):
            return EmotionalTone.ANXIOUS

        return EmotionalTone.NEUTRAL

    @classmethod
    def extract_context_facets(cls, text: str, temporal: TemporalState, tone: EmotionalTone) -> Dict[str, str]:
        """Extracts who, when, why/cause, and emotion sentiment cleanly for context-aware replies."""
        norm = cls.normalize_text(text)
        object_words = ("phone", "mobile", "iphone", "glass", "cup", "plate", "laptop", "watch", "chashma", "bottle", "फोन", "मोबाइल", "गिलास", "चश्मा", "लैपटॉप")
        who = "self"
        if any(o in norm or o in text for o in object_words) and any(k in norm or k in text for k in ["gir", "गिर", "toot", "टूट"]):
            who = "object"
        elif any(w in norm or w in text for w in ["dost", "friend", "bhai", "behen", "sister", "maa", "mother", "papa", "father", "kisi ", "someone", "दोस्त", "भाई", "बहन", "माँ", "पापा"]):
            who = "other_or_family"

        when = temporal.value
        why_or_situation = "general_expression"
        if who == "object" and any(k in norm or k in text for k in ["gir", "गिर"]):
            why_or_situation = "object_dropped"
        elif any(k in norm or k in text for k in ["gir gaya", "gir gayi", "phisal", "slipped", "fell down", "chakkar", "गिर गया", "गिर गई", "फिसल", "चक्कर"]):
            why_or_situation = "fall_or_dizzy"
        elif any(k in norm or k in text for k in ["accident", "takkar", "अपघात", "दुर्घटना", "bleeding", "खून"]):
            why_or_situation = "accident_or_bleeding"
        elif any(k in norm or k in text for k in ["fraud", "scam", "upi", "paise", "पैसे", "फ्रॉड"]):
            why_or_situation = "financial_incident"
        elif any(k in norm or k in text for k in ["phone", "mobile", "chori", "फोन", "मोबाइल", "चोरी"]):
            why_or_situation = "phone_loss"
        elif tone in (EmotionalTone.SAD, EmotionalTone.FRUSTRATED, EmotionalTone.ANXIOUS):
            why_or_situation = "emotional_distress"
        elif tone in (EmotionalTone.HAPPY, EmotionalTone.PLAYFUL):
            why_or_situation = "positive_or_playful"

        return {
            "who": who,
            "when": when,
            "situation": why_or_situation,
            "emotion": tone.value,
        }

    @classmethod
    def extract_entities(cls, text: str, uncertain_segments: Dict[str, str]) -> Dict[str, Any]:
        """Extracts explicitly stated facts without guessing or inventing missing fields."""
        norm = cls.normalize_text(text)
        entities: Dict[str, Any] = {}

        # Extract currency ONLY if unambiguous
        if "amount" not in uncertain_segments:
            amt_patterns = [
                r"(?:₹|rs\.?|inr)\s*([\d,]+)",
                r"([\d,]+)\s*(?:rupaye|rupees|रुपये)",
                r"(\d+)\s*(?:hazaar|hazar|हजार)\b",
                r"(\d+)\s*(?:lakh|लाख)\b",
            ]
            found_amounts = []
            for pat in amt_patterns:
                for m in re.finditer(pat, norm):
                    found_amounts.append(m.group(0).strip())
            if len(found_amounts) == 1:
                entities["amount_mentioned"] = found_amounts[0]
            elif len(found_amounts) > 1:
                uncertain_segments["amount"] = f"Multiple amounts detected ({', '.join(found_amounts)})  -  please confirm exact amount"

        # Payment channels
        channels = [ch for ch in ["upi", "gpay", "phonepe", "paytm", "debit card", "credit card", "net banking", "atm"] if ch in norm]
        if channels:
            entities["payment_channel"] = ", ".join(c.upper() if c in ("upi", "atm") else c.title() for c in channels)

        # Device / relationship / timing context
        if any(w in norm for w in ["dost", "friend", "bhai", "sister", "behen", "maa", "mother", "papa", "father"]):
            entities["person_involved"] = "Friend or family member mentioned"
        if "abhi" in norm or "just now" in norm or "turant" in norm:
            entities["timing"] = "Just now"
        elif "kal " in norm or "yesterday" in norm:
            entities["timing"] = "Yesterday / Past event"

        return entities

    @classmethod
    def analyze(cls, text: str) -> SpeechContextAnalysis:
        clean = (text or "").strip()
        norm = cls.normalize_text(clean)
        detected_lang = cls.detect_language(clean)
        is_valid, issue, uncertain = cls.validate_transcript(clean)
        temporal = cls.analyze_temporal_state(clean)
        tone = cls.detect_emotional_tone(clean)
        entities = cls.extract_entities(clean, uncertain)
        facets = cls.extract_context_facets(clean, temporal, tone)

        return SpeechContextAnalysis(
            original_transcript=clean,
            normalized_transcript=norm,
            transcript_valid=is_valid,
            transcript_issue=issue,
            detected_language=detected_lang,
            emotional_tone=tone,
            urgency_level=UrgencyLevel.NORMAL,
            temporal_state=temporal,
            extracted_entities=entities,
            context_facets=facets,
            uncertain_segments=uncertain,
        )
