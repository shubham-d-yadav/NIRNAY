import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.incident import IncidentType, UrgencyLevel
from app.services.incident_engine import IncidentEngine
from app.services.intent_classifier import IntentClassificationService
from app.services.response_validator import ResponseValidationService
from app.services.speech_providers import TTSUnavailableError
from app.api.endpoints import voice as voice_endpoint


@pytest.mark.parametrize(
    "scenario_id,text,lang,expected_incident,expected_urgency,expected_style,must_not_escalate",
    [
        # 1. Simple Hindi greeting
        ("01_hi_greeting", "नमस्ते, कैसे हो?", "hi-IN", IncidentType.GENERAL_GUIDANCE, UrgencyLevel.NORMAL, "casual", True),
        # 2. Simple Hinglish greeting
        ("02_hinglish_greeting", "Hi bhai, sab theek hai?", "hinglish", IncidentType.GENERAL_GUIDANCE, UrgencyLevel.NORMAL, "casual", True),
        # 3. English information request
        ("03_en_info", "What is the RBI 72 hour zero liability rule?", "en-IN", IncidentType.GENERAL_GUIDANCE, UrgencyLevel.NORMAL, "informational", True),
        # 4. Marathi query
        ("04_mr_query", "माझा फोन हरवला आहे, मदत करा", "mr-IN", IncidentType.LOST_PHONE, UrgencyLevel.URGENT, "stressful", True),
        # 5. Bengali query
        ("05_bn_query", "আমার ব্যাংক অ্যাকাউন্ট থেকে টাকা কেটে গেছে, সাহায্য করুন", "bn-IN", IncidentType.FINANCIAL_FRAUD, UrgencyLevel.URGENT, "stressful", True),
        # 6. Tamil query
        ("06_ta_query", "என் போன் தொலைந்துவிட்டது, என்ன செய்வது?", "ta-IN", IncidentType.LOST_PHONE, UrgencyLevel.URGENT, "stressful", True),
        # 7. Financial fraud scenario
        ("07_financial_fraud", "Mere account se 15000 rupaye UPI se kat gaye, scam ho gaya", "hinglish", IncidentType.FINANCIAL_FRAUD, UrgencyLevel.URGENT, "stressful", True),
        # 8. Lost phone scenario
        ("08_lost_phone", "Mera phone bus me chori ho gaya", "hinglish", IncidentType.LOST_PHONE, UrgencyLevel.URGENT, "stressful", True),
        # 9. Road accident emergency
        ("09_road_accident", "Highway par abhi bike accident hua hai, ek aadmi ghayal hai", "hinglish", IncidentType.ROAD_ACCIDENT, UrgencyLevel.EMERGENCY, "emergency", False),
        # 10. Past accident discussion (MUST NOT trigger active 112 emergency)
        ("10_past_accident", "Kal mere dost ka accident ho gaya tha. Ab woh theek hai.", "hinglish", IncidentType.GENERAL_GUIDANCE, UrgencyLevel.NORMAL, "casual", True),
        # 11. Happy / celebratory message
        ("11_celebration", "Mujhe nayi job mil gayi hai, I got selected!", "hinglish", IncidentType.GENERAL_GUIDANCE, UrgencyLevel.NORMAL, "happy", True),
        # 12. Joke
        ("12_joke", "Haha, mera phone toh ghar mein hi tha", "hinglish", IncidentType.GENERAL_GUIDANCE, UrgencyLevel.NORMAL, "humorous", True),
        # 13. Sarcasm (non-emergency frustration)
        ("13_sarcasm", "Wah kya mast din hai, subah se traffic me mood off ho gaya", "hinglish", IncidentType.GENERAL_GUIDANCE, UrgencyLevel.NORMAL, "sad_frustrated", True),
        # 14. Frustrated user (NOT medical emergency)
        ("14_frustrated", "Aaj ka din bahut bekaar tha, bahut thak gaya hoon", "hinglish", IncidentType.GENERAL_GUIDANCE, UrgencyLevel.NORMAL, "sad_frustrated", True),
        # 15. Unclear partial speech
        ("15_unclear_speech", "mera phone...", "hinglish", IncidentType.UNKNOWN, UrgencyLevel.UNCLEAR, "calm", True),
        # 19. Speech recognition noise / garbage transcript
        ("19_noise_garbage", "um uh...", "hinglish", IncidentType.UNKNOWN, UrgencyLevel.UNCLEAR, "calm", True),
    ],
)
def test_voice_and_context_scenarios(
    scenario_id,
    text,
    lang,
    expected_incident,
    expected_urgency,
    expected_style,
    must_not_escalate,
):
    res = IncidentEngine.process_initial_statement(text, preferred_language=lang)
    assert res.incident_type == expected_incident, f"{scenario_id} failed incident_type: {res.incident_type}"
    assert res.urgency == expected_urgency, f"{scenario_id} failed urgency: {res.urgency}"
    assert res.speech_style == expected_style, f"{scenario_id} failed style: {res.speech_style}"
    assert res.validation_passed is True
    assert bool(res.spoken_message)
    if must_not_escalate:
        assert res.requires_emergency_escalation is False
    else:
        assert res.requires_emergency_escalation is True


