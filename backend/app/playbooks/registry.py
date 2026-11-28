from typing import Dict, List, Optional
from app.schemas.incident import (
    IncidentType,
    PlaybookStep,
    SourceReference,
)


class VerifiedPlaybook:
    def __init__(
        self,
        incident_type: IncidentType,
        title: str,
        initial_safety_instruction: str,
        ordered_steps: List[PlaybookStep],
        sources: List[SourceReference],
        warnings: List[str]
    ):
        self.incident_type = incident_type
        self.title = title
        self.initial_safety_instruction = initial_safety_instruction
        self.ordered_steps = ordered_steps
        self.sources = sources
        self.warnings = warnings


PLAYBOOK_FINANCIAL_FRAUD = VerifiedPlaybook(
    incident_type=IncidentType.FINANCIAL_FRAUD,
    title="Unauthorized Electronic Transaction & Financial Fraud Guidance",
    initial_safety_instruction="Never share any OTP, UPI PIN, ATM PIN, or banking password with anyone claiming to help or refund your money.",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Immediately Notify Your Bank",
            description="Call your bank's official 24x7 fraud reporting helpline or visit the nearest branch. Under RBI guidelines, notifying the bank within 72 hours limits your customer liability to ZERO.",
            action_type="user_call",
            warning_note="Do not search for customer care numbers on public search engines—use the phone number printed on the back of your debit/credit card or official bank passbook."
        ),
        PlaybookStep(
            step_number=2,
            title="Report to National Cybercrime Helpline 1930",
            description="Call 1930 (Citizen Financial Cyber Fraud Reporting and Management System). Provide the transaction amount, UTR number, and recipient UPI ID/account. Prompt reporting allows law enforcement to freeze funds in the intermediary gateway.",
            action_type="user_call",
            official_helpline="1930",
            portal_url="https://cybercrime.gov.in"
        ),
        PlaybookStep(
            step_number=3,
            title="Lodge Formal Complaint on National Cyber Crime Portal",
            description="File an online financial fraud complaint at cybercrime.gov.in within 24 hours of calling 1930. Keep screenshots of SMS alerts, passbook entries, and transaction IDs ready.",
            action_type="user_web",
            portal_url="https://cybercrime.gov.in"
        ),
        PlaybookStep(
            step_number=4,
            title="Submit Written Dispute Letter with Police Acknowledgment to Bank",
            description="Submit a signed dispute letter citing RBI Circular RBI/2017-18/15 along with your cybercrime acknowledgment slip. Obtain a stamped receiving copy from the branch manager.",
            action_type="user_document",
            warning_note="Banks are mandated by RBI to resolve unauthorized transaction complaints or credit shadow balance within 10 working days."
        )
    ],
    sources=[
        SourceReference(
            name="Reserve Bank of India — Customer Protection (Limiting Liability in Unauthorized Electronic Transactions)",
            url="https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=11040",
            last_verified="2024-11-15",
            description="RBI Notification DBR.No.Leg.BC.78/09.07.005/2017-18 establishing zero customer liability upon prompt notification.",
            is_official_gov=True
        ),
        SourceReference(
            name="National Cyber Crime Reporting Portal (Ministry of Home Affairs, Govt. of India)",
            url="https://cybercrime.gov.in",
            last_verified="2024-11-20",
            description="Official Indian portal for reporting cyber financial frauds, connected to the 1930 helpline and banking nodal officers.",
            is_official_gov=True
        )
    ],
    warnings=[
        "NIRNAY cannot directly block your bank account or reverse transactions. You must contact your bank directly.",
        "Never enter your UPI PIN to 'receive' a refund. Entering a PIN always debits money."
    ]
)


