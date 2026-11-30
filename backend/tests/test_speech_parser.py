import pytest

from app.domain.models import IntentType, PaymentMode
from app.services.speech_parser import IndicSpeechParser


@pytest.mark.asyncio
async def test_indic_speech_parser_commerce():
    spoken_text = "Ramesh ko 50 bori cement 350 ke rate pe becha hai 5000 advance mila baki udhaar"
    intent, commerce_data, civic_data, confidence = await IndicSpeechParser.parse_transcript(spoken_text)

    assert intent == IntentType.CREATE_INVOICE_AND_LEDGER
    assert commerce_data is not None
    assert commerce_data.counterparty == "Ramesh"
    assert commerce_data.amount_received == 5000.0
    assert commerce_data.items[0].quantity == 50.0
    assert commerce_data.items[0].unit_price == 350.0
    assert commerce_data.payment_mode == PaymentMode.MIXED


@pytest.mark.asyncio
async def test_indic_speech_parser_civic():
    spoken_text = "Bijli ka meter 3 mahine se kharab hai excessive bill aa raha hai complaint darj karo"
    intent, commerce_data, civic_data, confidence = await IndicSpeechParser.parse_transcript(spoken_text)

    assert intent == IntentType.CIVIC_GRIEVANCE
    assert civic_data is not None
    assert "Electricity" in civic_data.department
