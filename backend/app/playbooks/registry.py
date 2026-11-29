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
    title="Road Incident & Emergency Protocol",
    title_hi="सड़क दुर्घटना एवं आपातकालीन सुरक्षा प्रोटोकॉल",
    initial_safety_instruction="If anyone is in immediate danger, call 112 now. Move away from traffic.",
    initial_safety_instruction_hi="यदि कोई खतरे में है, तो तुरंत 112 पर कॉल करें। चलते ट्रैफिक से दूर सुरक्षित जगह पर जाएं।",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Call Emergency Services (112)",
            title_hi="112 पर कॉल करें",
            title_mr="112 वर कॉल करा",
            title_bn="112 নম্বরে কল করুন",
            title_ta="112-ஐ அழைக்கவும்",
            instruction="Call 112 immediately. State your exact location and condition of the injured.",
            instruction_hi="112 पर कॉल करें। जगह बताइए और घायल की हालत बताइए।",
            instruction_mr="तात्काळ 112 वर कॉल करा. आपले अचूक स्थान आणि जखमींची स्थिती सांगा.",
            instruction_bn="অবিলম্বে 112 নম্বরে কল করুন। আপনার অবস্থান এবং আহত ব্যক্তির অবস্থা জানান।",
            instruction_ta="உடனடியாக 112-ஐ அழைக்கவும். உங்கள் இருப்பிடம் மற்றும் காயம் அடைந்தவர்களின் நிலையை கூறவும்.",
            safety_warning="Do not move the injured person unnecessarily.",
            safety_warning_hi="घायल को बेवजह न हिलाएँ",
            safety_warning_mr="जखमी व्यक्तीला विनाकारण हलवू नका",
            safety_warning_bn="আহত ব্যক্তিকে অকারণে স্থানান্তরিত করবেন না",
            safety_warning_ta="காயமடைந்த நபரை தேவையின்றி அசைக்க வேண்டாம்",
            call_label="Call 112",
            call_number="112",
            source_info="Source: 112.gov.in · Verified Nov 2024",
            stuck_alternative="If you cannot speak, tap Call 112 and keep it on speaker, or ask a passerby to call.",
            stuck_alternative_hi="यदि आप बात करने में असमर्थ हैं, तो ऊपर 'Call 112' दबाएं और स्पीकर पर रखें, या किसी राहगीर से कहें।",
            action_type="user_call",
            official_helpline="112",
            portal_url="https://112.gov.in"
        ),
        PlaybookStep(
            step_number=2,
            title="Clear Hazards & Ensure Safety",
            title_hi="खतरे से दूर रहें और सुरक्षा सुनिश्चित करें",
            title_mr="धोक्यापासून दूर राहा आणि सुरक्षितता पाळा",
            title_bn="বিপদ থেকে দূরে থাকুন এবং সুরক্ষা নিশ্চিত করুন",
            title_ta="ஆபத்துகளில் இருந்து விலகி பாதுகாப்பை உறுதி செய்யவும்",
            instruction="Move away from oncoming traffic. Check for fuel leaks, fire, or exposed electrical wires.",
            instruction_hi="चलते ट्रैफिक से दूर हटें। तेल रिसाव, आग या टूटे बिजली के तारों की जांच करें।",
            instruction_mr="चालू वाहतुकीपासून दूर व्हा. इंधन गळती, आग किंवा तुटलेल्या विजेच्या तारा तपासा.",
            instruction_bn="যানবাহন চলাচল থেকে দূরে সরুন। জ্বালানি ফুটো, আগুন বা বৈদ্যুতিক তার পরীক্ষা করুন।",
            instruction_ta="போக்குவரத்திலிருந்து விலகி பாதுகாப்பாக செல்லவும். எரிபொருள் கசிவு அல்லது தீ இருக்கிறதா என்று பார்க்கவும்.",
            safety_warning="Switch on vehicle hazard lights to warn oncoming vehicles.",
            safety_warning_hi="पीछे से आ रहे वाहनों को सचेत करने के लिए खतरे की बत्तियाँ (Hazard Lights) जलाएँ।",
            safety_warning_mr="मागील वाहनांना सावध करण्यासाठी हॅझार्ड लाइट्स चालू करा.",
            safety_warning_bn="পেছনের যানবাহনকে সতর্ক করতে হ্যাজার্ড লাইট জ্বালান।",
            safety_warning_ta="பின்னால் வரும் வாகனங்களை எச்சரிக்க அபாய விளக்குகளை (Hazard Lights) ஒளிரச் செய்யவும்.",
            source_info="Source: MoRTH Protocol · Verified Nov 2024",
            stuck_alternative="If traffic is heavy, step onto the pedestrian footpath or behind highway barricades.",
            stuck_alternative_hi="यदि ट्रैफिक तेज है, तो फुटपाथ या हाईवे बैरिकेड के पीछे सुरक्षित खड़े हों।",
            action_type="guidance"
        ),
        PlaybookStep(
            step_number=3,
            title="Good Samaritan Legal Protection",
            title_hi="गुड सेमेरिटन कानून के तहत आपका संरक्षण",
            title_mr="गुड समॅरिटन कायद्यांतर्गत आपले संरक्षण",
            title_bn="গুড সামারিটান আইনের অধীনে সুরক্ষা",
            title_ta="நல்ல சமாரியன் சட்டப் பாதுகாப்பு",
            instruction="Under Section 134A of the Motor Vehicles Act, you cannot be detained, harassed, or forced to pay hospital admission charges.",
            instruction_hi="मोटर वाहन अधिनियम की धारा 134A के तहत, मदद करने वाले किसी भी नागरिक से पुलिस पूछताछ या अस्पताल शुल्क के लिए दबाव नहीं डाला जा सकता।",
            instruction_mr="मोटार वाहन कायदा कलम 134A नुसार, मदत करणाऱ्या नागरिकावर कोणतीही कायदेशीर सक्ती किंवा हॉस्पिटल बिल भरण्याचा दबाव टाकता येत नाही.",
            instruction_bn="মোটর যানবাহন আইনের 134A ধারা অনুযায়ী, সাহায্যকারী কোনো নাগরিককে হয়রানি বা হাসপাতালের খরচ দিতে বাধ্য করা যাবে না।",
            instruction_ta="மோட்டார் வாகன சட்டம் பிரிவு 134A-இன் கீழ், உதவி செய்யும் எந்த குடிமகனையும் போலீஸ் துன்புறுத்தவோ மருத்துவமனை கட்டணம் செலுத்த வற்புறுத்தவோ முடியாது.",
            safety_warning="You are not legally obligated to be an eyewitness or stay at the hospital.",
            safety_warning_hi="आप पर प्रत्यक्षदर्शी बनने या अस्पताल में रुके रहने का कोई कानूनी दबाव नहीं है।",
            safety_warning_mr="तुम्हाला साक्षीदार बनण्याची किंवा रुग्णालयात थांबण्याची सक्ती नाही.",
            safety_warning_bn="আপনি প্রত্যক্ষদর্শী হতে বা হাসপাতালে থাকতে আইনত বাধ্য নন।",
            safety_warning_ta="சாட்சியாக இருக்கவோ மருத்துவமனையில் காத்திருக்கவோ நீங்கள் சட்டப்படி கடமைப்பட்டவர் அல்ல.",
            source_info="Source: Supreme Court Guidelines & Section 134A · Verified Nov 2024",
            stuck_alternative="Politely state: 'I am helping under the Good Samaritan Law Section 134A.'",
            stuck_alternative_hi="यदि कोई दबाव बनाए, तो विनम्रता से कहें: 'मैं गुड सेमेरिटन कानून धारा 134A के तहत मदद कर रहा हूँ।'",
            action_type="guidance"
        ),
        PlaybookStep(
            step_number=4,
            title="Record Basic Facts & Evidence",
            title_hi="तथ्य और वाहन विवरण नोट करें",
            title_mr="तथ्ये आणि वाहनाचा तपशील नोंदवा",
            title_bn="তথ্য ও গাড়ির নম্বর লিখে রাখুন",
            title_ta="விவரங்கள் மற்றும் வாகன எண்களை குறித்துக்கொள்ளவும்",
            instruction="Note vehicle registration numbers, time, and take photographs only when completely safe.",
            instruction_hi="वाहनों के नंबर और समय नोट करें। सुरक्षित होने पर ही घटनास्थल की तस्वीरें लें।",
            instruction_mr="वाहनांचे क्रमांक आणि वेळ नोंदवा. पूर्णपणे सुरक्षित असतानाच फोटो घ्या.",
            instruction_bn="গাড়ির নম্বর এবং সময় লিখে রাখুন। সম্পূর্ণ নিরাপদ হলে ছবি তুলুন।",
            instruction_ta="வாகன எண்கள் மற்றும் நேரத்தைக் குறித்துக்கொள்ளவும். பாதுகாப்பாக இருந்தால் மட்டுமே புகைப்படம் எடுக்கவும்.",
            safety_warning="Do not enter into any verbal or physical altercation at the spot.",
            safety_warning_hi="घटनास्थल पर किसी से भी वाद-विवाद या टकराव में न उलझें।",
            safety_warning_mr="घटनास्थळी कोणाशीही वाद किंवा भांडण करू नका.",
            safety_warning_bn="ঘটনাস্থলে কোনো তর্কবিতর্কে জড়াবেন না।",
            safety_warning_ta="சம்பவ இடத்தில் எந்த வாக்குவாதத்திலும் ஈடுபட வேண்டாம்.",
            source_info="Source: NCRB Citizen Safety · Verified Nov 2024",
            stuck_alternative="Mentally memorize vehicle color, make, and last 4 registration digits.",
            stuck_alternative_hi="यदि फोटो नहीं ले सकते, तो वाहन का रंग, मॉडल और नंबर के अंतिम 4 अंक याद रख लें।",
            action_type="guidance"
        )
    ],
    sources=[
        SourceReference(
            name="Emergency Response Support System (ERSS - 112)",
            url="https://112.gov.in",
            last_verified="2024-11-10",
            description="Single pan-India emergency helpline for police, fire, and medical dispatch.",
            is_official_gov=True
        )
    ],
    warnings=["NIRNAY does not automatically dispatch emergency vehicles. You must dial 112."]
)


