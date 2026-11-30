import re
from typing import List

from pydantic import BaseModel, Field


class RedactionResult(BaseModel):
    original_length: int
    redacted_text: str
    redacted_types: List[str] = Field(default_factory=list)
    otp_share_risk: bool = False
    credential_risk: bool = False


class PIIRedactor:
    """
    Redacts OTPs, PINs, passwords, card numbers, and bank account numbers
    BEFORE sending text to any LLM, saving to DB, or logging.
    Preserves approved public helplines (112, 1930, 14416, 14454, 15100) and normal rupee amounts.
    """

    SAFE_HELPLINES = {"112", "1930", "14416", "14454", "15100"}

    OTP_BEFORE_PATTERN = re.compile(
        r"(?i)\b((?:otp|o\.t\.p\.?|verification\s+code|auth\s+code|ओटीपी)\s*(?:is|hai|no\.?|number|:|-|=)?\s*)(\d{4,8})\b"
    )
    OTP_AFTER_PATTERN = re.compile(
        r"(?i)\b(\d{4,8})(\s*(?:otp|o\.t\.p\.?|ओटीपी))\b"
    )
    PIN_PATTERN = re.compile(
        r"(?i)\b((?:upi\s+|atm\s+|m)?pin|passcode|cvv|पिन)(\s*(?:is|hai|no\.?|number|:|-|=)?\s*)(\d{3,8})\b"
    )
    PASSWORD_PATTERN = re.compile(
        r"(?i)\b((?:password|passwd|पासवर्ड)\s*(?:is|hai|:|-|=)?\s*)([^\s,;]{3,32})"
    )
    CARD_PATTERN = re.compile(
        r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)"
    )
    ACCOUNT_CONTEXT_PATTERN = re.compile(
        r"(?i)\b((?:a/c|acct|account|khata|bank\s+no\.?|खाता)\s*(?:no\.?|number|num|#|:|-|=|hai|is)?\s*)(\d{9,18})\b"
    )

    @classmethod
    def redact(cls, text: str) -> RedactionResult:
        raw = text or ""
        scrubbed = raw
        redacted_types: List[str] = []
        otp_risk = False
        cred_risk = False

        def _mark(kind: str) -> None:
            if kind not in redacted_types:
                redacted_types.append(kind)

        def _otp_before_sub(m: re.Match) -> str:
            nonlocal otp_risk
            num = m.group(2)
            if num in cls.SAFE_HELPLINES:
                return m.group(0)
            otp_risk = True
            _mark("otp")
            return f"{m.group(1)}[REDACTED_OTP]"

        def _otp_after_sub(m: re.Match) -> str:
            nonlocal otp_risk
            num = m.group(1)
            if num in cls.SAFE_HELPLINES:
                return m.group(0)
            otp_risk = True
            _mark("otp")
            return f"[REDACTED_OTP]{m.group(2)}"

        scrubbed = cls.OTP_BEFORE_PATTERN.sub(_otp_before_sub, scrubbed)
        scrubbed = cls.OTP_AFTER_PATTERN.sub(_otp_after_sub, scrubbed)

        def _pin_sub(m: re.Match) -> str:
            nonlocal cred_risk
            num = m.group(3)
            if num in cls.SAFE_HELPLINES:
                return m.group(0)
            cred_risk = True
            _mark("pin")
            sep = m.group(2) if m.group(2) else " "
            return f"{m.group(1)}{sep}[REDACTED_PIN]"

        scrubbed = cls.PIN_PATTERN.sub(_pin_sub, scrubbed)

        def _pwd_sub(m: re.Match) -> str:
            nonlocal cred_risk
            token = m.group(2)
            if token.lower() in {
                "bhool", "bhul", "forgot", "forget", "reset", "lost",
                "gaya", "gayi", "change", "lock", "hai", "kya", "nahi",
            }:
                return m.group(0)
            cred_risk = True
            _mark("password")
            return f"{m.group(1)}[REDACTED_PASSWORD]"

        scrubbed = cls.PASSWORD_PATTERN.sub(_pwd_sub, scrubbed)

        def _card_sub(m: re.Match) -> str:
            digits = re.sub(r"\D", "", m.group(0))
            if len(digits) < 13 or len(digits) > 19:
                return m.group(0)
            nonlocal cred_risk
            cred_risk = True
            _mark("card_number")
            return "[REDACTED_CARD]"

        scrubbed = cls.CARD_PATTERN.sub(_card_sub, scrubbed)

        def _acct_sub(m: re.Match) -> str:
            nonlocal cred_risk
            cred_risk = True
            _mark("account_number")
            return f"{m.group(1)}[REDACTED_ACCOUNT]"

        scrubbed = cls.ACCOUNT_CONTEXT_PATTERN.sub(_acct_sub, scrubbed)

        lower = raw.lower()
        if ("otp" in lower or "ओटीपी" in raw) and any(
            k in lower or k in raw
            for k in ["bata", "de ", "doon", "du", "share", "send", "maang", "mang", "बता", "दे", "दूँ", "शेयर"]
        ):
            otp_risk = True

        return RedactionResult(
            original_length=len(raw),
            redacted_text=scrubbed,
            redacted_types=redacted_types,
            otp_share_risk=otp_risk,
            credential_risk=cred_risk,
        )
