import json
import re
from pathlib import Path

from app.playbooks.registry import _JSON_PATH, get_playbook
from app.schemas.incident import IncidentState, IncidentType
from app.services.document_generator import DocumentDraftGenerator
from app.services.incident_engine import IncidentEngine


REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_APP_DIR = REPO_ROOT / "backend" / "app"
FRONTEND_SRC_DIR = REPO_ROOT / "frontend" / "src"

REMOVED_CLAIM_PATTERNS = [
    r"72\s*hour",
    r"72\s*ghante",
    r"72\s*घंटे",
    r"72\s*तासांत",
    r"७२\s*ঘণ্টার",
    r"72\s*மணி",
    r"zero liability",
    r"liability to zero",
    r"liability zero",
    r"देनदारी शून्य",
    r"zero hoti",
    r"within 24",
    r"24\s*ghante",
    r"24\s*घंटे",
    r"\b198\b",
    r"\b121\b",
    r"\b199\b",
    r"134A",
    r"hospital admission charges",
    r"अस्पताल शुल्क",
    r"RBI dispute",
    r"RBI Limited",
    r"Verified Nov",
]


def test_removed_claims_absent_across_backend_and_frontend():
    combined_regex = re.compile("|".join(REMOVED_CLAIM_PATTERNS), re.IGNORECASE)
    files = list(BACKEND_APP_DIR.rglob("*.py")) + list(BACKEND_APP_DIR.rglob("*.json"))
    files += list(FRONTEND_SRC_DIR.rglob("*.ts")) + list(FRONTEND_SRC_DIR.rglob("*.tsx"))
    files += list(FRONTEND_SRC_DIR.rglob("*.json"))

    offenders = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        for match in combined_regex.finditer(text):
            offenders.append(f"{path.relative_to(REPO_ROOT)}: matched '{match.group(0)}'")

    assert not offenders, "Removed claims still present:\n" + "\n".join(offenders)


def test_nirnay_playbooks_json_single_source_and_review_gate():
    payload = json.loads(_JSON_PATH.read_text(encoding="utf-8"))
    playbooks = payload["playbooks"]
    assert set(playbooks.keys()) >= {"road_accident", "upi_fraud", "phone_theft"}

    for key, pb in playbooks.items():
        assert pb.get("reviewed_by") is None, f"{key} must remain unreviewed until signed off"
        assert pb.get("guidance_label") == "Unreviewed guidance"
        for step in pb["steps"]:
            for field in (
                "title",
                "title_hi",
                "title_hinglish",
                "instruction",
                "instruction_hi",
                "instruction_hinglish",
                "spoken",
                "spoken_hi",
                "spoken_hinglish",
            ):
                assert step.get(field), f"{key} step {step['step_number']} missing synced field '{field}'"

    for itype in (
        IncidentType.ROAD_ACCIDENT,
        IncidentType.FINANCIAL_FRAUD,
        IncidentType.LOST_PHONE,
        IncidentType.MEDICAL_EMERGENCY,
        IncidentType.DEVICE_LOCKOUT,
        IncidentType.CYBER_HARASSMENT,
        IncidentType.LOST_DOCUMENTS,
    ):
        pb = get_playbook(itype)
        assert pb is not None
        assert pb.reviewed_by is None
        assert pb.guidance_label == "Unreviewed guidance"

    resp = IncidentEngine.process_initial_statement(
        "Mere account se 5000 UPI fraud ho gaya", preferred_language="hinglish"
    )
    assert resp.reviewed_by is None
    assert resp.guidance_status_label == "Unreviewed guidance"
    assert resp.incident_type == IncidentType.FINANCIAL_FRAUD


def test_road_accident_good_samaritan_and_bleeding_merge():
    pb = get_playbook(IncidentType.ROAD_ACCIDENT)
    assert pb is not None
    assert "112" in pb.ordered_steps[0].title
    assert pb.ordered_steps[0].instruction.startswith("Call 112")
    assert pb.ordered_steps[0].spoken.startswith("Call 112")
    assert "112" in pb.ordered_steps[0].spoken_hi

    all_hinglish = " ".join(
        f"{s.instruction_hinglish} {s.safety_warning_hinglish or ''}" for s in pb.ordered_steps
    )
    assert "Nek niyat se madad karne walon ko kanooni suraksha hai. Madad karne se mat darein." in all_hinglish
    assert "saaf kapde se dabayein" in all_hinglish
    assert any(src.url == "https://morth.gov.in/en/node/3764" for src in pb.sources)


def test_upi_fraud_step1_combined_1930_and_bank_and_letter_rename():
    pb = get_playbook(IncidentType.FINANCIAL_FRAUD)
    assert pb is not None

    step1 = pb.ordered_steps[0]
    assert "1930" in step1.instruction and "bank" in step1.instruction.lower()
    assert "1930" in step1.instruction_hi and "बैंक" in step1.instruction_hi
    assert "1930" in (step1.instruction_hinglish or "") and "bank" in (step1.instruction_hinglish or "").lower()
    assert step1.spoken.index("1930") < step1.spoken.lower().index("bank")

    step3 = pb.ordered_steps[2]
    assert "cybercrime.gov.in" in step3.instruction
    assert "as soon as possible" in step3.instruction.lower()

    step4 = pb.ordered_steps[3]
    assert "bank dispute letter" in step4.instruction.lower()
    assert "rbi dispute" not in step4.instruction.lower()

    draft = DocumentDraftGenerator.generate_bank_dispute_letter(
        {"amount": "INR 10000", "transaction_type": "UPI"}
    )
    assert "bank dispute" in draft.title.lower()
    assert "rbi dispute" not in draft.title.lower()


