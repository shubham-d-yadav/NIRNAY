import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.schemas.incident import (
    IncidentType,
    PlaybookStep,
    SourceReference,
)

_JSON_PATH = Path(__file__).with_name("nirnay_playbooks.json")


class VerifiedPlaybook:
    """
    Playbook container. Nothing may claim 'verified' while reviewed_by is None.
    """

    def __init__(
        self,
        incident_type: IncidentType,
        title: str,
        title_hi: str,
        initial_safety_instruction: str,
        initial_safety_instruction_hi: str,
        ordered_steps: List[PlaybookStep],
        sources: List[SourceReference],
        warnings: List[str],
        reviewed_by: Optional[str] = None,
        guidance_label: str = "Unreviewed guidance",
        needs_review: Optional[str] = None,
        if_asked_police_fear: Optional[Dict[str, str]] = None,
    ):
        self.incident_type = incident_type
        self.title = title
        self.title_hi = title_hi
        self.initial_safety_instruction = initial_safety_instruction
        self.initial_safety_instruction_hi = initial_safety_instruction_hi
        self.ordered_steps = ordered_steps
        self.sources = sources
        self.warnings = warnings
        self.reviewed_by = reviewed_by
        self.guidance_label = guidance_label if reviewed_by else "Unreviewed guidance"
        self.needs_review = needs_review
        self.if_asked_police_fear = if_asked_police_fear or {}


def _load_core_json() -> Dict[str, Any]:
    with _JSON_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


_CORE_DATA = _load_core_json()
_CORE_REVIEWED_BY: Optional[str] = _CORE_DATA.get("reviewed_by")


def _build_steps_from_json(raw_steps: List[Dict[str, Any]], phone_os: Optional[str] = None) -> List[PlaybookStep]:
    """
    Converts JSON steps into PlaybookStep models cleanly.
    For phone_theft: filters Android vs iPhone vs unknown branches so iPhone/unknown
    users NEVER receive android.com/lock instructions.
    """
    norm_os = (phone_os or "").strip().lower()
    filtered: List[Dict[str, Any]] = []
    for st in raw_steps:
        branch = st.get("os_branch", "all")
        if branch == "all":
            filtered.append(st)
        elif branch == "android" and norm_os == "android":
            filtered.append(st)
        elif branch == "iphone" and norm_os == "iphone":
            filtered.append(st)
        # If norm_os is unknown / empty / dont_know, both android and iphone remote-lock steps are skipped cleanly

    result: List[PlaybookStep] = []
    for idx, st in enumerate(filtered, start=1):
        result.append(
            PlaybookStep(
                step_number=idx,
                title=st["title"],
                title_hi=st["title_hi"],
                title_hinglish=st.get("title_hinglish"),
                title_mr=st.get("title_mr"),
                title_bn=st.get("title_bn"),
                title_ta=st.get("title_ta"),
                title_gu=st.get("title_gu"),
                instruction=st["instruction"],
                instruction_hi=st["instruction_hi"],
                instruction_hinglish=st.get("instruction_hinglish"),
                instruction_mr=st.get("instruction_mr"),
                instruction_bn=st.get("instruction_bn"),
                instruction_ta=st.get("instruction_ta"),
                instruction_gu=st.get("instruction_gu"),
                spoken=st.get("spoken"),
                spoken_hi=st.get("spoken_hi"),
                spoken_hinglish=st.get("spoken_hinglish"),
                spoken_mr=st.get("spoken_mr"),
                spoken_bn=st.get("spoken_bn"),
                spoken_ta=st.get("spoken_ta"),
                spoken_gu=st.get("spoken_gu"),
                safety_warning=st.get("safety_warning"),
                safety_warning_hi=st.get("safety_warning_hi"),
                safety_warning_hinglish=st.get("safety_warning_hinglish"),
                safety_warning_mr=st.get("safety_warning_mr"),
                safety_warning_bn=st.get("safety_warning_bn"),
                safety_warning_ta=st.get("safety_warning_ta"),
                safety_warning_gu=st.get("safety_warning_gu"),
                source_info=st.get("source_info", "Unreviewed guidance"),
                stuck_alternative=st.get("stuck_alternative", "Contact relevant official department in person."),
                stuck_alternative_hi=st.get("stuck_alternative_hi", "संबंधित विभाग से संपर्क करें।"),
                stuck_alternative_hinglish=st.get("stuck_alternative_hinglish"),
                stuck_alternative_mr=st.get("stuck_alternative_mr"),
                stuck_alternative_bn=st.get("stuck_alternative_bn"),
                stuck_alternative_ta=st.get("stuck_alternative_ta"),
                stuck_alternative_gu=st.get("stuck_alternative_gu"),
                action_type=st.get("action_type", "guidance"),
                call_label=st.get("call_label"),
                call_number=st.get("call_number"),
                official_helpline=st.get("official_helpline"),
                portal_url=st.get("portal_url"),
            )
        )
    return result


def _build_sources_from_json(
    raw_sources: List[Dict[str, Any]],
    phone_os: Optional[str] = None,
) -> List[SourceReference]:
    norm_os = (phone_os or "").strip().lower()
    result: List[SourceReference] = []
    for src in raw_sources:
        branch = src.get("os_branch", "all")
        if branch == "all" or (branch in ("android", "iphone") and branch == norm_os):
            clean = {k: v for k, v in src.items() if k != "os_branch"}
            result.append(SourceReference(**clean))
    return result


def _build_playbook_from_json(
    incident_type: IncidentType,
    json_key: str,
    phone_os: Optional[str] = None,
) -> VerifiedPlaybook:
    raw = _CORE_DATA["playbooks"][json_key]
    steps = _build_steps_from_json(raw["steps"], phone_os=phone_os)
    sources = _build_sources_from_json(raw.get("sources", []), phone_os=phone_os)
    reviewed_by = raw.get("reviewed_by", _CORE_REVIEWED_BY)
    return VerifiedPlaybook(
        incident_type=incident_type,
        title=raw["title"],
        title_hi=raw["title_hi"],
        initial_safety_instruction=steps[0].instruction if steps else "",
        initial_safety_instruction_hi=steps[0].instruction_hi if steps else "",
        ordered_steps=steps,
        sources=sources,
        warnings=raw.get("warnings", []),
        reviewed_by=reviewed_by,
        guidance_label=raw.get("guidance_label", "Unreviewed guidance"),
        needs_review=raw.get("needs_review"),
        if_asked_police_fear=raw.get("if_asked_police_fear", {}),
    )


