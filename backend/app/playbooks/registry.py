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
        title_hi: str,
        initial_safety_instruction: str,
        initial_safety_instruction_hi: str,
        ordered_steps: List[PlaybookStep],
        sources: List[SourceReference],
        warnings: List[str]
    ):
        self.incident_type = incident_type
        self.title = title
        self.title_hi = title_hi
        self.initial_safety_instruction = initial_safety_instruction
        self.initial_safety_instruction_hi = initial_safety_instruction_hi
        self.ordered_steps = ordered_steps
        self.sources = sources
        self.warnings = warnings


PLAYBOOK_ROAD_ACCIDENT = VerifiedPlaybook(
    incident_type=IncidentType.ROAD_ACCIDENT,
    title="Road Incident & Emergency Safety Protocol",
    title_hi="सड़क दुर्घटना एवं आपातकालीन सुरक्षा प्रोटोकॉल",
    initial_safety_instruction="If anyone is in immediate danger, call 112 now. Move to a safe location away from moving traffic.",
    initial_safety_instruction_hi="यदि कोई खतरे में है, तो तुरंत 112 पर कॉल करें। चलते ट्रैफिक से दूर सुरक्षित जगह पर जाएं।",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Call Emergency Services (112)",
            title_hi="112 पर कॉल करें",
            instruction="Call 112 immediately. State your exact location and the condition of the injured.",
            instruction_hi="112 पर कॉल करें। जगह बताइए और घायल की हालत बताइए।",
            safety_warning="Do not move the injured person unnecessarily.",
            safety_warning_hi="घायल को बेवजह न हिलाएँ",
            source_info="Source: 112.gov.in · Verified Nov 2024",
            stuck_alternative="If you cannot speak, tap the 112 button above and put it on speaker, or ask a passerby to dial 112.",
            stuck_alternative_hi="यदि आप बात करने में असमर्थ हैं, तो ऊपर 'Call 112' दबाएं और स्पीकर पर रखें, या किसी राहगीर से कहें।",
            action_type="user_call",
            official_helpline="112",
            portal_url="https://112.gov.in"
        ),
        PlaybookStep(
            step_number=2,
            title="Clear Hazards & Ensure Safety",
            title_hi="खतरे से दूर रहें और सुरक्षा सुनिश्चित करें",
            instruction="Move away from oncoming traffic. Check for fuel leaks, fire, or exposed electrical wires.",
            instruction_hi="चलते ट्रैफिक से दूर हटें। तेल रिसाव, आग या टूटे बिजली के तारों की जांच करें।",
            safety_warning="Switch on vehicle hazard lights to warn oncoming vehicles.",
            safety_warning_hi="पीछे से आ रहे वाहनों को सचेत करने के लिए खतरे की बत्तियाँ (Hazard Lights) जलाएँ।",
            source_info="Source: MoRTH Safety Protocol · Verified Nov 2024",
            stuck_alternative="If traffic is heavy, step onto the pedestrian footpath or behind highway barricades.",
            stuck_alternative_hi="यदि ट्रैफिक तेज है, तो फुटपाथ या हाईवे बैरिकेड के पीछे सुरक्षित खड़े हों।",
            action_type="guidance"
        ),
        PlaybookStep(
            step_number=3,
            title="Good Samaritan Legal Protection",
            title_hi="गुड सेमेरिटन कानून के तहत आपका संरक्षण",
            instruction="Under Section 134A of the Motor Vehicles Act, you cannot be detained, harassed, or forced to pay hospital admission charges.",
            instruction_hi="मोटर वाहन अधिनियम की धारा 134A के तहत, मदद करने वाले किसी भी नागरिक से पुलिस पूछताछ या अस्पताल शुल्क के लिए दबाव नहीं डाला जा सकता।",
            safety_warning="You are not legally obligated to be an eyewitness or stay at the hospital.",
            safety_warning_hi="आप पर प्रत्यक्षदर्शी बनने या अस्पताल में रुके रहने का कोई कानूनी दबाव नहीं है।",
            source_info="Source: Supreme Court Guidelines & Section 134A · Verified Nov 2024",
            stuck_alternative="If questioned aggressively, politely state: 'I am assisting under the Good Samaritan Law Section 134A.'",
            stuck_alternative_hi="यदि कोई दबाव बनाए, तो विनम्रता से कहें: 'मैं गुड सेमेरिटन कानून धारा 134A के तहत मदद कर रहा हूँ।'",
            action_type="guidance"
        ),
        PlaybookStep(
            step_number=4,
            title="Record Basic Facts & Evidence",
            title_hi="तथ्य और वाहन विवरण नोट करें",
            instruction="Note vehicle registration numbers, time, and take photographs of the scene only when completely safe.",
            instruction_hi="वाहनों के नंबर और समय नोट करें। सुरक्षित होने पर ही घटनास्थल की तस्वीरें लें।",
            safety_warning="Do not enter into any verbal or physical altercation at the spot.",
            safety_warning_hi="घटनास्थल पर किसी से भी वाद-विवाद या टकराव में न उलझें।",
            source_info="Source: National Crime Records Bureau · Verified Nov 2024",
            stuck_alternative="If photos cannot be taken, mentally memorize the vehicle color, make, and last 4 registration digits.",
            stuck_alternative_hi="यदि फोटो नहीं ले सकते, तो वाहन का रंग, मॉडल और नंबर के अंतिम 4 अंक याद रख लें।",
            action_type="guidance"
        )
    ],
    sources=[
        SourceReference(
            name="Emergency Response Support System (ERSS - 112)",
            url="https://112.gov.in",
            last_verified="2024-11-10",
            description="Single pan-India emergency number for police, fire, ambulance, and disaster response.",
            is_official_gov=True
        ),
        SourceReference(
            name="Ministry of Road Transport and Highways — Good Samaritan Law",
            url="https://morth.nic.in",
            last_verified="2024-11-01",
            description="Section 134A statutory protections for citizens rendering emergency assistance to road accident victims.",
            is_official_gov=True
        )
    ],
    warnings=[
        "Do not provide medical treatment beyond basic first aid unless trained.",
        "NIRNAY does not automatically dispatch emergency vehicles. You must dial 112."
    ]
)


