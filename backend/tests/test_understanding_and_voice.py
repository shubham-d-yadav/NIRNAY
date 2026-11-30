from app.schemas.incident import (
    EmotionalTone,
    IncidentState,
    IncidentType,
    IntentCategory,
    LLMUnderstanding,
)
from app.services.context_understanding import ContextUnderstandingService
from app.services.incident_engine import IncidentEngine
from app.services.intent_classifier import IntentClassificationService
from app.services.speech_providers import EdgeNeuralTTSProvider, VoiceSelectionRegistry


def test_main_gir_gaya_hoon_gets_empathetic_fall_check_not_problem_menu():
    res = IncidentEngine.process_initial_statement("मैं गिर गया हूँ", preferred_language="hi-IN")
    assert res.intent_category == IntentCategory.PHYSICAL_CHECK_IN.value
    assert res.clarification_needed is True
    assert "चोट" in res.message_hi
    assert "किस समस्या" not in (res.question_hi or "")
    assert any("ठीक" in opt for opt in res.clarification_options_localized["hi"])

    # Clarifying "मैं ठीक हूँ" moves warmly to relief instead of forcing a playbook
    state = IncidentState(
        incident_id="test-fall-1",
        incident_type=res.incident_type,
        urgency=res.urgency,
        preferred_language="hi-IN",
        detected_language=res.detected_language,
        original_transcript="मैं गिर गया हूँ",
        current_step=1,
    )
    ok_res = IncidentEngine.handle_clarification(state, "मैं ठीक हूँ, बस फिसल गया था")
    assert ok_res.incident_type == IncidentType.GENERAL_GUIDANCE
    assert ok_res.requires_emergency_escalation is False
    assert "राहत" in ok_res.message_hi


def test_emotional_anxiety_and_context_facets_do_not_force_problem_menu():
    ctx = ContextUnderstandingService.analyze("डर लग रहा है, कुछ समझ नहीं आ रहा")
    assert ctx.emotional_tone in (EmotionalTone.ANXIOUS, EmotionalTone.SAD, EmotionalTone.DISTRESSED)
    assert ctx.context_facets["who"] == "self"
    assert ctx.context_facets["situation"] == "emotional_distress"

    classified = IntentClassificationService.classify("डर लग रहा है, कुछ समझ नहीं आ रहा")
    assert classified.intent == IntentCategory.FRUSTRATION_OR_SADNESS
    assert classified.incident_type == IncidentType.GENERAL_GUIDANCE

    res = IncidentEngine.process_initial_statement("डर लग रहा है, कुछ समझ नहीं आ रहा", preferred_language="hi-IN")
    assert res.incident_type == IncidentType.GENERAL_GUIDANCE
    assert res.clarification_needed is False
    assert "गहरी सांस" in res.message_hi


def test_llm_semantic_reply_bridges_to_incident_engine():
    llm = LLMUnderstanding(
        mode="chat",
        incident="none",
        emotion="calm",
        confidence=0.92,
        reply="Sab theek hai na? Agar bas aise hi baat kar rahe ho toh main sun raha hoon.",
    )
    res = IncidentEngine.process_initial_statement(
        "Bas aise hi man kar raha tha bolne ka",
        preferred_language="hinglish",
        llm_understanding=llm,
    )
    assert res.incident_type == IncidentType.GENERAL_GUIDANCE
    assert "sun raha hoon" in res.message_hinglish


def test_natural_neural_tts_prosody_has_zero_pitch_warp_and_clean_pronunciation():
    for style, prosody in VoiceSelectionRegistry.STYLE_PROSODY.items():
        assert prosody["pitch"] == "+0Hz", f"Style {style} pitch warp causes metallic artifacts"

    cleaned_hi = EdgeNeuralTTSProvider._clean_text_for_tts("NIRNAY  -  112 पर कॉल करें", language_key="hi")
    assert "निर्णय" in cleaned_hi
    assert "112" in cleaned_hi

    # Roman Hinglish fed to hi-IN voice normalizes common Hindi words to Devanagari (no English phonetics)
    cleaned_hinglish = EdgeNeuralTTSProvider._clean_text_for_tts(
        "Kya aapko chot lagi hai ya aap theek hain? cybercrime.gov.in par report karein.",
        language_key="hinglish",
    )
    assert "क्या" in cleaned_hinglish
    assert "आपको" in cleaned_hinglish
    assert "ठीक" in cleaned_hinglish
    assert "साइबर क्राइम" in cleaned_hinglish