PLAYBOOK_ROAD_ACCIDENT = _build_playbook_from_json(IncidentType.ROAD_ACCIDENT, "road_accident")
PLAYBOOK_FINANCIAL_FRAUD = _build_playbook_from_json(IncidentType.FINANCIAL_FRAUD, "upi_fraud")
PLAYBOOK_LOST_PHONE = _build_playbook_from_json(IncidentType.LOST_PHONE, "phone_theft", phone_os=None)


# Preserved legacy regional (mr/bn/ta) & hidden detailed medical draft text  -  hidden from live UI/API until reviewed & synced.
_PRESERVED_HIDDEN_ARCHIVE: Dict[str, Any] = {
    "hidden_regional_languages_note": "Marathi, Bengali, Tamil kept archived until synced & reviewed alongside Hindi/Hinglish/English.",
    "hidden_medical_steps_unreviewed": [
        {
            "title": "Keep the Person Comfortable & Safe (Hidden until medical review)",
            "instruction": "Loosen tight clothing and avoid giving food or water to an unconscious person; cool minor burns with clean running water.",
        },
        {
            "title": "Keep Symptom Time & Medicines Ready (Hidden until medical review)",
            "instruction": "Note symptom onset time, allergies, or current medicines for doctors.",
        },
    ],
}


PLAYBOOK_DEVICE_LOCKOUT = VerifiedPlaybook(
    incident_type=IncidentType.DEVICE_LOCKOUT,
    title="Phone Lock, Forgot Password / PIN Recovery",
    title_hi="फोन लॉक, पासवर्ड या पिन रिकवरी मार्गदर्शन",
    initial_safety_instruction="Do not factory-reset immediately if you have unsaved photos or important files on the phone.",
    initial_safety_instruction_hi="यदि फोन में जरूरी फोटो या डेटा है, तो तुरंत फैक्ट्री रीसेट न करें।",
    guidance_label="Unreviewed guidance",
    reviewed_by=None,
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Check Whether It Is Screen Lock, Account, or UPI PIN",
            title_hi="पहचानें कि स्क्रीन लॉक, अकाउंट पासवर्ड या UPI PIN भूले हैं",
            title_hinglish="Check Karein ki Screen Lock, Account ya UPI PIN Bhool Gaye Hain",
            instruction="If you forgot a phone screen PIN or pattern, pause before retrying so the lock timer stays short. If you forgot your UPI PIN, tap 'Forgot UPI PIN' inside your UPI app.",
            instruction_hi="यदि फोन का स्क्रीन पिन भूले हैं, तो बार-बार गलत पिन न डालें। यदि UPI पिन भूले हैं, तो अपने UPI ऐप में 'Forgot UPI PIN' चुनें।",
            instruction_hinglish="Phone screen PIN bhool gaye toh baar-baar galat PIN mat daalein. Agar UPI PIN bhool gaye hain toh UPI app me 'Forgot UPI PIN' tap karein.",
            spoken="Do not keep entering wrong screen PINs. For UPI PIN, use Forgot UPI PIN inside your app.",
            spoken_hi="बार-बार गलत पिन न डालें। UPI पिन के लिए ऐप में Forgot UPI PIN चुनें।",
            spoken_hinglish="Baar-baar galat PIN mat daalein. UPI PIN ke liye app me Forgot UPI PIN tap karein.",
            safety_warning="Never share OTP, Aadhaar, or bank details with anyone offering phone unlock help.",
            safety_warning_hi="फोन अनलॉक के नाम पर किसी अनजान को OTP या पासवर्ड साझा न करें।",
            safety_warning_hinglish="Phone unlock ke naam par kisi caller ko OTP ya password mat batayein.",
            source_info="Unreviewed guidance  -  Google & Apple Support",
            stuck_alternative="Check if fingerprint or face unlock works, or check a trusted family device where passwords are saved.",
            stuck_alternative_hi="देखें कि फिंगरप्रिंट/फेस लॉक काम कर रहा है या किसी डायरी/परिवार के फोन में पासवर्ड सेव है।",
            stuck_alternative_hinglish="Check karein kya fingerprint/face unlock chal raha hai ya password kahin saved hai.",
            action_type="guidance"
        ),
        PlaybookStep(
            step_number=2,
            title="Use Official Account Recovery Only",
            title_hi="केवल आधिकारिक Google, Samsung या Apple रिकवरी उपयोग करें",
            title_hinglish="Sirf Official Account Recovery Use Karein",
            instruction="Use accounts.google.com for Android Google recovery, smartthingsfind.samsung.com for Samsung, or iforgot.apple.com for iPhone.",
            instruction_hi="Android के लिए accounts.google.com, Samsung के लिए smartthingsfind.samsung.com, या iPhone के लिए iforgot.apple.com उपयोग करें।",
            instruction_hinglish="Android ke liye accounts.google.com, Samsung ke liye smartthingsfind.samsung.com, ya iPhone ke liye iforgot.apple.com use karein.",
            spoken="Use official recovery at Google, Samsung, or Apple websites only.",
            spoken_hi="केवल आधिकारिक Google, Samsung या Apple वेबसाइट से ही रिकवरी करें।",
            spoken_hinglish="Sirf official Google, Samsung ya Apple recovery websites use karein.",
            safety_warning="Factory reset erases local files that are not backed up.",
            safety_warning_hi="फैक्ट्री रीसेट से बिना बैकअप वाला डेटा हट सकता है।",
            safety_warning_hinglish="Factory reset karne par bina backup wala data delete ho sakta hai.",
            source_info="Unreviewed guidance  -  Official OEM Support",
            stuck_alternative="For UPI PIN reset, open Forgot UPI PIN with your debit card last 6 digits or Aadhaar OTP inside the bank app.",
            stuck_alternative_hi="UPI PIN के लिए बैंक ऐप में 'Forgot UPI PIN' विकल्प चुनें।",
            stuck_alternative_hinglish="UPI PIN ke liye bank app me 'Forgot UPI PIN' option use karein.",
            action_type="user_web",
            portal_url="https://accounts.google.com/signin/recovery"
        ),
        PlaybookStep(
            step_number=3,
            title="Visit Authorized Service Center With Purchase Bill",
            title_hi="मूल बिल और पहचान पत्र के साथ अधिकृत सर्विस सेंटर जाएं",
            title_hinglish="Original Bill aur ID ke Saath Official Service Center Jaayein",
            instruction="If still locked, carry your original purchase invoice and government ID to the brand's authorized service center.",
            instruction_hi="यदि फोन अनलॉक न हो, तो मूल बिल और सरकारी आईडी लेकर अधिकृत सर्विस सेंटर जाएं।",
            instruction_hinglish="Phone ab bhi lock ho toh original bill aur ID lekar brand ke authorized service center jaayein.",
            spoken="Carry your purchase bill and ID to the brand's authorized service center.",
            spoken_hi="मूल बिल और पहचान पत्र लेकर अधिकृत सर्विस सेंटर जाएं।",
            spoken_hinglish="Original bill aur apni ID lekar official service center jaayein.",
            safety_warning="Avoid third-party cracking software or unofficial shops.",
            safety_warning_hi="अवैध सॉफ्टवेयर या अनजान दुकानों से लॉक खुलवाने से बचें।",
            safety_warning_hinglish="Unknown software ya local shops se phone bypass mat karwayein.",
            source_info="Unreviewed guidance  -  OEM Service Policy",
            stuck_alternative="You can temporarily insert your SIM in a trusted family phone for urgent calls.",
            stuck_alternative_hi="जरूरी कॉल के लिए अपना SIM अस्थायी रूप से परिवार के भरोसेमंद फोन में डाल सकते हैं।",
            stuck_alternative_hinglish="Urgent calls ke liye apna SIM family ke trusted phone me daal sakte hain.",
            action_type="guidance"
        ),
    ],
    sources=[
        SourceReference(
            name="Google Account & Android Recovery",
            url="https://support.google.com/android/answer/7663172",
            last_verified="2026-11-29",
            description="Official steps for Android lock screen and account recovery.",
            is_official_gov=False,
        ),
        SourceReference(
            name="Apple Support  -  Forgotten Passcode",
            url="https://support.apple.com/en-in/118430",
            last_verified="2026-11-29",
            description="Official Apple guidance when iPhone passcode is forgotten.",
            is_official_gov=False,
        ),
    ],
    warnings=["Unreviewed guidance. NIRNAY cannot unlock your device remotely."],
)