PLAYBOOK_FINANCIAL_FRAUD = VerifiedPlaybook(
    incident_type=IncidentType.FINANCIAL_FRAUD,
    title="Unauthorized Electronic Transaction & Financial Fraud Guidance",
    title_hi="अनधिकृत वित्तीय लेनदेन एवं साइबर धोखाधड़ी मार्गदर्शन",
    initial_safety_instruction="Never share any OTP, UPI PIN, ATM PIN, or banking password with anyone claiming to help or refund your money.",
    initial_safety_instruction_hi="पैसे वापस दिलाने का दावा करने वाले किसी भी व्यक्ति के साथ कभी भी अपना OTP या UPI PIN साझा न करें।",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Immediately Notify Your Bank",
            title_hi="तुरंत अपने बैंक को सूचित करें",
            instruction="Call your bank's 24x7 fraud helpline to freeze your account. Reporting within 72 hours limits customer liability to ZERO under RBI rules.",
            instruction_hi="अपने बैंक की 24x7 हेल्पलाइन पर कॉल करके खाता और कार्ड ब्लॉक कराएं। RBI के अनुसार 72 घंटे में सूचना देने पर आपकी देनदारी शून्य हो जाती है।",
            safety_warning="Never enter your UPI PIN to receive money. Entering PIN always debits funds.",
            safety_warning_hi="पैसे प्राप्त करने के लिए कभी UPI PIN न डालें। PIN डालने से हमेशा पैसा कटता है।",
            source_info="Source: RBI Circular RBI/2017-18/15 · Verified Nov 2024",
            stuck_alternative="If the phone helpline is unreachable, use your official mobile banking app to toggle off UPI/Card transactions or visit the branch.",
            stuck_alternative_hi="यदि हेल्पलाइन व्यस्त है, तो मोबाइल ऐप में जाकर तुरंत UPI व कार्ड ट्रांजेक्शन बंद (Disable) करें या पास की शाखा में जाएं।",
            action_type="user_call",
            portal_url="https://www.rbi.org.in"
        ),
        PlaybookStep(
            step_number=2,
            title="Call National Cybercrime Helpline 1930",
            title_hi="राष्ट्रीय साइबर अपराध हेल्पलाइन 1930 पर कॉल करें",
            instruction="Dial 1930 immediately with your transaction UTR reference to freeze the suspect wallet before money leaves the banking system.",
            instruction_hi="1930 पर तुरंत कॉल करके UTR नंबर दें। इससे संदिग्ध खाते में पैसा तुरंत फ्रीज (Freeze) कर दिया जाता है।",
            safety_warning="The first 2 to 3 hours ('Golden Hours') are crucial to stop money transfers.",
            safety_warning_hi="धोखाधड़ी के पहले 2-3 घंटे ('गोल्डन आवर्स') पैसा रोकने के लिए सबसे अहम होते हैं।",
            source_info="Source: I4C, Ministry of Home Affairs · Verified Nov 2024",
            stuck_alternative="If 1930 is busy, immediately log on to cybercrime.gov.in and file a financial fraud report directly.",
            stuck_alternative_hi="यदि 1930 लाइन व्यस्त है, तो सीधे cybercrime.gov.in पर जाकर वित्तीय शिकायत दर्ज करें।",
            action_type="user_call",
            official_helpline="1930",
            portal_url="https://cybercrime.gov.in"
        ),
        PlaybookStep(
            step_number=3,
            title="Lodge Online Complaint on cybercrime.gov.in",
            title_hi="cybercrime.gov.in पर ऑनलाइन शिकायत दर्ज करें",
            instruction="File an online financial fraud complaint on cybercrime.gov.in within 24 hours. Keep SMS alerts and bank statements ready.",
            instruction_hi="cybercrime.gov.in पर 24 घंटे के अंदर शिकायत दर्ज करें। SMS और बैंक स्टेटमेंट तैयार रखें।",
            safety_warning="Save the acknowledgment PDF/number—it is mandatory for bank chargebacks.",
            safety_warning_hi="शिकायत की पावती संख्या (Acknowledgment Number) सुरक्षित रखें—यह बैंक रिफंड के लिए जरूरी है।",
            source_info="Source: National Cyber Crime Portal · Verified Nov 2024",
            stuck_alternative="Visit your local Cyber Crime Police Station or Citizen Service Center (CSC) to submit the online report.",
            stuck_alternative_hi="पास के साइबर क्राइम पुलिस स्टेशन या जन सेवा केंद्र (CSC) जाकर ऑनलाइन शिकायत दर्ज कराएं।",
            action_type="user_web",
            portal_url="https://cybercrime.gov.in"
        ),
        PlaybookStep(
            step_number=4,
            title="Submit Written Dispute Letter with Acknowledgment",
            title_hi="बैंक शाखा में औपचारिक विवाद पत्र जमा करें",
            instruction="Generate the official RBI Limited Liability Dispute Letter using NIRNAY and submit a stamped copy to your branch manager.",
            instruction_hi="NIRNAY द्वारा तैयार औपचारिक बैंक विवाद पत्र डाउनलोड करें और अपनी बैंक शाखा में पावती (Receiving) के साथ जमा करें।",
            safety_warning="Banks are mandated by RBI to resolve unauthorized transaction complaints within 10 working days.",
            safety_warning_hi="RBI के अनुसार बैंक 10 कार्यदिवसों के भीतर अनधिकृत लेनदेन का निपटारा करने के लिए बाध्य हैं।",
            source_info="Source: RBI Notification DBR.No.Leg.BC.78/09.07.005/2017-18 · Verified Nov 2024",
            stuck_alternative="Send an email to the bank's Principal Nodal Officer (PNO) attaching your cybercrime report if the branch delays.",
            stuck_alternative_hi="यदि शाखा आनाकानी करे, तो बैंक के नोडल अधिकारी (PNO) को ईमेल द्वारा शिकायत भेजें।",
            action_type="user_document"
        )
    ],
    sources=[
        SourceReference(
            name="Reserve Bank of India — Customer Protection (Limiting Liability)",
            url="https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=11040",
            last_verified="2024-11-15",
            description="RBI Notification establishing zero customer liability upon prompt notification within 72 hours.",
            is_official_gov=True
        ),
        SourceReference(
            name="National Cyber Crime Reporting Portal (MHA)",
            url="https://cybercrime.gov.in",
            last_verified="2024-11-20",
            description="Official Indian portal for reporting cyber financial frauds, connected to 1930 and bank nodal officers.",
            is_official_gov=True
        )
    ],
    warnings=[
        "NIRNAY cannot directly block your bank account or reverse transactions. You must contact your bank directly.",
        "Never enter your UPI PIN to 'receive' a refund."
    ]
)


