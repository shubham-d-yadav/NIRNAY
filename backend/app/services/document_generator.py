from typing import Dict, Any, List
from datetime import datetime
from app.schemas.incident import DocumentDraft, IncidentType


class DocumentDraftGenerator:
    """
    Generates structured, official complaint and application drafts.
    Rules:
    - Never invents data.
    - Missing details are marked with prominent [PLACEHOLDERS].
    - Displays mandatory 'Draft — Review before submission' watermark.
    """

    @staticmethod
    def generate_bank_dispute_letter(confirmed_facts: Dict[str, Any]) -> DocumentDraft:
        account_holder = confirmed_facts.get("user_name", "[YOUR FULL NAME]")
        account_number = confirmed_facts.get("account_number", "[YOUR BANK ACCOUNT NUMBER]")
        bank_name = confirmed_facts.get("bank_name", "[YOUR BANK NAME]")
        branch_name = confirmed_facts.get("branch_name", "[BRANCH NAME & CITY]")
        transaction_amount = confirmed_facts.get("amount", "[TRANSACTION AMOUNT IN INR]")
        transaction_date = confirmed_facts.get("transaction_date", "[DATE & TIME OF TRANSACTION]")
        transaction_type = confirmed_facts.get("transaction_type", "Electronic Fund Transfer (UPI/Card/NetBanking)")
        utr_ref = confirmed_facts.get("utr_number", "[UTR / TRANSACTION REFERENCE NUMBER]")
        cybercrime_ack = confirmed_facts.get("cybercrime_ack_number", "[CYBERCRIME ACKNOWLEDGMENT NUMBER FROM 1930]")

        today = datetime.now().strftime("%d-%B-%Y")

        missing = []
        for key, val in [
            ("Bank Name", bank_name),
            ("Account Number", account_number),
            ("Transaction Amount", transaction_amount),
            ("UTR Number", utr_ref),
            ("Cybercrime Acknowledgment Number", cybercrime_ack)
        ]:
            if "[" in str(val):
                missing.append(key)

        body = f"""Date: {today}

To,
The Branch Manager,
{bank_name},
{branch_name}.

Subject: Formal Dispute & Request for Immediate Reversal of Unauthorized Electronic Transaction under RBI Circular RBI/2017-18/15

Respected Sir/Madam,

I hold savings/current bank account number {account_number} with your branch.

I am writing to formally report that on {transaction_date}, an unauthorized transaction of Rs. {transaction_amount} occurred on my account via {transaction_type} with Reference/UTR Number: {utr_ref}.

I hereby declare under solemn confirmation that:
1. This transaction was NEVER initiated, authorized, or approved by me.
2. I have not shared my OTP, PIN, password, or banking credentials with any individual.
3. I have notified the National Cyber Crime Helpline (1930) and obtained acknowledgment number: {cybercrime_ack}.

In accordance with Reserve Bank of India notification DBR.No.Leg.BC.78/09.07.005/2017-18 dated July 6, 2017 on "Customer Protection — Limiting Liability of Customers in Unauthorized Electronic Banking Transactions", since this unauthorized transaction has been notified promptly within the statutory window, my liability as an account holder is limited to ZERO.

Kindly initiate an immediate chargeback / recall with the beneficiary bank, block any further unauthorized debits, and credit the disputed shadow amount to my account as stipulated by the regulatory guidelines.

Thank you.

Yours sincerely,

_____________________________
Signature
Name: {account_holder}
Registered Mobile: [REGISTERED MOBILE NUMBER]
Enclosures:
1. Copy of Bank Statement / SMS Alert
2. National Cybercrime Reporting Portal Acknowledgment ({cybercrime_ack})
"""
        return DocumentDraft(
            document_type="bank_fraud_dispute",
            title="Formal Bank Dispute Letter (RBI Limited Liability Notice)",
            title_hi="औपचारिक बैंक विवाद पत्र (RBI सीमित देयता सूचना)",
            watermark="Draft — Review before submission",
            recipient=f"The Branch Manager, {bank_name}",
            subject=f"Dispute of Unauthorized Transaction Rs. {transaction_amount}",
            body=body,
            confirmed_data_used=confirmed_facts,
            placeholders_remaining=missing
        )

    @staticmethod
    def generate_lost_phone_report(confirmed_facts: Dict[str, Any]) -> DocumentDraft:
        user_name = confirmed_facts.get("user_name", "[YOUR FULL NAME]")
        phone_model = confirmed_facts.get("phone_model", "[PHONE MAKE & MODEL]")
        phone_number = confirmed_facts.get("phone_number", "[LOST MOBILE PHONE NUMBER]")
        imei1 = confirmed_facts.get("imei1", "[IMEI 1 NUMBER - 15 DIGITS]")
        imei2 = confirmed_facts.get("imei2", "[IMEI 2 NUMBER (IF DUAL SIM)]")
        loss_location = confirmed_facts.get("loss_location", "[APPROXIMATE LOCATION WHERE PHONE WAS LOST]")
        loss_time = confirmed_facts.get("loss_time", "[DATE AND TIME OF INCIDENT]")

        today = datetime.now().strftime("%d-%B-%Y")

        missing = []
        for key, val in [
            ("Phone Model", phone_model),
            ("Phone Number", phone_number),
            ("IMEI 1", imei1),
            ("Loss Location", loss_location)
        ]:
            if "[" in str(val):
                missing.append(key)

        body = f"""Date: {today}

To,
The Station House Officer (SHO),
[POLICE STATION NAME / DISTRICT POLICE CYBER CELL],
[CITY / DISTRICT, STATE].

Subject: Information Regarding Loss of Mobile Handset for CEIR Registration & General Diary (GD) Entry

Respected Officer,

I wish to bring to your kind notice that my mobile phone was lost / misplaced as per the particulars below:

1. Complainant Name: {user_name}
2. Mobile Number of Lost SIM: {phone_number}
3. Telecom Operator: [AIRTEL / JIO / VI / BSNL]
4. Device Brand & Model: {phone_model}
5. IMEI Number 1: {imei1}
6. IMEI Number 2: {imei2}
7. Date & Time of Loss: {loss_time}
8. Place of Loss: {loss_location}

I request you to kindly register this lost property report and furnish a General Diary (GD) / Lost Document Report (LDR) acknowledgment number so that I may submit the same on the Government of India CEIR portal (ceir.gov.in) to prevent misuse of the device and block its cellular network access.

Thank you.

Yours faithfully,

_____________________________
Signature
Name: {user_name}
Contact Address: [CURRENT ADDRESS]
Alternate Mobile Number: [ALTERNATE CONTACT NUMBER]
"""
        return DocumentDraft(
            document_type="lost_phone_police_report",
            title="Lost Mobile Phone Police Intimation / GD Draft",
            title_hi="खोया हुआ मोबाइल फोन पुलिस सूचना / GD ड्राफ्ट",
            watermark="Draft — Review before submission",
            recipient="The Station House Officer",
            subject=f"Intimation of Lost Mobile Phone ({phone_model} - {phone_number})",
            body=body,
            confirmed_data_used=confirmed_facts,
            placeholders_remaining=missing
        )
