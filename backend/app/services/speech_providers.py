import re
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple

import edge_tts


class TTSUnavailableError(RuntimeError):
    """Raised when server-side neural TTS cannot reach Microsoft Edge TTS."""


class SpeechRecognitionProvider(ABC):
    """Clean abstraction for speech-to-text providers (browser Web Speech / server Whisper / Sarvam)."""

    @abstractmethod
    async def transcribe(self, audio_bytes: bytes, language_hint: str = "hi-IN") -> Dict[str, Any]:
        """Returns {transcript, detected_language, confidence}."""


class TextToSpeechProvider(ABC):
    """Clean abstraction for neural Text-to-Speech providers."""

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        language_key: str = "hinglish",
        speech_style: str = "calm",
        voice_id: Optional[str] = None,
        rate_override: Optional[str] = None,
    ) -> Tuple[bytes, Dict[str, Any]]:
        """Synthesizes natural audio bytes (MP3) plus metadata."""


class VoiceSelectionRegistry:
    """
    Verified Indian neural voice profiles (evaluated via live edge-tts audio tests).
    Zero API keys required.
    """

    VOICES: Dict[str, List[Dict[str, str]]] = {
        "hinglish": [
            {
                "id": "hi-IN-SwaraNeural",
                "label": "Swara (Natural Hindi / Hinglish)",
                "gender": "Female",
                "locale": "hi-IN",
                "notes": "Calm, warm, clear Hinglish code-switching and natural Indian cadence.",
            },
            {
                "id": "hi-IN-MadhurNeural",
                "label": "Madhur (Calm Hindi / Hinglish)",
                "gender": "Male",
                "locale": "hi-IN",
                "notes": "Steady, grounded conversational male Hindi/Hinglish voice.",
            },
        ],
        "hi": [
            {
                "id": "hi-IN-SwaraNeural",
                "label": "Swara (Natural Hindi)",
                "gender": "Female",
                "locale": "hi-IN",
                "notes": "Warm, reassuring Devanagari Hindi pronunciation.",
            },
            {
                "id": "hi-IN-MadhurNeural",
                "label": "Madhur (Calm Hindi)",
                "gender": "Male",
                "locale": "hi-IN",
                "notes": "Composed male voice suitable for steady instructions.",
            },
        ],
        "en": [
            {
                "id": "en-IN-NeerjaExpressiveNeural",
                "label": "Neerja Expressive (Natural Indian English)",
                "gender": "Female",
                "locale": "en-IN",
                "notes": "Warm, expressive Indian English without robotic flatness.",
            },
            {
                "id": "en-IN-PrabhatNeural",
                "label": "Prabhat (Calm Indian English)",
                "gender": "Male",
                "locale": "en-IN",
                "notes": "Clear, steady male Indian English pronunciation.",
            },
            {
                "id": "en-IN-NeerjaNeural",
                "label": "Neerja Standard (Indian English)",
                "gender": "Female",
                "locale": "en-IN",
                "notes": "Neutral informational Indian English.",
            },
        ],
        "mr": [
            {
                "id": "mr-IN-AarohiNeural",
                "label": "Aarohi (Natural Marathi)",
                "gender": "Female",
                "locale": "mr-IN",
                "notes": "Natural conversational Marathi pronunciation.",
            },
            {
                "id": "mr-IN-ManoharNeural",
                "label": "Manohar (Calm Marathi)",
                "gender": "Male",
                "locale": "mr-IN",
                "notes": "Grounded male Marathi voice.",
            },
        ],
        "bn": [
            {
                "id": "bn-IN-TanishaaNeural",
                "label": "Tanishaa (Natural Bengali)",
                "gender": "Female",
                "locale": "bn-IN",
                "notes": "Clear, warm Indian Bengali pronunciation.",
            },
            {
                "id": "bn-IN-BashkarNeural",
                "label": "Bashkar (Calm Bengali)",
                "gender": "Male",
                "locale": "bn-IN",
                "notes": "Composed male Indian Bengali voice.",
            },
        ],
        "ta": [
            {
                "id": "ta-IN-PallaviNeural",
                "label": "Pallavi (Natural Tamil)",
                "gender": "Female",
                "locale": "ta-IN",
                "notes": "Clear, calm Tamil pronunciation.",
            },
            {
                "id": "ta-IN-ValluvarNeural",
                "label": "Valluvar (Calm Tamil)",
                "gender": "Male",
                "locale": "ta-IN",
                "notes": "Grounded male Tamil voice.",
            },
        ],
        "gu": [
            {
                "id": "gu-IN-DhwaniNeural",
                "label": "Dhwani (Natural Gujarati)",
                "gender": "Female",
                "locale": "gu-IN",
                "notes": "Warm, clear conversational Gujarati pronunciation.",
            },
            {
                "id": "gu-IN-NiranjanNeural",
                "label": "Niranjan (Calm Gujarati)",
                "gender": "Male",
                "locale": "gu-IN",
                "notes": "Steady male Gujarati voice.",
            },
        ],
    }

    STYLE_PROSODY: Dict[str, Dict[str, str]] = {
        # Keep pitch at +0Hz and avoid heavy time-stretching so neural voices stay warm and human (no metallic artifacts)
        "emergency": {"rate": "+0%", "pitch": "+0Hz"},
        "stressful": {"rate": "-2%", "pitch": "+0Hz"},
        "sad_frustrated": {"rate": "-3%", "pitch": "+0Hz"},
        "happy": {"rate": "+2%", "pitch": "+0Hz"},
        "humorous": {"rate": "+1%", "pitch": "+0Hz"},
        "informational": {"rate": "+0%", "pitch": "+0Hz"},
        "casual": {"rate": "+0%", "pitch": "+0Hz"},
        "calm": {"rate": "-1%", "pitch": "+0Hz"},
    }

    @classmethod
    def resolve_voice(cls, language_key: str, voice_id: Optional[str] = None) -> Dict[str, str]:
        key = cls.normalize_lang_key(language_key)
        options = cls.VOICES.get(key, cls.VOICES["hinglish"])
        if voice_id:
            for opt in options:
                if opt["id"] == voice_id:
                    return opt
            # Allow cross-language voice selection if explicitly requested
            for lang_opts in cls.VOICES.values():
                for opt in lang_opts:
                    if opt["id"] == voice_id:
                        return opt
        return options[0]

    @staticmethod
    def normalize_lang_key(language_key: str) -> str:
        low = (language_key or "hinglish").lower()
        if low in ("mr", "mr-in"):
            return "mr"
        if low in ("bn", "bn-in"):
            return "bn"
        if low in ("ta", "ta-in"):
            return "ta"
        if low in ("gu", "gu-in"):
            return "gu"
        if low in ("hi", "hi-in"):
            return "hi"
        if low in ("en", "en-in", "en-us"):
            return "en"
        return "hinglish"


