import re
import json
import httpx
from typing import Tuple, Optional
from app.core.config import settings
from app.core.telemetry import logger
from app.domain.models import (
    IntentType,
    PaymentMode,
    InvoiceItem,
    CommerceIntentPayload,
    CivicGrievancePayload
)


class IndicSpeechParser:
    """
    Dual-mode Semantic & Entity Extractor:
    1. Fast Deterministic Regex & Indic Named Entity Recognizer (Local, Sub-5ms)
    2. LLM-assisted Code-Mixed Parser (Gemini API with fallback)
    """

    @classmethod
    async def parse_transcript(
        cls, text: str
    ) -> Tuple[IntentType, Optional[CommerceIntentPayload], Optional[CivicGrievancePayload], float]:
        clean_text = text.strip()
        lower_text = clean_text.lower()

        # Check for Civic Grievance intent
        civic_keywords = ["bijli", "meter", "electricity", "pani", "water", "sadak", "road", "complaint", "shikayat", "bill", "nagar nigam", "corporation"]
        if any(w in lower_text for w in ["shikayat", "complaint", "kharab", "leakage", "pothole"]) and any(w in lower_text for w in civic_keywords):
            return cls._parse_civic_grievance(clean_text)

        # Check for Commerce / Billing / Ledger intent
        commerce_keywords = ["becha", "sold", "rate", "advance", "udhaar", "credit", "cash", "rupaye", "rs", "inr", "bori", "boxes", "piece", "packet", "payment"]
        if any(w in lower_text for w in commerce_keywords):
            return cls._parse_commerce_intent(clean_text)

        # If LLM configured, attempt enhanced parse
        if settings.GEMINI_API_KEY:
            try:
                return await cls._parse_with_llm(clean_text)
            except Exception as e:
                logger.warning(f"LLM parsing fallback triggered: {e}")

        # Default fallback to commerce parser
        return cls._parse_commerce_intent(clean_text)

    @classmethod
    def _parse_commerce_intent(
        cls, text: str
    ) -> Tuple[IntentType, Optional[CommerceIntentPayload], Optional[CivicGrievancePayload], float]:
        # Extract counterparty (e.g., "Ramesh ko", "Sharma ji ko", "to Patel Brothers")
        counterparty = "Customer"
        party_match = re.search(r"([A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)?)\s*(?:ko|to|ji ko)", text, re.IGNORECASE)
        if party_match:
            counterparty = party_match.group(1).strip()
        elif "to " in text.lower():
            after_to = text.lower().split("to ")[1].split()[0].capitalize()
            counterparty = after_to

        # Extract quantities and item name
        # Examples: "50 bori cement", "20 boxes tiles", "10 packets flour"
        quantity = 1.0
        unit_price = 0.0
        item_name = "Goods/Services"

        qty_match = re.search(r"(\d+(?:\.\d+)?)\s*(bori|boxes|box|pieces|piece|packets|packet|kg|bags|bag|quintal|nos|units)?\s*([a-zA-Z]+)", text, re.IGNORECASE)
        if qty_match:
            quantity = float(qty_match.group(1))
            unit = qty_match.group(2) or ""
            raw_item = qty_match.group(3)
            # Filter out non-item words
            if raw_item.lower() not in ["ke", "ka", "ki", "me", "pe", "per", "at", "rate"]:
                item_name = f"{raw_item.capitalize()}" if not unit else f"{raw_item.capitalize()} ({unit})"

        # Extract rate / unit price (e.g., "350 ke rate pe", "350 rate", "at 350", "350 rupaye me")
        rate_match = re.search(r"(?:rate|at|pe|me|dar)\s*(?:pe|at)?\s*(\d+(?:\.\d+)?)", text, re.IGNORECASE)
        if not rate_match:
            rate_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:ke rate|per unit|per|rupaye me|rs)", text, re.IGNORECASE)
        if rate_match:
            unit_price = float(rate_match.group(1))

        # If quantity and unit_price known, calculate default subtotal
        total_amount = round(quantity * unit_price, 2)

        # Extract total amount if explicitly stated
        total_match = re.search(r"(?:total|kul)\s*(\d+(?:\.\d+)?)", text, re.IGNORECASE)
        if total_match:
            total_amount = float(total_match.group(1))

        # Extract advance / received amount (e.g., "5000 advance", "5000 mila", "advance 5000", "received 5000")
        amount_received = 0.0
        advance_match = re.search(r"(?:advance|received|mila|jama)\s*(?:hai)?\s*(\d+(?:\.\d+)?)", text, re.IGNORECASE)
        if not advance_match:
            advance_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:advance|mila|jama)", text, re.IGNORECASE)
        if advance_match:
            amount_received = float(advance_match.group(1))

        # Determine payment mode
        payment_mode = PaymentMode.CASH
        if "upi" in text.lower() or "online" in text.lower():
            payment_mode = PaymentMode.UPI
        elif "udhaar" in text.lower() or "credit" in text.lower():
            payment_mode = PaymentMode.MIXED if amount_received > 0 else PaymentMode.CREDIT

        # Compute balance due
        balance_due = round(max(0.0, total_amount - amount_received), 2)

        items = [
            InvoiceItem(
                name=item_name,
                quantity=quantity,
                unit_price=unit_price,
                tax_rate=18.0 if "cement" in item_name.lower() or "tiles" in item_name.lower() else 5.0,
                line_total=round(quantity * unit_price, 2)
            )
        ]

        payload = CommerceIntentPayload(
            counterparty=counterparty,
            items=items,
            total_amount=total_amount,
            amount_received=amount_received,
            balance_due=balance_due,
            payment_mode=payment_mode,
            notes=f"Spoken command: {text}"
        )

        return IntentType.CREATE_INVOICE_AND_LEDGER, payload, None, 0.95

    @classmethod
    def _parse_civic_grievance(
        cls, text: str
    ) -> Tuple[IntentType, Optional[CommerceIntentPayload], Optional[CivicGrievancePayload], float]:
        department = "Civic Services"
        lower = text.lower()
        if "bijli" in lower or "electricity" in lower or "meter" in lower:
            department = "State Electricity Distribution Board"
        elif "pani" in lower or "water" in lower or "jal" in lower:
            department = "Jal Sansthan / Water Works Department"
        elif "sadak" in lower or "road" in lower or "pothole" in lower:
            department = "Public Works Department / Municipal Corporation"

        payload = CivicGrievancePayload(
            complainant_name="Citizen",
            department=department,
            jurisdiction="Municipal Corporation",
            issue_type="Billing / Defective Infrastructure Grievance",
            description=text,
            statutory_reference="Consumer Protection Act 2019 / Citizen's Charter",
            urgency_level="HIGH" if "urgent" in lower or "kharab" in lower else "MEDIUM"
        )
        return IntentType.CIVIC_GRIEVANCE, None, payload, 0.94

    @classmethod
    async def _parse_with_llm(
        cls, text: str
    ) -> Tuple[IntentType, Optional[CommerceIntentPayload], Optional[CivicGrievancePayload], float]:
        # Optional LLM parser implementation via Gemini REST endpoint
        # Structured output ensures schema validity
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.LLM_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
        system_instruction = (
            "You are an Indic Voice-to-Action Parser. Parse spoken business or civic commands in Hindi, Hinglish, or English. "
            "Return valid JSON matching CommerceIntentPayload or CivicGrievancePayload schema."
        )
        payload_req = {
            "contents": [{"parts": [{"text": f"{system_instruction}\nInput: {text}"}]}],
            "generationConfig": {"response_mime_type": "application/json"}
        }
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.post(url, json=payload_req)
            if resp.status_code == 200:
                data = resp.json()
                raw_json = data["candidates"][0]["content"]["parts"][0]["text"]
                parsed = json.loads(raw_json)
                if "counterparty" in parsed:
                    return IntentType.CREATE_INVOICE_AND_LEDGER, CommerceIntentPayload(**parsed), None, 0.99
                elif "department" in parsed:
                    return IntentType.CIVIC_GRIEVANCE, None, CivicGrievancePayload(**parsed), 0.99
        return cls._parse_commerce_intent(text)