PLAYBOOK_CYBER_HARASSMENT = VerifiedPlaybook(
    incident_type=IncidentType.CYBER_HARASSMENT,
    title="Account Hacked / Online Harassment & Blackmail Guidance",
    title_hi="अकाउंट हैक, ऑनलाइन धमकी या ब्लैकमेल मार्गदर्शन",
    initial_safety_instruction="Do not pay money or comply with threats. Save screenshots first.",
    initial_safety_instruction_hi="धमकी में आकर पैसे न भेजें। सबसे पहले स्क्रीनशॉट सेव करें।",
    guidance_label="Unreviewed guidance",
    reviewed_by=None,
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Save Screenshots & Stop Replying",
            title_hi="स्क्रीनशॉट सेव करें और बात बंद करें",
            title_hinglish="Screenshots Save Karein aur Reply Band Karein",
            instruction="Take clear screenshots of messages, profile URLs, and payment requests. Do not pay any money.",
            instruction_hi="मैसेज, प्रोफाइल लिंक और नंबर के स्क्रीनशॉट लें। डरकर कोई पैसा न भेजें।",
            instruction_hinglish="Messages, profile links aur numbers ke screenshots save karein. Koi paisa mat bhejein.",
            spoken="Take screenshots of threats and profiles, and do not pay any money.",
            spoken_hi="धमकी और प्रोफाइल के स्क्रीनशॉट लें, और कोई पैसा न भेजें।",
            spoken_hinglish="Screenshots save karein aur bilkul koi paisa mat bhejein.",
            safety_warning="Paying extortion demands often leads to repeated harassment.",
            safety_warning_hi="पैसे देने से ब्लैकमेल बंद नहीं होता, बल्कि मांग और बढ़ती है।",
            safety_warning_hinglish="Paisa dene se blackmail rukta nahi, demand badhti hai.",
            source_info="Unreviewed guidance  -  Cyber Awareness",
            stuck_alternative="Ask a trusted friend or family member to sit with you while saving screenshots.",
            stuck_alternative_hi="घबराहट हो तो किसी भरोसेमंद मित्र या परिवारजन की मदद लें।",
            stuck_alternative_hinglish="Tension ho rahi ho toh trusted friend ya family member ke saath baith kar screenshots lein.",
            action_type="guidance",
        ),
        PlaybookStep(
            step_number=2,
            title="Log Out Unknown Sessions & Enable 2FA",
            title_hi="अनजान लॉगिन हटाएं और 2FA चालू करें",
            title_hinglish="Unknown Logins Hatayein aur 2FA On Karein",
            instruction="Change passwords on email, WhatsApp ('Linked Devices'), and social accounts, and turn on 2-Factor Authentication.",
            instruction_hi="तुरंत ईमेल, WhatsApp ('Linked Devices') और सोशल मीडिया के पासवर्ड बदलें, अनजान डिवाइस हटाएं और 2FA चालू करें।",
            instruction_hinglish="Email, WhatsApp Linked Devices aur social accounts ke passwords badlein aur 2FA on karein.",
            spoken="Change your email and social passwords and turn on two-factor authentication.",
            spoken_hi="ईमेल और सोशल मीडिया के पासवर्ड बदलें और 2FA सुरक्षा चालू करें।",
            spoken_hinglish="Email aur social accounts ka password badal kar 2FA on karein.",
            safety_warning="Secure your primary email first.",
            safety_warning_hi="सबसे पहले अपना मुख्य ईमेल सुरक्षित करें।",
            safety_warning_hinglish="Sabse pehle apna main email secure karein.",
            source_info="Unreviewed guidance  -  Cyber Hygiene",
            stuck_alternative="Use the app's official 'Account Hacked' or 'Forgot Password' screen if locked out.",
            stuck_alternative_hi="लॉगिन न होने पर ऐप के 'Account Hacked / Forgot Password' विकल्प से रिकवर करें।",
            stuck_alternative_hinglish="Login na ho toh official app ke 'Forgot Password / Hacked' option se recover karein.",
            action_type="guidance",
        ),
        PlaybookStep(
            step_number=3,
            title="Report on cybercrime.gov.in or Call 1930",
            title_hi="cybercrime.gov.in या 1930 पर रिपोर्ट करें",
            title_hinglish="cybercrime.gov.in ya 1930 par Report Karein",
            instruction="Call 1930 first if any money was paid. File your complaint with screenshots on cybercrime.gov.in as soon as possible.",
            instruction_hi="पैसे भेजे गए हों तो तुरंत 1930 पर कॉल करें। स्क्रीनशॉट के साथ जल्द से जल्द cybercrime.gov.in पर शिकायत दर्ज करें।",
            instruction_hinglish="Paisa gaya ho toh pehle 1930 par call karein. Screenshots ke saath jald se jald cybercrime.gov.in par report karein.",
            spoken="If money was paid, call 1930 first. Report with screenshots on cybercrime dot gov dot in.",
            spoken_hi="पैसे गए हों तो पहले 1930 पर कॉल करें। स्क्रीनशॉट के साथ cybercrime.gov.in पर रिपोर्ट करें।",
            spoken_hinglish="Paisa gaya ho toh pehle 1930 call karein. Screenshots ke saath cybercrime.gov.in par report karein.",
            safety_warning="Save your complaint acknowledgment number safely.",
            safety_warning_hi="शिकायत का पावती नंबर सुरक्षित रखें।",
            safety_warning_hinglish="Complaint acknowledgment number zaroor save rakhein.",
            call_label="Call 1930",
            call_number="1930",
            official_helpline="1930",
            portal_url="https://cybercrime.gov.in",
            source_info="Unreviewed guidance  -  Ministry of Home Affairs Portal",
            stuck_alternative="Visit your nearest Cyber Crime Police Station with printed screenshots and ID.",
            stuck_alternative_hi="पास के साइबर क्राइम थाने जाकर स्क्रीनशॉट के साथ शिकायत दें।",
            stuck_alternative_hinglish="Paas ke Cyber Crime Police Station me printed screenshots lekar jaayein.",
            action_type="user_call",
        ),
    ],
    sources=[
        SourceReference(
            name="National Cyber Crime Reporting Portal",
            url="https://cybercrime.gov.in",
            last_verified="2026-11-29",
            description="Official portal for reporting online harassment, hacking, and financial extortion.",
            is_official_gov=True,
        )
    ],
    warnings=["Unreviewed guidance. NIRNAY does not submit reports on your behalf."],
)