def test_everyday_conversation_object_drop_and_mild_ailment_do_not_spam_112():
    # 1. Dropped phone without theft/damage != human fall / 112
    phone_drop = IncidentEngine.process_initial_statement(
        "मेरा फोन गिर गया पर टूटा नहीं", preferred_language="hi-IN"
    )
    assert phone_drop.incident_type == IncidentType.GENERAL_GUIDANCE
    assert phone_drop.requires_emergency_escalation is False
    assert "112" not in phone_drop.spoken_message

    # 2. Casual chat & dismissals never enter emergency checklists or push 112
    for phrase in ["क्या चल रहा है आजकल", "कुछ नहीं बस ऐसे ही बात कर रहा हूँ", "छोड़ो यार"]:
        res = IncidentEngine.process_initial_statement(phrase, preferred_language="hi-IN")
        assert res.incident_type == IncidentType.GENERAL_GUIDANCE
        assert res.clarification_needed is False
        assert res.requires_emergency_escalation is False
        assert "112" not in res.spoken_message

    # 3. Mild fever/headache -> calm care, NOT 112 panic; severe chest pain -> 112 emergency
    mild = IncidentEngine.process_initial_statement("हल्का बुखार और सर दर्द है", preferred_language="hi-IN")
    assert mild.incident_type == IncidentType.GENERAL_GUIDANCE
    assert mild.requires_emergency_escalation is False

    severe = IncidentEngine.process_initial_statement("सीने में तेज दर्द और सांस नहीं आ रही", preferred_language="hi-IN")
    assert severe.incident_type == IncidentType.MEDICAL_EMERGENCY
    assert severe.requires_emergency_escalation is True

    # 4. Minor fall hurt check ("Halki chot / dard hai") stays calm care without 112 panic
    fall = IncidentEngine.process_initial_statement("मैं गिर गया हूँ", preferred_language="hi-IN")
    fall_state = IncidentState(
        incident_id="test-fall-minor",
        incident_type=fall.incident_type,
        urgency=fall.urgency,
        preferred_language="hi-IN",
        detected_language=fall.detected_language,
        original_transcript="मैं गिर गया हूँ",
        current_step=1,
    )
    minor_res = IncidentEngine.handle_clarification(fall_state, "हल्की चोट / दर्द है")
    assert minor_res.incident_type == IncidentType.GENERAL_GUIDANCE
    assert minor_res.requires_emergency_escalation is False
    assert "112" not in minor_res.spoken_message


def test_everyday_practical_issues_and_gujarati_never_trigger_false_112():
    everyday_inputs = [
        "मेरी बाइक खराब हो गई है",
        "बिजली चली गई है सुबह से",
        "मेरी ट्रेन छूट गई",
        "ऑनलाइन ऑर्डर का रिफंड नहीं आया",
    ]
    for phrase in everyday_inputs:
        res = IncidentEngine.process_initial_statement(phrase, preferred_language="hi-IN")
        assert res.incident_type == IncidentType.GENERAL_GUIDANCE
        assert res.requires_emergency_escalation is False
        assert "112" not in res.message
        assert "112" not in res.spoken_message

    # Unclear statement stays calm without forcing 112 escalation
    unclear = IncidentEngine.process_initial_statement("कुछ समझ नहीं आ रहा क्या करूँ", preferred_language="hi-IN")
    assert unclear.requires_emergency_escalation is False
    assert "112" not in unclear.spoken_message

    # Gujarati fraud input is recognized natively in Gujarati
    gu_res = IncidentEngine.process_initial_statement("મારા બેંક ખાતામાંથી પૈસા કપાયા છે", preferred_language="gu-IN")
    assert gu_res.detected_language == "gu-IN"
    assert gu_res.incident_type == IncidentType.FINANCIAL_FRAUD
    assert gu_res.message_gu
    assert gu_res.recommended_voice == "gu-IN-DhwaniNeural"