PLAYBOOK_FINANCIAL_FRAUD = VerifiedPlaybook(
    incident_type=IncidentType.FINANCIAL_FRAUD,
    title="Unauthorized Financial Transaction & Fraud Guidance",
    title_hi="अनधिकृत वित्तीय लेनदेन एवं साइबर धोखाधड़ी मार्गदर्शन",
    initial_safety_instruction="Never share any OTP, UPI PIN, or net banking password.",
    initial_safety_instruction_hi="पैसे वापस दिलाने का दावा करने वाले किसी भी व्यक्ति के साथ कभी भी अपना OTP या UPI PIN साझा न करें।",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Immediately Notify Your Bank",
            title_hi="बैंक को तुरंत सूचित करें",
            title_mr="बँकेला तात्काळ कळवा",
            title_bn="অবিলম্বে ব্যাংকে জানান",
            title_ta="வங்கிக்கு உடனடியாக தெரிவிக்கவும்",
            instruction="Call your bank's 24x7 fraud helpline to freeze your account. Reporting within 72 hours limits customer liability to ZERO under RBI rules.",
            instruction_hi="अपने बैंक की 24x7 हेल्पलाइन पर कॉल करके खाता और कार्ड ब्लॉक कराएं। RBI के अनुसार 72 घंटे में सूचना देने पर आपकी देनदारी शून्य हो जाती है।",
            instruction_mr="आपल्या बँकेच्या 24x7 हेल्पलाइनवर कॉल करून खाते व कार्ड त्वरित ब्लॉक करा. RBI नियमानुसार 72 तासांत तक्रार केल्यास आपली जबाबदारी शून्य होते.",
            instruction_bn="আপনার ব্যাংকের হেল্পলাইনে কল করে অ্যাকাউন্ট ও কার্ড ব্লক করুন। আরবিআই নিয়ম অনুযায়ী ৭২ ঘণ্টার মধ্যে জানালে কোনো দায় থাকে না।",
            instruction_ta="உங்கள் வங்கியின் உதவி எண்ணை அழைத்து கணக்கையும் அட்டையையும் முடக்கவும். 72 மணி நேரத்திற்குள் தெரிவித்தால் உங்கள் பொறுப்பு பூஜ்ஜியம்.",
            safety_warning="Never enter your UPI PIN to receive money. Entering PIN always debits funds.",
            safety_warning_hi="पैसे प्राप्त करने के लिए कभी UPI PIN न डालें। PIN डालने से हमेशा पैसा कटता है।",
            safety_warning_mr="पैसे मिळवण्यासाठी कधीही UPI PIN टाकू नका. PIN टाकल्याने खात्यातून पैसे कापले जातात.",
            safety_warning_bn="টাকা পাওয়ার জন্য কখনো UPI PIN দেবেন না। PIN দিলে টাকা কেটে যায়।",
            safety_warning_ta="பணம் பெற UPI PIN போட வேண்டாம். PIN போட்டால் பணம் கழிக்கப்படும்.",
            call_label="Call Bank Helpline",
            call_number="",
            source_info="Source: RBI Circular RBI/2017-18/15 · Verified Nov 2024",
            stuck_alternative="Use your official mobile banking app to toggle off UPI & card transactions immediately.",
            stuck_alternative_hi="मोबाइल ऐप में जाकर तुरंत UPI व कार्ड ट्रांजेक्शन बंद (Disable) करें या शाखा में जाएं।",
            action_type="user_call"
        ),
        PlaybookStep(
            step_number=2,
            title="Call National Cybercrime Helpline 1930",
            title_hi="1930 पर कॉल करें",
            title_mr="1930 वर कॉल करा",
            title_bn="1930 নম্বরে কল করুন",
            title_ta="1930-ஐ அழைக்கவும்",
            instruction="Dial 1930 immediately with your transaction UTR reference to freeze the suspect wallet before money leaves the banking system.",
            instruction_hi="1930 पर तुरंत कॉल करके UTR नंबर दें। इससे संदिग्ध खाते में पैसा तुरंत फ्रीज (Freeze) कर दिया जाता है।",
            instruction_mr="तात्काळ 1930 वर कॉल करून व्यवहाराचा UTR क्रमांक द्या. यामुळे संशयित खात्यातील पैसे लगेच फ्रीझ केले जातात.",
            instruction_bn="অবিলম্বে 1930 নম্বরে কল করে লেনদেনের UTR নম্বর দিন। এতে অপরাধীর অ্যাকাউন্টে টাকা আটকে দেওয়া যায়।",
            instruction_ta="உடனடியாக 1930 எண்ணை அழைத்து UTR எண்ணைக் கூறவும். இதனால் பணம் உடனடியாக முடக்கப்படும்.",
            safety_warning="The first 2 to 3 hours ('Golden Hours') are crucial to stop money transfers.",
            safety_warning_hi="धोखाधड़ी के पहले 2-3 घंटे ('गोल्डन आवर्स') पैसा रोकने के लिए सबसे अहम होते हैं।",
            safety_warning_mr="पैसे रोखण्यासाठी फसवणुकीचे पहिले २-३ तास अत्यंत महत्त्वाचे असतात.",
            safety_warning_bn="টাকা আটকানোর জন্য প্রথম ২-৩ ঘণ্টা সবচেয়ে জরুরি।",
            safety_warning_ta="பணத்தை மீட்க முதல் 2-3 மணி நேரம் மிகவும் முக்கியமானது.",
            call_label="Call 1930",
            call_number="1930",
            source_info="Source: I4C, Ministry of Home Affairs · Verified Nov 2024",
            stuck_alternative="Log on to cybercrime.gov.in and file a financial fraud report directly.",
            stuck_alternative_hi="सीधे cybercrime.gov.in पर जाकर वित्तीय धोखाधड़ी की शिकायत दर्ज करें।",
            action_type="user_call",
            official_helpline="1930",
            portal_url="https://cybercrime.gov.in"
        ),
        PlaybookStep(
            step_number=3,
            title="Lodge Online Complaint on cybercrime.gov.in",
            title_hi="cybercrime.gov.in पर ऑनलाइन शिकायत दर्ज करें",
            title_mr="cybercrime.gov.in वर ऑनलाइन तक्रार नोंदवा",
            title_bn="cybercrime.gov.in এ অনলাইনে অভিযোগ দায়ের করুন",
            title_ta="cybercrime.gov.in இணையதளத்தில் புகார் அளிக்கவும்",
            instruction="File an online financial fraud complaint on cybercrime.gov.in within 24 hours. Keep SMS alerts and bank statements ready.",
            instruction_hi="cybercrime.gov.in पर 24 घंटे के अंदर शिकायत दर्ज करें। SMS और बैंक स्टेटमेंट तैयार रखें।",
            instruction_mr="cybercrime.gov.in वर २४ तासांच्या आत तक्रार नोंदवा. एसएमएस आणि बँक स्टेटमेंट तयार ठेवा.",
            instruction_bn="cybercrime.gov.in এ ২৪ ঘণ্টার মধ্যে অভিযোগ দায়ের করুন। এসএমএস ও ব্যাংক স্টেটমেন্ট রাখুন।",
            instruction_ta="cybercrime.gov.in-ல் 24 மணி நேரத்திற்குள் புகார் அளிக்கவும். வங்கி அறிக்கை தயாராக வைத்திருக்கவும்.",
            safety_warning="Save the acknowledgment number—it is mandatory for bank chargebacks.",
            safety_warning_hi="शिकायत की पावती संख्या (Acknowledgment Number) सुरक्षित रखें—यह रिफंड के लिए जरूरी है।",
            safety_warning_mr="तक्रारीचा पोच क्रमांक जपून ठेवा - बँक परताव्यासाठी तो आवश्यक आहे.",
            safety_warning_bn="অভিযোগের স্বীকৃতি নম্বরটি সংরক্ষণ করুন—এটি টাকা ফেরতের জন্য বাধ্যতামূলক।",
            safety_warning_ta="புகார் பதிவு எண்ணை குறித்துக்கொள்ளவும்—இது பணத்தை திரும்பப் பெற அவசியம்.",
            source_info="Source: National Cyber Crime Portal · Verified Nov 2024",
            stuck_alternative="Visit your local Cyber Crime Police Station or Citizen Service Center (CSC).",
            stuck_alternative_hi="पास के साइबर क्राइम पुलिस स्टेशन या जन सेवा केंद्र जाकर शिकायत दर्ज कराएं।",
            action_type="user_web",
            portal_url="https://cybercrime.gov.in"
        ),
        PlaybookStep(
            step_number=4,
            title="Submit Written Dispute Letter with Acknowledgment",
            title_hi="बैंक शाखा में औपचारिक विवाद पत्र दें",
            title_mr="बँकेत लेखी विवाद पत्र सादर करा",
            title_bn="ব্যাংক শাখায় লিখিত অভিযোগপত্র জমা দিন",
            title_ta="வங்கி கிளையில் எழுத்துப்பூர்வ கடிதம் சமர்ப்பிக்கவும்",
            instruction="Generate the official RBI Limited Liability Dispute Letter using NIRNAY and submit a stamped copy to your branch manager.",
            instruction_hi="NIRNAY द्वारा तैयार औपचारिक बैंक विवाद पत्र डाउनलोड करें और अपनी बैंक शाखा में पावती (Receiving) के साथ जमा करें।",
            instruction_mr="NIRNAY मधून अधिकृत बँक विवाद पत्र तयार करा आणि आपल्या शाखेत शिक्का मारून प्रत जमा करा.",
            instruction_bn="NIRNAY থেকে ব্যাংকের বিরোধ সংক্রান্ত চিঠি ডাউনলোড করে শাখায় সিলসহ জমা দিন।",
            instruction_ta="NIRNAY கடிதத்தை பெற்று வங்கி மேலாளரிடம் கையொப்பமிட்டு சமர்ப்பிக்கவும்.",
            safety_warning="Banks are mandated by RBI to resolve unauthorized transaction complaints within 10 working days.",
            safety_warning_hi="RBI के अनुसार बैंक 10 कार्यदिवसों के भीतर अनधिकृत लेनदेन का निपटारा करने के लिए बाध्य हैं।",
            safety_warning_mr="RBI च्या नियमांनुसार बँकेने १० कामकाजाच्या दिवसांत तक्रारीचे निवारण करणे बंधनकारक आहे.",
            safety_warning_bn="আরবিআই নিয়ম অনুযায়ী ১০ কার্যদিবসের মধ্যে ব্যাংকের সমাধান করা বাধ্যতামূলক।",
            safety_warning_ta="10 வேலை நாட்களுக்குள் தீர்வு காண வங்கிகள் கடமைப்பட்டுள்ளன.",
            source_info="Source: RBI Notification DBR.No.Leg.BC.78/09.07.005/2017-18",
            stuck_alternative="Email the bank's Principal Nodal Officer (PNO) attaching your cybercrime acknowledgment.",
            stuck_alternative_hi="बैंक के नोडल अधिकारी (PNO) को ईमेल द्वारा शिकायत और पावती भेजें।",
            action_type="user_document"
        )
    ],
    sources=[
        SourceReference(
            name="Reserve Bank of India — Customer Protection",
            url="https://www.rbi.org.in",
            last_verified="2024-11-15",
            description="RBI Notification establishing zero customer liability upon prompt notification.",
            is_official_gov=True
        ),
        SourceReference(
            name="National Cyber Crime Reporting Portal",
            url="https://cybercrime.gov.in",
            last_verified="2024-11-15",
            description="Official Ministry of Home Affairs portal for cyber fraud reporting (Helpline 1930).",
            is_official_gov=True
        )
    ],
    warnings=["Never enter your UPI PIN to receive money."]
)