def test_phone_theft_android_iphone_unknown_os_branches():
    android_pb = get_playbook(IncidentType.LOST_PHONE, phone_os="android")
    iphone_pb = get_playbook(IncidentType.LOST_PHONE, phone_os="iphone")
    unknown_pb = get_playbook(IncidentType.LOST_PHONE, phone_os="unknown")

    assert any("android.com/lock" in s.instruction for s in android_pb.ordered_steps)
    assert not any("icloud.com/find" in s.instruction for s in android_pb.ordered_steps)
    assert any("support.google.com/android" in src.url for src in android_pb.sources)
    assert not any("icloud.com/find" in src.url for src in android_pb.sources)

    assert any("icloud.com/find" in s.instruction for s in iphone_pb.ordered_steps)
    assert not any("android.com/lock" in s.instruction for s in iphone_pb.ordered_steps)
    assert any("icloud.com/find" in src.url for src in iphone_pb.sources)
    assert not any("support.google.com/android" in src.url for src in iphone_pb.sources)

    assert not any("android.com/lock" in s.instruction for s in unknown_pb.ordered_steps)
    assert not any("icloud.com/find" in s.instruction for s in unknown_pb.ordered_steps)
    assert not any("support.google.com/android" in src.url for src in unknown_pb.sources)
    assert not any("icloud.com/find" in src.url for src in unknown_pb.sources)
    assert "customer care" in unknown_pb.ordered_steps[1].instruction.lower()

    initial = IncidentEngine.process_initial_statement("Mera phone chori ho gaya", preferred_language="hinglish")
    assert "android" in (initial.question or "").lower() and "iphone" in (initial.question or "").lower()
    state = IncidentState(
        incident_id="test-os-1",
        incident_type=initial.incident_type,
        urgency=initial.urgency,
        preferred_language="hinglish",
        detected_language=initial.detected_language,
        original_transcript="Mera phone chori ho gaya",
        current_step=initial.current_step,
    )
    clarified = IncidentEngine.handle_clarification(state, "It is an iPhone and was stolen")
    assert state.confirmed_facts.get("phone_os") == "iphone"
    assert not any("android.com/lock" in s.instruction for s in clarified.playbook_steps)
    assert any("icloud.com/find" in s.instruction for s in clarified.playbook_steps)


def test_medical_emergency_minimized_to_safe_steps():
    pb = get_playbook(IncidentType.MEDICAL_EMERGENCY)
    assert pb is not None
    assert len(pb.ordered_steps) == 2
    assert "112" in pb.ordered_steps[0].instruction
    assert "stay with the person" in pb.ordered_steps[1].title.lower()
    assert pb.guidance_label == "Unreviewed guidance"
    assert pb.reviewed_by is None


def test_unreviewed_other_categories_preserved_not_verified():
    for itype in (IncidentType.DEVICE_LOCKOUT, IncidentType.CYBER_HARASSMENT, IncidentType.LOST_DOCUMENTS):
        pb = get_playbook(itype)
        assert pb is not None
        assert len(pb.ordered_steps) >= 3
        assert pb.guidance_label == "Unreviewed guidance"
        assert pb.reviewed_by is None


def test_seven_active_languages_synced_in_frontend_and_playbooks():
    page_ts = (FRONTEND_SRC_DIR / "app" / "page.tsx").read_text(encoding="utf-8")
    src = json.loads(_JSON_PATH.read_text(encoding="utf-8"))

    lang_options_block = page_ts.split("const LANG_OPTIONS: LangOption[] = [", 1)[1].split("];", 1)[0]
    for active in ("hinglish", "en", "hi", "mr", "bn", "ta", "gu"):
        assert f'key: "{active}"' in lang_options_block
        assert f"\n  {active}: {{" in page_ts
        assert active in src["unknown_reply"]

    for key in ("road_accident", "upi_fraud", "phone_theft"):
        for step in src["playbooks"][key]["steps"]:
            for lang in ("hinglish", "hi", "mr", "bn", "ta", "gu"):
                assert step.get(f"title_{lang}")
                assert step.get(f"instruction_{lang}")


def test_frontend_offline_playbooks_synced_with_backend_json():
    src = json.loads(_JSON_PATH.read_text(encoding="utf-8"))
    offline_path = FRONTEND_SRC_DIR / "data" / "offlinePlaybooks.json"
    assert offline_path.exists()
    offline = json.loads(offline_path.read_text(encoding="utf-8"))

    assert offline["reviewed_by"] is None
    assert offline["unknown_reply"] == src["unknown_reply"]
    assert set(offline["playbooks"].keys()) == {"road_accident", "upi_fraud", "phone_theft"}
    for key in ("road_accident", "upi_fraud", "phone_theft"):
        assert offline["playbooks"][key] == src["playbooks"][key]