class EdgeNeuralTTSProvider(TextToSpeechProvider):
    """
    Generates natural Indian neural MP3 speech using Microsoft Edge Neural voices via edge-tts.
    Falls back cleanly via TTSUnavailableError if the network is offline.
    """

    _HINGLISH_SPEECH_MAP: Dict[str, str] = {
        "kya": "क्या",
        "aap": "आप",
        "aapko": "आपको",
        "aapka": "आपका",
        "aapki": "आपकी",
        "aapse": "आपसे",
        "main": "मैं",
        "mein": "मैं",
        "hoon": "हूँ",
        "hu": "हूँ",
        "hai": "है",
        "hain": "हैं",
        "ho": "हो",
        "tha": "था",
        "thi": "थी",
        "the": "थे",
        "nahi": "नहीं",
        "mat": "मत",
        "haan": "हाँ",
        "ji": "जी",
        "theek": "ठीक",
        "thik": "ठीक",
        "chot": "चोट",
        "khoon": "खून",
        "dard": "दर्द",
        "beh": "बह",
        "paise": "पैसे",
        "paisa": "पैसा",
        "rupaye": "रुपये",
        "chori": "चोरी",
        "gum": "गुम",
        "khoya": "खोया",
        "madad": "मदद",
        "sahayata": "सहायता",
        "turant": "तुरंत",
        "jaldi": "जल्दी",
        "abhi": "अभी",
        "pehle": "पहले",
        "baad": "बाद",
        "samajh": "समझ",
        "samjha": "समझा",
        "bhool": "भूल",
        "dhyaan": "ध्यान",
        "rakhiye": "रखिए",
        "rakhna": "रखना",
        "baith": "बैठ",
        "jaiye": "जाइए",
        "jayein": "जाएं",
        "kariye": "करिए",
        "karein": "करें",
        "karo": "करो",
        "karna": "करना",
        "karwayein": "करवाएँ",
        "rukwayein": "रुकवाएँ",
        "dabayein": "दबाएँ",
        "batao": "बताओ",
        "batayein": "बताएं",
        "bataiye": "बताइए",
        "bata": "बता",
        "suno": "सुनो",
        "suniye": "सुनिए",
        "sun": "सुन",
        "raha": "रहा",
        "rahi": "रही",
        "rahein": "रहें",
        "saath": "साथ",
        "kuch": "कुछ",
        "baat": "बात",
        "yaar": "यार",
        "bhai": "भाई",
        "chalo": "चलो",
        "accha": "अच्छा",
        "achha": "अच्छा",
        "bahut": "बहुत",
        "bhaari": "भारी",
        "ghabra": "घबरा",
        "chinta": "चिंता",
        "lag": "लग",
        "gaya": "गया",
        "gayi": "गई",
        "gaye": "गए",
        "hua": "हुआ",
        "hui": "हुई",
        "hue": "हुए",
        "sab": "सब",
        "sabhi": "सभी",
        "badhiya": "बढ़िया",
        "ghar": "घर",
        "paani": "पानी",
        "aaram": "आराम",
        "kisi": "किसी",
        "apne": "अपने",
        "apna": "अपना",
        "apni": "अपनी",
        "jagah": "जगह",
        "door": "दूर",
        "paas": "पास",
        "aur": "और",
        "ya": "या",
        "par": "पर",
        "se": "से",
        "me": "में",
        "ko": "को",
        "ki": "की",
        "ke": "के",
        "ka": "का",
        "toh": "तो",
        "bhi": "भी",
        "hi": "ही",
        "liye": "लिए",
        "saans": "सांस",
        "gehri": "गहरी",
        "lijiye": "लीजिए",
        "dijiye": "दीजिए",
        "dekhein": "देखें",
        "chunein": "चुनें",
        "likhein": "लिखें",
        "boliye": "बोलिए",
        "zyada": "ज़्यादा",
        "halka": "हल्का",
        "halki": "हल्की",
        "ghayal": "घायल",
        "halat": "हालत",
        "khata": "खाता",
        "sukoon": "सुकून",
        "bharosa": "भरोसा",
        "suraksha": "सुरक्षा",
        "surakshit": "सुरक्षित",
        "kanooni": "कानूनी",
        "niyat": "नीयत",
        "nek": "नेक",
        "darein": "डरें",
        "sahi": "सही",
        "galat": "गलत",
        "khatra": "खतरा",
        "khabar": "खबर",
        "namaste": "नमस्ते",
        "shukriya": "शुक्रिया",
        "dhanyawad": "धन्यवाद",
        "kripya": "कृपया",
        "yahin": "यहीं",
        "agar": "अगर",
        "lekin": "लेकिन",
        "phir": "फिर",
        "taaki": "ताकि",
        "zaroor": "ज़रूर",
        "zaroori": "ज़रूरी",
        "zaroorat": "ज़रूरत",
        "behtar": "बेहतर",
        "nuksaan": "नुकसान",
        "samasya": "समस्या",
    }

    @classmethod
    def _clean_text_for_tts(cls, text: str, language_key: str = "hinglish") -> str:
        cleaned = (text or "").strip()
        is_hindi_voice = language_key in ("hi", "hinglish")
        is_devanagari_voice = language_key in ("hi", "hinglish", "mr")

        if is_devanagari_voice:
            # Convert common official URLs/domains to crisp spoken phrases before stripping URLs
            domain_spoken = {
                r"https?://(?:www\.)?cybercrime\.gov\.in\S*|cybercrime\.gov\.in": "साइबर क्राइम डॉट जी ओ वी डॉट इन",
                r"https?://(?:www\.)?(?:ceir|sancharsaathi)\.gov\.in\S*|(?:ceir|sancharsaathi)\.gov\.in": "संचार साथी पोर्टल",
                r"https?://(?:www\.)?112\.gov\.in\S*|112\.gov\.in": "112 पोर्टल",
                r"https?://(?:www\.)?morth\.gov\.in\S*|morth\.gov\.in": "सड़क परिवहन मंत्रालय पोर्टल",
                r"https?://(?:www\.)?icloud\.com/find\S*|icloud\.com/find": "आईक्लाउड डॉट कॉम स्लैश फाइंड",
                r"https?://(?:www\.)?android\.com/lock\S*|android\.com/lock": "एंड्रॉइड डॉट कॉम स्लैश लॉक",
                r"accounts\.google\.com\S*": "गूगल अकाउंट रिकवरी वेबसाइट",
                r"iforgot\.apple\.com\S*": "एप्पल रिकवरी वेबसाइट",
                r"smartthingsfind\.samsung\.com\S*": "सैमसंग फाइंड वेबसाइट",
            }
            for pat, repl in domain_spoken.items():
                cleaned = re.sub(pat, repl, cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"https?://\S+", "आधिकारिक वेबसाइट", cleaned)
        elif language_key == "gu":
            cleaned = re.sub(r"https?://\S+", "અધિકૃત વેબસાઇટ", cleaned)
        elif language_key == "bn":
            cleaned = re.sub(r"https?://\S+", "অফিশিয়াল ওয়েবসাইট", cleaned)
        elif language_key == "ta":
            cleaned = re.sub(r"https?://\S+", "அதிகாரப்பூர்வ இணையதளம்", cleaned)
        else:
            cleaned = re.sub(r"https?://\S+", "the official website", cleaned)

        cleaned = re.sub(r"[*_`#>\[\]]+", "", cleaned)
        # Replace em-dashes and separators with natural breath pauses
        cleaned = cleaned.replace(" - ", ", ").replace("·", ", ").replace(" - ", ", ")

        if is_devanagari_voice:
            cleaned = re.sub(r"\bNIRNAY\b", "निर्णय", cleaned, flags=re.IGNORECASE)
            # Crisp pronunciation for common tech/banking acronyms in Hindi/Marathi neural voices
            acronym_hi = {
                r"\bTele-MANAS\b": "टेली मानस",
                r"\bOTP\b": "ओ टी पी",
                r"\bUPI\b": "यूपीआई",
                r"\bPIN\b": "पिन",
                r"\bSIM\b": "सिम",
                r"\bSMS\b": "एस एम एस",
                r"\bFIR\b": "एफ आई आर",
                r"\bIMEI\b": "आई एम ई आई",
                r"\bUTR\b": "यू टी आर",
                r"\bAndroid\b": "एंड्रॉइड",
                r"\biPhone\b": "आईफोन",
            }
            for pat, repl in acronym_hi.items():
                cleaned = re.sub(pat, repl, cleaned, flags=re.IGNORECASE)

            if is_hindi_voice:
                # Transliterate common Roman Hinglish words so hi-IN-SwaraNeural/MadhurNeural
                # never pronounces Hindi words with English phonetics
                def _map_hinglish_word(m: re.Match) -> str:
                    word = m.group(0)
                    return cls._HINGLISH_SPEECH_MAP.get(word.lower(), word)

                cleaned = re.sub(r"\b[A-Za-z]+\b", _map_hinglish_word, cleaned)
        elif language_key == "gu":
            cleaned = re.sub(r"\bNIRNAY\b", "નિર્ણય", cleaned, flags=re.IGNORECASE)
        else:
            cleaned = re.sub(r"\bNIRNAY\b", "Nirnay", cleaned)

        # Keep helpline numbers intact & clearly spaced for breathing cadence
        cleaned = re.sub(r"\b(112|1930|14416|14454|15100)\b", r" \1 ", cleaned)
        cleaned = re.sub(r"\s+([,।!?])", r"\1", cleaned)
        cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
        return cleaned

    async def synthesize(
        self,
        text: str,
        language_key: str = "hinglish",
        speech_style: str = "calm",
        voice_id: Optional[str] = None,
        rate_override: Optional[str] = None,
    ) -> Tuple[bytes, Dict[str, Any]]:
        spoken = self._clean_text_for_tts(text, language_key=language_key)
        if not spoken:
            raise ValueError("Cannot synthesize empty text.")

        voice_meta = VoiceSelectionRegistry.resolve_voice(language_key, voice_id)
        prosody = VoiceSelectionRegistry.STYLE_PROSODY.get(
            speech_style, VoiceSelectionRegistry.STYLE_PROSODY["calm"]
        )
        rate = rate_override or prosody["rate"]
        pitch = prosody["pitch"]

        try:
            communicate = edge_tts.Communicate(
                spoken,
                voice_meta["id"],
                rate=rate,
                pitch=pitch,
            )
            audio_chunks: List[bytes] = []
            async for chunk in communicate.stream():
                if chunk.get("type") == "audio" and chunk.get("data"):
                    audio_chunks.append(chunk["data"])
            audio_bytes = b"".join(audio_chunks)
            if not audio_bytes:
                raise TTSUnavailableError("Neural TTS returned empty audio stream.")
            return audio_bytes, {
                "provider": "edge_neural_tts",
                "voice": voice_meta["id"],
                "voice_label": voice_meta["label"],
                "speech_style": speech_style,
                "rate": rate,
                "pitch": pitch,
                "fallback_required": False,
            }
        except TTSUnavailableError:
            raise
        except Exception as exc:
            raise TTSUnavailableError(f"Neural TTS unavailable: {exc}") from exc