PLAYBOOK_LOST_DOCUMENTS = VerifiedPlaybook(
    incident_type=IncidentType.LOST_DOCUMENTS,
    title="Lost Wallet / Aadhaar / PAN / Driving License Guidance",
    title_hi="पर्स या जरूरी दस्तावेज गुम होने पर मार्गदर्शन",
    initial_safety_instruction="Block lost bank cards and lock Aadhaar biometrics first.",
    initial_safety_instruction_hi="सबसे पहले खोए हुए कार्ड ब्लॉक करें और आधार बायोमेट्रिक लॉक करें।",
    guidance_label="Unreviewed guidance",
    reviewed_by=None,
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Block Lost Cards & Lock Aadhaar Biometrics",
            title_hi="खोए कार्ड बंद करें और आधार लॉक करें",
            title_hinglish="Lost Cards Block Karein aur Aadhaar Lock Karein",
            instruction="Freeze lost ATM or credit cards via your bank app or helpline. Lock Aadhaar biometrics on myaadhaar.uidai.gov.in if Aadhaar was lost.",
            instruction_hi="पर्स में बैंक कार्ड थे तो तुरंत बैंक ऐप या हेल्पलाइन से ब्लॉक कराएं। आधार गुम होने पर myaadhaar.uidai.gov.in पर बायोमेट्रिक लॉक करें।",
            instruction_hinglish="Purse me bank cards the toh turant bank app se block karein. Aadhaar kho gaya ho toh myaadhaar.uidai.gov.in par biometric lock karein.",
            spoken="Block any lost ATM or credit cards first, and lock Aadhaar biometrics if Aadhaar was in the wallet.",
            spoken_hi="सबसे पहले खोए बैंक कार्ड ब्लॉक करें, और आधार गुम हो तो myaadhaar पर बायोमेट्रिक लॉक करें।",
            spoken_hinglish="Pehle lost bank cards block karein, aur Aadhaar kho gaya ho toh myaadhaar par biometric lock karein.",
            safety_warning="Blocking cards immediately stops contactless misuse.",
            safety_warning_hi="कार्ड बंद करने से बिना पिन वाले लेनदेन का खतरा रुकता है।",
            safety_warning_hinglish="Card block karne se contactless payment misuse rukta hai.",
            source_info="Unreviewed guidance  -  UIDAI & Bank Card Security",
            stuck_alternative="Visit your bank branch with an alternate ID to block cards.",
            stuck_alternative_hi="ऐप न चले तो पास की बैंक शाखा जाकर कार्ड ब्लॉक कराएं।",
            stuck_alternative_hinglish="App na chale toh bank branch jaakar card block karwayein.",
            action_type="user_web",
            portal_url="https://myaadhaar.uidai.gov.in",
        ),
        PlaybookStep(
            step_number=2,
            title="File Police Lost Article Report",
            title_hi="पुलिस की गुमशुदगी रिपोर्ट दर्ज करें",
            title_hinglish="Police Lost Article Report Darj Karein",
            instruction="Submit a lost article report on your state police portal or police station and save the receipt for duplicate DL or Passport.",
            instruction_hi="अपने राज्य के पुलिस पोर्टल या थाने में खोए सामान की रिपोर्ट दर्ज करें और रसीद संभालें।",
            instruction_hinglish="State Police portal ya station par Lost Report darj karein aur receipt save rakhein.",
            spoken="File a lost article report with the police and save the receipt.",
            spoken_hi="पुलिस में गुमशुदगी रिपोर्ट दर्ज करें और रसीद संभालें।",
            spoken_hinglish="Police lost report darj karein aur receipt PDF save rakhein.",
            safety_warning="Keep your digital receipt safely for replacement applications.",
            safety_warning_hi="रसीद की कॉपी सुरक्षित रखें।",
            safety_warning_hinglish="Lost report receipt safely save rakhein.",
            source_info="Unreviewed guidance  -  State Police Citizen Portals",
            stuck_alternative="Visit the local police station in person for a General Diary entry.",
            stuck_alternative_hi="पास के थाने जाकर ड्यूटी अफसर से गुमशुदगी दर्ज कराएं।",
            stuck_alternative_hinglish="Paas ke police station jakar GD entry karwayein.",
            action_type="guidance",
        ),
        PlaybookStep(
            step_number=3,
            title="Reapply Only on Official .gov.in Portals",
            title_hi="केवल .gov.in वेबसाइट से नया कार्ड मंगवाएं",
            title_hinglish="Sirf Official .gov.in Portals se Reprint Apply Karein",
            instruction="Reapply via uidai.gov.in for Aadhaar, parivahan.gov.in for Driving License, and use DigiLocker for digital copies.",
            instruction_hi="आधार के लिए uidai.gov.in, लाइसेंस के लिए parivahan.gov.in और डिजिटल कॉपी के लिए DigiLocker उपयोग करें।",
            instruction_hinglish="Aadhaar ke liye uidai.gov.in, DL ke liye parivahan.gov.in aur digital copy ke liye DigiLocker use karein.",
            spoken="Request duplicate documents only on official gov dot in portals or access them in DigiLocker.",
            spoken_hi="केवल आधिकारिक .gov.in वेबसाइट या DigiLocker का ही उपयोग करें।",
            spoken_hinglish="Duplicate documents ke liye sirf official gov dot in portals ya DigiLocker use karein.",
            safety_warning="Avoid unofficial agent websites asking extra fees.",
            safety_warning_hi="किसी अनजान एजेंट वेबसाइट पर अतिरिक्त पैसे न दें।",
            safety_warning_hinglish="Unofficial agent websites par extra fees mat dein.",
            source_info="Unreviewed guidance  -  UIDAI & DigiLocker",
            stuck_alternative="Visit an authorized Common Service Center (CSC) with your lost report receipt.",
            stuck_alternative_hi="रसीद लेकर नजदीकी जन सेवा केंद्र (CSC) पर आवेदन करें।",
            stuck_alternative_hinglish="Receipt lekar paas ke Common Service Center (CSC) se apply karwayein.",
            action_type="user_web",
            portal_url="https://www.digilocker.gov.in",
        ),
    ],
    sources=[
        SourceReference(
            name="UIDAI  -  MyAadhaar Portal",
            url="https://myaadhaar.uidai.gov.in",
            last_verified="2026-11-29",
            description="Official portal for Aadhaar biometric lock and reprint.",
            is_official_gov=True,
        ),
        SourceReference(
            name="Parivahan Sewa (MoRTH)",
            url="https://parivahan.gov.in",
            last_verified="2026-11-29",
            description="Official portal for duplicate Driving License and RC.",
            is_official_gov=True,
        ),
    ],
    warnings=["Unreviewed guidance. Never pay unofficial websites for Aadhaar or PAN reprints."],
)