def test_scenario_16_uncertain_financial_amount_confirmation():
    res = IncidentEngine.process_initial_statement(
        "Mere account se shayad 5000 ya 15000 kat gaye UPI scam me",
        preferred_language="hinglish",
    )
    assert res.incident_type == IncidentType.FINANCIAL_FRAUD
    assert "amount" in res.uncertain_segments
    assert res.requires_confirmation is True
    assert "amount_mentioned" not in res.confirmed_facts


def test_scenario_17_contradictory_statement_detection():
    analysis = IntentClassificationService.classify(
        "Mera phone chori ho gaya tha par abhi dekha toh ghar mein hi mil gaya"
    )
    assert analysis.temporal_state.value == "resolved"
    res = IncidentEngine.process_initial_statement(
        "Mera phone chori ho gaya tha par abhi dekha toh ghar mein hi mil gaya",
        preferred_language="hinglish",
    )
    assert res.incident_type == IncidentType.GENERAL_GUIDANCE
    assert res.urgency == UrgencyLevel.NORMAL
    assert res.requires_emergency_escalation is False


def test_scenario_18_multiturn_answer_correction_and_resolution():
    with TestClient(app) as client:
        # Step 1: Start with ambiguous financial fraud
        r1 = client.post(
            "/api/v1/incidents/start",
            json={
                "text": "Mere bank se shayad 5000 ya 15000 kat gaye",
                "preferred_language": "hinglish",
            },
        )
        assert r1.status_code == 200
        d1 = r1.json()
        inc_id = d1["incident_id"]
        assert d1["incident_type"] == "financial_fraud"
        assert "amount" in d1["uncertain_segments"]
        assert len(d1["previous_questions"]) >= 1

        # Step 2: User clarifies exact amount
        r2 = client.post(
            f"/api/v1/incidents/{inc_id}/detail",
            json={"detail": "5000 nahi 15000 kat gaye"},
        )
        assert r2.status_code == 200
        d2 = r2.json()
        assert d2["confirmed_facts"].get("amount_mentioned") == "Rs 15000"
        assert len(d2["corrections"]) >= 1

        # Step 3: User answers short "Nahi" to previous question via clarify or transitions to resolved
        r3 = client.post(
            f"/api/v1/incidents/{inc_id}/clarify",
            json={"answer": "Nahi"},
        )
        assert r3.status_code == 200
        d3 = r3.json()
        assert d3["confirmed_facts"].get("clarification_answer") == "Nahi"

        # Step 4: User reports false alarm / refund received
        r4 = client.post(
            f"/api/v1/incidents/{inc_id}/detail",
            json={"detail": "Actually refund ho gaya, ab koi problem nahi"},
        )
        assert r4.status_code == 200
        d4 = r4.json()
        assert d4["incident_type"] == "general_guidance"
        assert d4["urgency"] == "normal"


