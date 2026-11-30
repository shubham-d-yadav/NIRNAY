from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Tuple
import re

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

    @staticmethod
    def _clean_text_for_tts(text: str, language_key: str = "hinglish") -> str:
        cleaned = re.sub(r"https?://\S+", "official portal", text or "")
        cleaned = re.sub(r"[*_`#>\[\]]+", "", cleaned)
        # Replace em-dashes and awkward separators with natural breath pauses
        cleaned = cleaned.replace("—", ", ").replace("·", ", ")
        # Natural Hindi pronunciation for NIRNAY inside Hindi/Hinglish speech
        if language_key in ("hi", "hinglish", "mr"):
            cleaned = re.sub(r"\bNIRNAY\b", "निर्णय", cleaned, flags=re.IGNORECASE)
        else:
            cleaned = re.sub(r"\bNIRNAY\b", "Nirnay", cleaned)
        # Help Hindi neural TTS pause cleanly before helpline digits
        cleaned = re.sub(r"\b(112|1930|14416)\b", r" \1 ", cleaned)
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