PLAYBOOK_MEDICAL_EMERGENCY = VerifiedPlaybook(
    incident_type=IncidentType.MEDICAL_EMERGENCY,
    title="Medical Emergency  -  Immediate Steps",
    title_hi="मेडिकल इमरजेंसी  -  तत्काल कदम",
    initial_safety_instruction="Call 112 right away and stay with the person until help arrives.",
    initial_safety_instruction_hi="तुरंत 112 पर कॉल करें और मदद आने तक व्यक्ति के पास रहें।",
    guidance_label="Unreviewed guidance",
    reviewed_by=None,
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Call 112 Immediately",
            title_hi="तुरंत 112 पर कॉल करें",
            title_hinglish="Turant 112 par Call Karein",
            instruction="Call 112 immediately and share your exact address, landmark, and what symptoms you see.",
            instruction_hi="तुरंत 112 पर कॉल करें और सही पता, लैंडमार्क और स्थिति बताएं।",
            instruction_hinglish="Turant 112 par call karein aur sahi address, landmark aur halat batayein.",
            spoken="Call 112 immediately and tell them your exact location.",
            spoken_hi="तुरंत 112 पर कॉल करें और अपनी सही जगह बताएं।",
            spoken_hinglish="Turant 112 par call karein aur apna exact address batayein.",
            safety_warning="Do not wait for this app if anyone has severe symptoms. Call 112 first.",
            safety_warning_hi="गंभीर लक्षणों में ऐप का इंतज़ार न करें  -  पहले 112 पर कॉल करें।",
            safety_warning_hinglish="Serious symptoms me app ka intezaar mat karein  -  pehle 112 call karein.",
            call_label="Call 112",
            call_number="112",
            official_helpline="112",
            portal_url="https://112.gov.in",
            source_info="Unreviewed guidance  -  Emergency Helpline 112",
            stuck_alternative="Alert a neighbor or passerby nearby to dial 112 on speakerphone right away.",
            stuck_alternative_hi="तुरंत किसी पड़ोसी या पास खड़े व्यक्ति को 112 कॉल करने के लिए कहें।",
            stuck_alternative_hinglish="Paas ke kisi padosi ya vyakti ko turant 112 call karne ko kahein.",
            action_type="user_call",
        ),
        PlaybookStep(
            step_number=2,
            title="Stay With the Person",
            title_hi="व्यक्ति के पास बने रहें",
            title_hinglish="Vyakti ke Saath Rahein",
            instruction="Stay with the person until emergency help or a doctor arrives, and keep them in a safe spot.",
            instruction_hi="मदद या डॉक्टर आने तक व्यक्ति के साथ रहें और उन्हें सुरक्षित जगह पर रखें।",
            instruction_hinglish="Emergency help ya doctor aane tak vyakti ke paas rahein aur safe jagah par rakhein.",
            spoken="Stay with the person in a safe spot until medical help arrives.",
            spoken_hi="मदद आने तक सुरक्षित जगह पर व्यक्ति के पास रहें।",
            spoken_hinglish="Doctor ya ambulance aane tak safe jagah par unke saath rahein.",
            safety_warning="Detailed medical advice is hidden until reviewed by a qualified doctor.",
            safety_warning_hi="विस्तृत चिकित्सा सलाह डॉक्टर की समीक्षा तक छिपाई गई है।",
            safety_warning_hinglish="Medical first-aid details abhi doctor review ke liye hidden rakhe gaye hain.",
            source_info="Unreviewed guidance  -  pending doctor review",
            stuck_alternative="Keep 112 on speakerphone so the emergency operator can guide you directly.",
            stuck_alternative_hi="112 ऑपरेटर से फोन पर जुड़े रहें ताकि वे सीधा मार्गदर्शन दे सकें।",
            stuck_alternative_hinglish="112 call ko speaker par rakhein taaki operator aapko seedha guide kar sake.",
            action_type="guidance",
        ),
    ],
    sources=[
        SourceReference(
            name="Emergency Response Support System (ERSS - 112)",
            url="https://112.gov.in",
            last_verified="2026-11-29",
            description="24x7 emergency helpline across India.",
            is_official_gov=True,
        )
    ],
    warnings=["Unreviewed guidance. NIRNAY does not diagnose or give medicine doses. Call 112 immediately."],
)