PLAYBOOK_LOST_PHONE = VerifiedPlaybook(
    incident_type=IncidentType.LOST_PHONE,
    title="Lost or Stolen Mobile Device Security & Recovery Guidance",
    initial_safety_instruction="Protect your banking access first. SIM cards can be exploited to intercept OTPs and compromise linked financial accounts.",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Contact Telecom Operator to Block SIM Card",
            description="Immediately call your mobile service provider (Airtel: 121 / 198, Jio: 198, Vi: 199) or visit a local store to deactivate the lost SIM and request a duplicate SIM.",
            action_type="user_call",
            warning_note="Blocking the SIM prevents attackers from resetting passwords using SMS OTPs."
        ),
        PlaybookStep(
            step_number=2,
            title="Unlink UPI and Banking Applications",
            description="Call your bank helpline to temporarily suspend net banking and UPI access tied to the lost phone number.",
            action_type="user_call"
        ),
        PlaybookStep(
            step_number=3,
            title="File a Lost Property Information Report (LDR/e-FIR)",
            description="Register a lost article report on your state police department's citizen web portal or local police station to obtain a stamped copy or General Diary (GD) number.",
            action_type="user_web",
            warning_note="A police complaint number is mandatory to block the device across national telecom networks on CEIR."
        ),
        PlaybookStep(
            step_number=4,
            title="Block Device IMEI on the Central Equipment Identity Register (CEIR)",
            description="Visit ceir.gov.in (Department of Telecommunications). Submit the IMEI numbers, brand, police report number, and identity proof to blacklist the phone across all Indian telecom networks.",
            action_type="user_web",
            portal_url="https://ceir.gov.in"
        )
    ],
    sources=[
        SourceReference(
            name="Central Equipment Identity Register (Department of Telecommunications, Govt. of India)",
            url="https://ceir.gov.in",
            last_verified="2024-11-18",
            description="Official national citizen portal to block and trace lost/stolen mobile phones across all cellular carriers.",
            is_official_gov=True
        ),
        SourceReference(
            name="Telecom Regulatory Authority of India (TRAI) — Consumer Guidelines",
            url="https://www.trai.gov.in",
            last_verified="2024-10-30",
            description="Standard operating procedures for subscriber identity module deactivation and re-issuance.",
            is_official_gov=True
        )
    ],
    warnings=[
        "NIRNAY cannot block your SIM or IMEI. These actions require official verification on CEIR and your telecom provider.",
        "Keep your original phone purchase invoice and IMEI numbers safe for police verification."
    ]
)


PLAYBOOK_ROAD_ACCIDENT = VerifiedPlaybook(
    incident_type=IncidentType.ROAD_ACCIDENT,
    title="Road Incident & Emergency Safety Protocol",
    initial_safety_instruction="If anyone is injured or in immediate danger, call 112 immediately. Move to a safe location away from oncoming traffic.",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Dial Emergency Services (112)",
            description="Call 112 for immediate dispatch of police, ambulance, or highway patrol. Keep the call concise using the NIRNAY Emergency Briefing.",
            action_type="user_call",
            official_helpline="112",
            portal_url="https://112.gov.in"
        ),
        PlaybookStep(
            step_number=2,
            title="Assess Safety and Immediate Hazards",
            description="Check for vehicle fires, fuel leaks, or fallen electrical cables. Do not move severely injured persons unless there is an immediate danger of fire or explosion.",
            action_type="guidance"
        ),
        PlaybookStep(
            step_number=3,
            title="Understand Good Samaritan Protection",
            description="Under Section 134A of the Motor Vehicles (Amendment) Act, 2019, any citizen assisting an accident victim is legally protected from civil or criminal liability, harassment by police, or forced hospital payment.",
            action_type="guidance"
        ),
        PlaybookStep(
            step_number=4,
            title="Record Factual Information Once Safe",
            description="Document the location, vehicles involved, registration numbers, and time. Do not engage in confrontations.",
            action_type="guidance"
        )
    ],
    sources=[
        SourceReference(
            name="Emergency Response Support System (ERSS - 112, Ministry of Home Affairs)",
            url="https://112.gov.in",
            last_verified="2024-11-10",
            description="Single pan-India emergency number for police, fire, ambulance, and disaster response.",
            is_official_gov=True
        ),
        SourceReference(
            name="Ministry of Road Transport and Highways — Good Samaritan Law (MV Amendment Act 2019)",
            url="https://morth.nic.in",
            last_verified="2024-11-01",
            description="Section 134A statutory protections for individuals rendering emergency medical or non-medical assistance to road accident victims.",
            is_official_gov=True
        )
    ],
    warnings=[
        "Do not provide medical treatment beyond basic first aid unless trained.",
        "NIRNAY does not automatically dispatch an ambulance or police. You must dial 112."
    ]
)


PLAYBOOK_REGISTRY: Dict[IncidentType, VerifiedPlaybook] = {
    IncidentType.FINANCIAL_FRAUD: PLAYBOOK_FINANCIAL_FRAUD,
    IncidentType.LOST_PHONE: PLAYBOOK_LOST_PHONE,
    IncidentType.ROAD_ACCIDENT: PLAYBOOK_ROAD_ACCIDENT,
}


def get_playbook(incident_type: IncidentType) -> Optional[VerifiedPlaybook]:
    return PLAYBOOK_REGISTRY.get(incident_type)