PLAYBOOK_LOST_PHONE = VerifiedPlaybook(
    incident_type=IncidentType.LOST_PHONE,
    title="Lost or Stolen Mobile Device Security & Recovery Guidance",
    title_hi="खोया या चोरी हुआ मोबाइल डिवाइस सुरक्षा एवं रिकवरी",
    initial_safety_instruction="Protect your banking access first. SIM cards can be exploited to intercept OTPs and access linked financial accounts.",
    initial_safety_instruction_hi="सबसे पहले अपनी बैंकिंग सुरक्षा सुनिश्चित करें। सिम कार्ड से OTP चुराकर बैंक खातों में सेंध लगाई जा सकती है।",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Deactivate Lost SIM Card",
            title_hi="खोया हुआ सिम तुरंत ब्लॉक करें",
            instruction="Call your mobile network operator immediately (Airtel: 121, Jio: 198, Vi: 199) or visit a store to deactivate your SIM card.",
            instruction_hi="अपने मोबाइल नेटवर्क ऑपरेटर (Airtel: 121, Jio: 198, Vi: 199) को कॉल करके तुरंत सिम ब्लॉक करवाएं।",
            safety_warning="Blocking the SIM stops attackers from receiving banking OTPs and resetting your passwords.",
            safety_warning_hi="सिम ब्लॉक करने से कोई भी आपके बैंक OTP और पासवर्ड रीसेट नहीं कर पाएगा।",
            source_info="Source: DoT Telecom Consumer Protocol · Verified Nov 2024",
            stuck_alternative="Visit any nearby official retailer or company brand store with your Aadhaar card to block and re-issue the SIM.",
            stuck_alternative_hi="पास के किसी भी आधिकारिक मोबाइल स्टोर पर आधार कार्ड ले जाकर सिम ब्लॉक करवाकर नया सिम लें।",
            action_type="user_call"
        ),
        PlaybookStep(
            step_number=2,
            title="Unlink UPI and Banking Apps",
            title_hi="UPI और नेट बैंकिंग को अस्थायी रूप से रोकें",
            instruction="Contact your bank or use alternate devices to suspend mobile banking linked to this phone number.",
            instruction_hi="बैंक से संपर्क कर उस नंबर से जुड़े UPI व मोबाइल बैंकिंग एक्सेस को अस्थायी रूप से बंद करवाएं।",
            safety_warning="Change your Google/Apple account passwords from a desktop or family member's phone.",
            safety_warning_hi="किसी अन्य फोन या कंप्यूटर से तुरंत अपने गूगल/एप्पल खाते का पासवर्ड बदलें।",
            source_info="Source: NPCI Guidelines · Verified Nov 2024",
            stuck_alternative="Use another phone to call your bank's IVR number and select 'Block Digital Banking Services'.",
            stuck_alternative_hi="किसी दूसरे फोन से अपने बैंक के IVR पर कॉल करें और 'डिजिटल बैंकिंग ब्लॉक करें' विकल्प चुनें।",
            action_type="user_call"
        ),
        PlaybookStep(
            step_number=3,
            title="File Police Lost Report (e-FIR / LDR)",
            title_hi="ऑनलाइन पुलिस लॉस्ट रिपोर्ट (e-FIR / LDR) दर्ज करें",
            instruction="Register a lost property complaint on your state police portal to obtain a General Diary (GD) / complaint number.",
            instruction_hi="अपने राज्य के पुलिस पोर्टल पर 'खोया सामान' रिपोर्ट दर्ज करें और GD संख्या प्राप्त करें।",
            safety_warning="A police complaint number is mandatory to block the device across national telecom networks on CEIR.",
            safety_warning_hi="CEIR पर देश भर में फोन को ब्लैकलिस्ट करने के लिए पुलिस शिकायत संख्या अनिवार्य है।",
            source_info="Source: State Police Citizen Portals · Verified Nov 2024",
            stuck_alternative="Visit the nearest local police station and ask the duty officer to make a General Diary (GD) entry for lost article.",
            stuck_alternative_hi="पास के थाने जाकर ड्यूटी अफसर से 'गुमशुदगी' (GD Entry) दर्ज करने का अनुरोध करें।",
            action_type="user_web"
        ),
        PlaybookStep(
            step_number=4,
            title="Block IMEI on Central Equipment Identity Register (CEIR)",
            title_hi="CEIR पोर्टल पर फोन का IMEI ब्लॉक करें",
            instruction="Visit ceir.gov.in and submit your IMEI with police report number to block device access across all Indian networks.",
            instruction_hi="ceir.gov.in पर जाकर IMEI और पुलिस रिपोर्ट नंबर दर्ज करें ताकि पूरे भारत में फोन का नेटवर्क ब्लॉक हो सके।",
            safety_warning="Once blocked, the phone becomes unusable even if someone inserts another SIM card.",
            safety_warning_hi="ब्लॉक होने के बाद कोई दूसरा सिम डालने पर भी फोन काम नहीं करेगा।",
            source_info="Source: ceir.gov.in (Department of Telecommunications) · Verified Nov 2024",
            stuck_alternative="Find your IMEI number printed on the original phone purchase bill or the device packaging box.",
            stuck_alternative_hi="फोन का 15 अंकों का IMEI नंबर मूल बिल या डिब्बे पर देखें।",
            action_type="user_web",
            portal_url="https://ceir.gov.in"
        )
    ],
    sources=[
        SourceReference(
            name="Central Equipment Identity Register (DoT)",
            url="https://ceir.gov.in",
            last_verified="2024-11-18",
            description="Official national citizen portal to block and trace lost/stolen mobile phones across all cellular carriers.",
            is_official_gov=True
        ),
        SourceReference(
            name="Telecom Regulatory Authority of India (TRAI)",
            url="https://www.trai.gov.in",
            last_verified="2024-10-30",
            description="Consumer regulations for subscriber identity module deactivation and protection.",
            is_official_gov=True
        )
    ],
    warnings=[
        "NIRNAY cannot block your SIM or IMEI. These actions require official verification on CEIR and your telecom provider.",
        "Keep your original phone invoice and IMEI numbers safe for police verification."
    ]
)


PLAYBOOK_REGISTRY: Dict[IncidentType, VerifiedPlaybook] = {
    IncidentType.ROAD_ACCIDENT: PLAYBOOK_ROAD_ACCIDENT,
    IncidentType.FINANCIAL_FRAUD: PLAYBOOK_FINANCIAL_FRAUD,
    IncidentType.LOST_PHONE: PLAYBOOK_LOST_PHONE,
}


def get_playbook(incident_type: IncidentType) -> Optional[VerifiedPlaybook]:
    return PLAYBOOK_REGISTRY.get(incident_type)