PLAYBOOK_UNKNOWN = VerifiedPlaybook(
    incident_type=IncidentType.UNKNOWN,
    title="Situation Clarification Guide",
    title_hi="स्थिति स्पष्टीकरण एवं अगला कदम",
    initial_safety_instruction="Take a breath and briefly tell NIRNAY what happened so we can guide you step by step.",
    initial_safety_instruction_hi="एक गहरी सांस लें और संक्षेप में बताएं कि क्या हुआ है, ताकि हम सही अगला कदम दिखा सकें।",
    guidance_label="Unreviewed guidance",
    reviewed_by=None,
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Tell Us What Happened Clearly",
            title_hi="स्पष्ट बताएं कि क्या हुआ है",
            title_hinglish="Clearly Batayein Kya Hua Hai",
            title_mr="काय झाले ते स्पष्ट सांगा",
            title_bn="কী হয়েছে তা স্পষ্টভাবে বলুন",
            title_ta="என்ன நடந்தது என்பதைத் தெளிவாகச் சொல்லுங்கள்",
            title_gu="શું થયું તે સ્પષ્ટપણે જણાવો",
            instruction="Tell NIRNAY in one short line what you need help with  -  everyday travel or device issue, fraud/payment concern, lost phone/document, or urgent safety help.",
            instruction_hi="एक छोटे वाक्य में बताएं कि आपको किस बारे में मदद चाहिए  -  रोज़मर्रा की कोई समस्या, पेमेंट/UPI गड़बड़ी, फोन या दस्तावेज़ गुम होना, या कोई सुरक्षा चिंता।",
            instruction_hinglish="Ek chhoti line me batayein kya madad chahiye  -  koi daily issue, payment/UPI gadbadi, phone/document problem, ya safety concern.",
            instruction_mr="नेमकी काय मदत हवी आहे ते एका छोट्या वाक्यात सांगा.",
            instruction_bn="কী বিষয়ে সাহায্য দরকার তা এক লাইনে স্পষ্ট করে বলুন।",
            instruction_ta="எதில் உதவி தேவை என்பதை ஒரு சிறிய வரியில் தெளிவாகக் கூறுங்கள்.",
            instruction_gu="તમને કઈ બાબતમાં મદદ જોઈએ છે તે એક ટૂંકા વાક્યમાં જણાવો.",
            spoken="Please tell me briefly what happened so I can share the right next steps.",
            spoken_hi="कृपया संक्षेप में बताएं कि क्या हुआ है, ताकि मैं आपको सही अगला कदम बता सकूं।",
            spoken_hinglish="Aap bas short me batayein kya hua hai, main aapko sahi next steps dikhaunga.",
            spoken_mr="कृपया थोडक्यात सांगा काय झाले, म्हणजे मी योग्य पुढची पावले दाखवू शकेन.",
            spoken_bn="অনুগ্রহ করে সংক্ষেপে বলুন কী হয়েছে, তাহলে আমি সঠিক পরবর্তী পদক্ষেপ দেখাতে পারব।",
            spoken_ta="தயவுசெய்து என்ன நடந்தது என்பதைச் சுருக்கமாகக் கூறுங்கள், சரியான அடுத்த கட்டத்தைக் காட்டுகிறேன்.",
            spoken_gu="કૃપા કરીને ટૂંકમાં જણાવો શું થયું છે, જેથી હું યોગ્ય આગળનું પગલું બતાવી શકું.",
            safety_warning="Share details calmly without rushing  -  no sensitive OTP or PIN is needed here.",
            safety_warning_hi="आराम से बात बताएं  -  यहाँ कोई OTP या PIN देने की जरूरत नहीं है।",
            safety_warning_hinglish="Aaram se apni baat likhein ya bolein  -  yahan OTP ya PIN dene ki zaroorat nahi hai.",
            safety_warning_mr="निवांतपणे माहिती सांगा  -  येथे कोणताही OTP किंवा PIN देण्याची गरज नाही.",
            safety_warning_bn="শান্তভাবে তথ্য দিন  -  এখানে কোনো OTP বা PIN দেওয়ার প্রয়োজন নেই।",
            safety_warning_ta="அமைதியாக விவரத்தைச் சொல்லுங்கள்  -  இங்கே OTP அல்லது PIN தேவையில்லை.",
            safety_warning_gu="શાંતિથી વિગત જણાવો  -  અહીં કોઈ OTP કે PIN આપવાની જરૂર નથી.",
            source_info="Unreviewed guidance  -  NIRNAY Triage",
            stuck_alternative="Tap one of the quick options or type your situation in the box below.",
            stuck_alternative_hi="नीचे से विकल्प चुनें या लिखकर बताएं।",
            stuck_alternative_hinglish="Neeche option chunein ya likh kar batayein.",
            stuck_alternative_mr="खालील पर्याय निवडा किंवा लिहून सांगा.",
            stuck_alternative_bn="নিচের অপশন বেছে নিন অথবা লিখে জানান।",
            stuck_alternative_ta="கீழே உள்ள விருப்பத்தைத் தேர்வுசெய்யவும் அல்லது தட்டச்சு செய்யவும்.",
            stuck_alternative_gu="નીચેનો વિકલ્પ પસંદ કરો અથવા ટાઈપ કરીને જણાવો.",
            action_type="guidance",
        ),
        PlaybookStep(
            step_number=2,
            title="Avoid Hasty Steps or Sharing Secrets",
            title_hi="जल्दबाजी न करें और OTP/PIN न बताएं",
            title_hinglish="Jaldbaazi Mat Karein aur OTP/PIN Share na Karein",
            title_mr="घाई करू नका आणि OTP/PIN शेअर करू नका",
            title_bn="তাড়াহুড়ো করবেন না ও OTP/PIN শেয়ার করবেন না",
            title_ta="அவசரப்படாதீர்கள், OTP/PIN பகிராதீர்கள்",
            title_gu="ઉતાવળ ન કરો અને OTP/PIN શેર ન કરો",
            instruction="Never share your OTP, UPI PIN, or password, and avoid resetting your phone before deciding.",
            instruction_hi="कभी भी किसी को OTP, PIN या पासवर्ड न बताएं और बिना सोचे फोन रीसेट न करें।",
            instruction_hinglish="Kisi ko bhi OTP, PIN ya password mat batayein aur bina samjhe phone reset mat karein.",
            instruction_mr="कोणालाही OTP, PIN किंवा पासवर्ड सांगू नका आणि विचार न करता फोन रीसेट करू नका.",
            instruction_bn="কাউকে OTP, PIN বা পাসওয়ার্ড দেবেন না এবং না বুঝে ফোন রিসেট করবেন না।",
            instruction_ta="யாருக்கும் OTP, PIN அல்லது கடவுச்சொல் தராதீர்கள்; அவசரப்பட்டு போனை ரீசெட் செய்யாதீர்கள்.",
            instruction_gu="કોઈને OTP, PIN કે પાસવર્ડ ન આપો અને સમજ્યા વગર ફોન રિસેટ ન કરો.",
            spoken="Do not share any OTP, PIN, or password while we figure out the right step together.",
            spoken_hi="सही कदम तय करते समय किसी को OTP, PIN या पासवर्ड न बताएं।",
            spoken_hinglish="Sahi step decide karte waqt kisi ko OTP, PIN ya password mat batayein.",
            spoken_mr="योग्य पाऊल ठरवताना कोणालाही OTP, PIN किंवा पासवर्ड देऊ नका.",
            spoken_bn="সঠিক পদক্ষেপ ঠিক করার সময় কাউকে OTP, PIN বা পাসওয়ার্ড দেবেন না।",
            spoken_ta="சரியான நடவடிக்கையை எடுக்கும்போது யாருக்கும் OTP, PIN அல்லது கடவுச்சொல் தராதீர்கள்.",
            spoken_gu="યોગ્ય પગલું નક્કી કરતી વખતે કોઈને OTP, PIN કે પાસવર્ડ ન આપો.",
            safety_warning="Pause before acting on unknown callers or links.",
            safety_warning_hi="अज्ञात कॉल या लिंक पर जल्दबाजी में भरोसा न करें।",
            safety_warning_hinglish="Unknown calls ya links par bharosa mat karein.",
            safety_warning_mr="अनोळखी कॉल किंवा लिंकवर घाईने विश्वास ठेवू नका.",
            safety_warning_bn="অজানা কল বা লিঙ্কে তাড়াহুড়ো করে বিশ্বাস করবেন না।",
            safety_warning_ta="தெரியாத அழைப்புகள் அல்லது இணைப்புகளை அவசரப்பட்டு நம்பாதீர்கள்.",
            safety_warning_gu="અજાણ્યા કોલ કે લિંક પર ઉતાવળે વિશ્વાસ ન કરો.",
            source_info="Unreviewed guidance  -  NIRNAY Triage",
            stuck_alternative="Type one short sentence describing the issue below.",
            stuck_alternative_hi="नीचे एक छोटे वाक्य में समस्या लिखें।",
            stuck_alternative_hinglish="Neeche ek line me apni baat likh dein.",
            stuck_alternative_mr="खाली एका छोट्या वाक्यात तुमची समस्या लिहा.",
            stuck_alternative_bn="নিচে একটি ছোট বাক্যে আপনার সমস্যা লিখুন।",
            stuck_alternative_ta="கீழே ஒரு சிறிய வரியில் உங்கள் பிரச்சனையை எழுதுங்கள்.",
            stuck_alternative_gu="નીચે એક ટૂંકા વાક્યમાં તમારી સમસ્યા લખો.",
            action_type="guidance",
        ),
        PlaybookStep(
            step_number=3,
            title="Helpful Reference Contacts",
            title_hi="उपयोगी आधिकारिक संपर्क (केवल संदर्भ हेतु)",
            title_hinglish="Useful Official Contacts (Sirf Zaroorat Par)",
            title_mr="उपयुक्त अधिकृत संपर्क (गरज पडल्यास)",
            title_bn="প্রয়োজনীয় সরকারি যোগাযোগ (শুধুমাত্র প্রয়োজনে)",
            title_ta="பயனுள்ள அதிகாரப்பூர்வ எண்கள் (தேவைப்பட்டால் மட்டும்)",
            title_gu="ઉપયોગી અધિકૃત નંબરો (જરૂર પડ્યે જ)",
            instruction="For reference when needed: 1930 (Cyber Fraud), 14416 (Tele-MANAS mental wellness), 14454 (Tele-Law), 15100 (Legal Aid), and 112 (only for genuine life/safety emergencies).",
            instruction_hi="संदर्भ के लिए: 1930 (साइबर फ्रॉड), 14416 (टेली-मानस मानसिक स्वास्थ्य), 14454 (टेली-लॉ), 15100 (कानूनी सहायता), और 112 (केवल वास्तविक जीवन/सुरक्षा आपात स्थिति में)।",
            instruction_hinglish="Reference ke liye: 1930 (Cyber Fraud), 14416 (Tele-MANAS), 14454 (Tele-Law), 15100 (Legal Aid), aur 112 (sirf sachmuch emergency me).",
            instruction_mr="गरज पडल्यास: 1930 (सायबर फसवणूक), 14416 (टेली-मानस), 14454 (टेली-लॉ), 15100 (कायदेशीर मदत), आणि 112 (फक्त गंभीर आपत्कालीन स्थितीत).",
            instruction_bn="প্রয়োজনে: 1930 (সাইবার প্রতারণা), 14416 (টেলি-মানস), 14454 (টেলি-ল), 15100 (আইনি সহায়তা), এবং 112 (শুধুমাত্র প্রকৃত জীবনহানির ঝুঁকি বা জরুরি অবস্থায়)।",
            instruction_ta="தேவைப்பட்டால்: 1930 (சைபர் மோசடி), 14416 (டெலி-மனஸ்), 14454 (டெலி-லா), 15100 (சட்ட உதவி), மற்றும் 112 (உண்மையான அவசர நிலையில் மட்டும்).",
            instruction_gu="જરૂર પડ્યે: 1930 (સાયબર ફ્રોડ), 14416 (ટેલિ-માનસ), 14454 (ટેલિ-લો), 15100 (કાનૂની મદદ), અને 112 (માત્ર ગંભીર કટોકટીમાં જ).",
            spoken="You can describe your situation below, and only use official numbers if they match your exact issue.",
            spoken_hi="आप नीचे अपनी बात विस्तार से लिखें; आधिकारिक नंबर केवल अपनी वास्तविक समस्या के अनुसार ही उपयोग करें।",
            spoken_hinglish="Aap neeche apni baat likhein; official numbers sirf tab use karein jab issue match kare.",
            spoken_mr="तुम्ही खाली तुमची माहिती लिहू शकता; अधिकृत क्रमांक फक्त गरजेनुसार वापरा.",
            spoken_bn="আপনি নিচে আপনার কথা লিখুন; সরকারি নম্বর শুধু প্রয়োজন অনুযায়ী ব্যবহার করুন।",
            spoken_ta="கீழே உங்கள் நிலையை எழுதுங்கள்; அதிகாரப்பூர்வ எண்களைத் தேவைப்படும்போது மட்டும் பயன்படுத்துங்கள்.",
            spoken_gu="તમે નીચે તમારી વાત લખો; અધિકૃત નંબરો માત્ર જરૂર હોય ત્યારે જ વાપરો.",
            safety_warning="Only use emergency helplines during genuine emergencies.",
            safety_warning_hi="आपातकालीन नंबर केवल वास्तविक आपात स्थिति में ही उपयोग करें।",
            safety_warning_hinglish="Emergency numbers sirf genuine emergency me hi use karein.",
            safety_warning_mr="आपत्कालीन क्रमांक फक्त खऱ्या आपत्कालीन स्थितीतच वापरा.",
            safety_warning_bn="জরুরি নম্বর কেবল প্রকৃত জরুরি অবস্থাতেই ব্যবহার করুন।",
            safety_warning_ta="அவசர எண்களை உண்மையான அவசர நிலைகளில் மட்டுமே பயன்படுத்தவும்.",
            safety_warning_gu="ઇમરજન્સી નંબરો માત્ર સાચી કટોકટીમાં જ વાપરો.",
            source_info="Unreviewed guidance  -  Official India Helplines",
            stuck_alternative="Return home and pick the matching category card.",
            stuck_alternative_hi="होम स्क्रीन पर जाकर सही श्रेणी चुनें।",
            stuck_alternative_hinglish="Home par jaakar sahi category chunein.",
            stuck_alternative_mr="होम स्क्रीनवर जाऊन योग्य श्रेणी निवडा.",
            stuck_alternative_bn="হোম স্ক্রিনে ফিরে গিয়ে সঠিক বিভাগ বেছে নিন।",
            stuck_alternative_ta="முகப்புத் திரைக்குச் சென்று சரியான பிரிவைத் தேர்ந்தெடுக்கவும்.",
            stuck_alternative_gu="હોમ સ્ક્રીન પર જઈને યોગ્ય કેટેગરી પસંદ કરો.",
            action_type="guidance",
        ),
    ],
    sources=[
        SourceReference(
            name="NIRNAY Triage & Official Helpline Reference",
            url="https://112.gov.in",
            last_verified="2026-11-29",
            description="Reference guide for matching official Indian support channels.",
            is_official_gov=True,
        )
    ],
    warnings=["Unreviewed guidance. Only contact emergency services if there is an actual threat to life or safety."],
)