PLAYBOOK_LOST_PHONE = VerifiedPlaybook(
    incident_type=IncidentType.LOST_PHONE,
    title="Lost or Stolen Mobile Device Security Protocol",
    title_hi="खोया या चोरी हुआ मोबाइल सुरक्षा प्रोटोकॉल",
    initial_safety_instruction="Protect your banking access first. Deactivate SIM to prevent OTP interception.",
    initial_safety_instruction_hi="सबसे पहले अपनी बैंकिंग सुरक्षा सुनिश्चित करें। सिम कार्ड तुरंत बंद करवाएं ताकि OTP चोरी न हो सके।",
    ordered_steps=[
        PlaybookStep(
            step_number=1,
            title="Deactivate Lost SIM Card",
            title_hi="सिम कार्ड तुरंत ब्लॉक करें",
            title_mr="सिम कार्ड त्वरित ब्लॉक करा",
            title_bn="সিম কার্ড অবিলম্বে ব্লক করুন",
            title_ta="சிம் கார்டை உடனடியாக முடக்கவும்",
            instruction="Call your mobile network operator immediately (Jio: 198, Airtel: 121, Vi: 199) or visit a store to deactivate your SIM card.",
            instruction_hi="अपने मोबाइल ऑपरेटर (Jio: 198, Airtel: 121, Vi: 199) को कॉल करके तुरंत सिम ब्लॉक करवाएं।",
            instruction_mr="आपल्या मोबाइल ऑपरेटरला (Jio: 198, Airtel: 121, Vi: 199) कॉल करून सिम कार्ड त्वरित ब्लॉक करा.",
            instruction_bn="আপনার মোবাইল অপারেটরকে (Jio: 198, Airtel: 121, Vi: 199) কল করে সিম কার্ড ব্লক করুন।",
            instruction_ta="உங்கள் மொபைல் நிறுவனத்தை (Jio: 198, Airtel: 121, Vi: 199) அழைத்து சிம் கார்டை முடக்கவும்.",
            safety_warning="Blocking the SIM stops attackers from receiving banking OTPs and resetting your passwords.",
            safety_warning_hi="सिम ब्लॉक करने से कोई भी आपके बैंक OTP और पासवर्ड रीसेट नहीं कर पाएगा।",
            safety_warning_mr="सिम ब्लॉक केल्याने कोणीही तुमचे बँक OTP किंवा पासवर्ड चोरू शकत नाही.",
            safety_warning_bn="সিম ব্লক করলে কেউ আপনার ব্যাংক ওটিপি বা পাসওয়ার্ড রিসেট করতে পারবে না।",
            safety_warning_ta="சிம் கார்டை முடக்குவது வங்கி OTP திருடப்படுவதை தடுக்கும்.",
            call_label="Call Operator (198/121)",
            call_number="198",
            source_info="Source: DoT Telecom Protocol · Verified Nov 2024",
            stuck_alternative="Visit any nearby brand store with your Aadhaar card to re-issue duplicate SIM.",
            stuck_alternative_hi="पास के किसी भी मोबाइल स्टोर पर आधार कार्ड ले जाकर नया सिम लें।",
            action_type="user_call"
        ),
        PlaybookStep(
            step_number=2,
            title="Unlink UPI and Banking Apps",
            title_hi="UPI और नेट बैंकिंग को रोकें",
            title_mr="UPI आणि नेट बँकिंग थांबवा",
            title_bn="UPI ও নেট ব্যাংকিং সাময়িক স্থগিত করুন",
            title_ta="UPI மற்றும் வங்கி சேவையை நிறுத்தவும்",
            instruction="Contact your bank or use an alternate device to temporarily suspend mobile banking linked to this phone number.",
            instruction_hi="बैंक से संपर्क कर उस नंबर से जुड़े UPI व मोबाइल बैंकिंग एक्सेस को अस्थायी रूप से बंद करवाएं।",
            instruction_mr="बँकेशी संपर्क साधून त्या नंबरशी जोडलेले UPI व मोबाइल बँकिंग तात्पुरते बंद करा.",
            instruction_bn="ব্যাংকের সাথে যোগাযোগ করে ওই নম্বরের UPI ও মোবাইল ব্যাংকিং বন্ধ করুন।",
            instruction_ta="வங்கியுடன் தொடர்பு கொண்டு இந்த எண்ணுடன் இணைக்கப்பட்ட UPI சேவையை தற்காலிகமாக நிறுத்தவும்.",
            safety_warning="Change your Google/Apple account password from another computer or family phone.",
            safety_warning_hi="किसी दूसरे फोन या कंप्यूटर से तुरंत अपने गूगल/एप्पल खाते का पासवर्ड बदलें।",
            safety_warning_mr="दुसऱ्या फोनवरून ताबडतोब गुगल/अॅपल खात्याचा पासवर्ड बदला.",
            safety_warning_bn="অন্য ফোন থেকে অবিলম্বে আপনার গুগল/অ্যাপল অ্যাকাউন্টের পাসওয়ার্ড পরিবর্তন করুন।",
            safety_warning_ta="வேறொரு சாதனத்திலிருந்து உடனடியாக உங்கள் கூகுள்/ஆப்பிள் கடவுச்சொல்லை மாற்றவும்.",
            source_info="Source: NPCI Guidelines · Verified Nov 2024",
            stuck_alternative="Call your bank IVR from another phone and select 'Block Digital Banking Services'.",
            stuck_alternative_hi="दूसरे फोन से बैंक हेल्पलाइन पर कॉल कर 'डिजिटल बैंकिंग ब्लॉक करें' विकल्प चुनें।",
            action_type="user_call"
        ),
        PlaybookStep(
            step_number=3,
            title="File Police Lost Report (e-FIR / LDR)",
            title_hi="पुलिस गुमशुदगी (LDR) दर्ज करें",
            title_mr="पोलिसांकडे गहाळ तक्रार नोंदवा",
            title_bn="অনলাইনে পুলিশের কাছে হারানোর ডায়েরি করুন",
            title_ta="காவல்துறையில் காணாமல் போன புகார் அளிக்கவும்",
            instruction="Register a lost property report on your state police portal to obtain a General Diary (GD) / acknowledgment number.",
            instruction_hi="अपने राज्य के पुलिस पोर्टल पर 'खोया सामान' रिपोर्ट दर्ज करें और GD संख्या प्राप्त करें।",
            instruction_mr="आपल्या राज्य पोलिस पोर्टलवर 'गहाळ वस्तू' तक्रार नोंदवून जीडी क्रमांक मिळवा.",
            instruction_bn="রাজ্য পুলিশ পোর্টালে হারিয়ে যাওয়া জিনিসপত্রের রিপোর্ট দায়ের করে জিডি নম্বর নিন।",
            instruction_ta="மாநில காவல்துறை இணையதளத்தில் புகார் அளித்து GD எண்ணைப் பெறவும்.",
            safety_warning="A police complaint number is mandatory to block the device nationwide on CEIR.",
            safety_warning_hi="CEIR पर देश भर में फोन को ब्लैकलिस्ट करने के लिए पुलिस शिकायत संख्या अनिवार्य है।",
            safety_warning_mr="CEIR वर फोन ब्लॉक करण्यासाठी पोलिस तक्रार क्रमांक आवश्यक आहे.",
            safety_warning_bn="CEIR এ ফোন ব্লক করতে পুলিশ অভিযোগ নম্বর থাকা বাধ্যতামূলক।",
            safety_warning_ta="CEIR-ல் சாதனத்தை முடக்க காவல்துறை புகார் எண் கட்டாயம் தேவை.",
            source_info="Source: State Police Citizen Portals · Verified Nov 2024",
            stuck_alternative="Visit the nearest local police station and ask for a General Diary (GD) entry.",
            stuck_alternative_hi="पास के थाने जाकर ड्यूटी अफसर से 'गुमशुदगी' (GD Entry) दर्ज कराएं।",
            action_type="user_web"
        ),
        PlaybookStep(
            step_number=4,
            title="Block IMEI on Central Equipment Identity Register (CEIR)",
            title_hi="CEIR पर फोन का IMEI ब्लॉक करें",
            title_mr="CEIR वर फोनचा IMEI ब्लॉक करा",
            title_bn="CEIR পোর্টালে ফোনের IMEI ব্লক করুন",
            title_ta="CEIR-ல் போனின் IMEI எண்ணை முடக்கவும்",
            instruction="Visit ceir.gov.in and submit your IMEI with police report number to block device access across all Indian networks.",
            instruction_hi="ceir.gov.in पर जाकर IMEI और पुलिस रिपोर्ट नंबर दर्ज करें ताकि पूरे भारत में फोन का नेटवर्क ब्लॉक हो सके।",
            instruction_mr="ceir.gov.in वर जाऊन आयएमईआय आणि पोलिस तक्रार क्रमांक नोंदवा, जेणेकरून देशभरात फोन नेटवर्क ब्लॉक होईल.",
            instruction_bn="ceir.gov.in এ গিয়ে IMEI ও পুলিশ রিপোর্ট নম্বর দিয়ে সারা ভারতের সমস্ত নেটওয়ার্কে ফোন ব্লক করুন।",
            instruction_ta="ceir.gov.in-ல் IMEI மற்றும் புகார் எண்ணை அளித்து நாடு முழுவதும் போன் பயன்பாட்டை முடக்கவும்.",
            safety_warning="Once blocked, the phone becomes completely unusable even if someone inserts another SIM card.",
            safety_warning_hi="ब्लॉक होने के बाद कोई दूसरा सिम डालने पर भी फोन काम नहीं करेगा।",
            safety_warning_mr="ब्लॉक केल्यानंतर दुसरा सिम टाकला तरी फोन वापरता येणार नाही.",
            safety_warning_bn="ব্লক করার পর অন্য সিম লাগালেও ফোনটি চলবে না।",
            safety_warning_ta="முடக்கிய பிறகு வேறு சிம் போட்டாலும் அந்த போனை பயன்படுத்த முடியாது.",
            source_info="Source: ceir.gov.in (Department of Telecommunications)",
            stuck_alternative="Find your 15-digit IMEI number printed on the original purchase bill or box.",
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
            description="Official citizen portal to block and trace lost/stolen mobile phones across all cellular carriers.",
            is_official_gov=True
        )
    ],
    warnings=["NIRNAY cannot block your SIM or IMEI. You must initiate this with your operator and CEIR."]
)


PLAYBOOK_REGISTRY: Dict[IncidentType, VerifiedPlaybook] = {
    IncidentType.ROAD_ACCIDENT: PLAYBOOK_ROAD_ACCIDENT,
    IncidentType.FINANCIAL_FRAUD: PLAYBOOK_FINANCIAL_FRAUD,
    IncidentType.LOST_PHONE: PLAYBOOK_LOST_PHONE,
}


def get_playbook(incident_type: IncidentType) -> Optional[VerifiedPlaybook]:
    return PLAYBOOK_REGISTRY.get(incident_type)