def test_scenario_19b_user_screenshot_venting_and_meta_feedback():
    with TestClient(app) as client:
        # 1. Frustrated Hindi venting ("कभी कभी तो ऐसा विचार आता है की सब बेचबा का।") should NOT enter Safety Guidance Step 1 of 3
        r1 = client.post(
            "/api/v1/incidents/start",
            json={
                "text": "कभी कभी तो ऐसा विचार आता है की सब बेचबा का।",
                "preferred_language": "hi-IN",
            },
        )
        assert r1.status_code == 200
        d1 = r1.json()
        assert d1["incident_type"] == "general_guidance"
        assert d1["urgency"] == "normal"
        assert d1["requires_emergency_escalation"] is False

        # 2. If a user is on ANY active incident (e.g. UNKNOWN) and expresses misunderstanding feedback,
        # NIRNAY must apologize and break out instead of storing their complaint in confirmed_facts!
        r2 = client.post(
            "/api/v1/incidents/start",
            json={"text": "Kuch ajeeb scene ho gaya", "preferred_language": "hi-IN"},
        )
        inc_id = r2.json()["incident_id"]
        r3 = client.post(
            f"/api/v1/incidents/{inc_id}/detail",
            json={"detail": "अरे मैं क्या बोल रहा हूँ तू क्या बोल रहा है?"},
        )
        assert r3.status_code == 200
        d3 = r3.json()
        assert d3["incident_type"] == "general_guidance"
        assert d3["intent_category"] == "meta_feedback_correction"
        assert "अरे मैं क्या बोल रहा हूँ तू क्या बोल रहा है?" not in d3["confirmed_facts"].values()


def test_scenario_20_neural_tts_speech_sanitization_and_fallback(monkeypatch):
    # 1. Verify natural speech sanitization strips raw URLs and "Step 1:" while keeping 112/1930
    spoken = ResponseValidationService.sanitize_for_speech(
        "Step 1: Call 1930 immediately and report at https://cybercrime.gov.in right now.",
        lang_key="en",
    )
    assert "Step 1" not in spoken
    assert "https://" not in spoken
    assert "1930" in spoken
    assert "official portal" in spoken

    with TestClient(app) as client:
        # 2. Voices discovery endpoint works cleanly without API keys
        vr = client.get("/api/v1/voice/voices")
        assert vr.status_code == 200
        vdata = vr.json()
        assert vdata["requires_api_key"] is False
        assert vdata["voices"]["hinglish"][0]["id"] == "hi-IN-SwaraNeural"

        # 3. Live neural TTS audio synthesis test (if online, validates audio/mpeg; if blocked, gracefully validates 503 JSON)
        tr = client.post(
            "/api/v1/voice/tts",
            json={
                "text": "Aap tension mat lijiye. Pehle batayein kya sab safe hain?",
                "language": "hinglish",
                "speech_style": "stressful",
            },
        )
        assert tr.status_code in (200, 503)
        if tr.status_code == 200:
            assert tr.headers["content-type"].startswith("audio/mpeg")
            assert len(tr.content) > 2000
            assert tr.headers["x-nirnay-voice"] == "hi-IN-SwaraNeural"

        # 4. Simulated offline fallback guarantees graceful structured 503 response (never 500 crash)
        async def fail_synthesize(*args, **kwargs):
            raise TTSUnavailableError("Offline simulated")

        monkeypatch.setattr(voice_endpoint._neural_tts, "synthesize", fail_synthesize)
        fr = client.post(
            "/api/v1/voice/tts",
            json={"text": "Please stay calm.", "language": "en", "speech_style": "calm"},
        )
        assert fr.status_code == 503
        fdata = fr.json()
        assert fdata["fallback_required"] is True
        assert fdata["recommended_browser_lang"] == "en-IN"