PLAYBOOK_REGISTRY: Dict[IncidentType, VerifiedPlaybook] = {
    IncidentType.ROAD_ACCIDENT: PLAYBOOK_ROAD_ACCIDENT,
    IncidentType.FINANCIAL_FRAUD: PLAYBOOK_FINANCIAL_FRAUD,
    IncidentType.LOST_PHONE: PLAYBOOK_LOST_PHONE,
    IncidentType.DEVICE_LOCKOUT: PLAYBOOK_DEVICE_LOCKOUT,
    IncidentType.CYBER_HARASSMENT: PLAYBOOK_CYBER_HARASSMENT,
    IncidentType.LOST_DOCUMENTS: PLAYBOOK_LOST_DOCUMENTS,
    IncidentType.MEDICAL_EMERGENCY: PLAYBOOK_MEDICAL_EMERGENCY,
    IncidentType.UNKNOWN: PLAYBOOK_UNKNOWN,
}


def get_playbook(incident_type: IncidentType, phone_os: Optional[str] = None) -> Optional[VerifiedPlaybook]:
    if incident_type == IncidentType.LOST_PHONE:
        return _build_playbook_from_json(IncidentType.LOST_PHONE, "phone_theft", phone_os=phone_os)
    return PLAYBOOK_REGISTRY.get(incident_type)
