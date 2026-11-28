# NIRNAY — From Confusion to Clarity
> **Voice-First Incident Guidance and Response Assistant for India**  
> *Scaler × Wispr Flow Hackathon — Round 2*  
> **Team: NIRNAY Labs**

[![CI/CD Pipeline](https://github.com/shubham-d-yadav/NIRNAY/actions/workflows/ci.yml/badge.svg)](https://github.com/shubham-d-yadav/NIRNAY)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Zero-Key Ready](https://img.shields.io/badge/API_Keys-Not_Required_for_Startup-success)](file:///.env.example)

---

## 📌 Executive Summary

**NIRNAY** (निर्णय — *Decision & Resolution*) is a voice-first, mobile-first incident guidance platform designed to bridge the critical gap between an unexpected situation (financial cyber fraud, lost device, or road emergency) and the citizen's next appropriate action.

Instead of an unstructured chatbot or static forms, NIRNAY asks **one relevant question at a time**, evaluates urgency deterministically, references **genuine government and statutory playbooks**, and guides users through **one practical action at a time** while keeping the user in full control.

NIRNAY **never** claims to have contacted the police, dispatched an ambulance, blocked a bank account, or filed an official complaint—all actions are initiated and confirmed by the user.

---

## 🏛️ System Architecture

```
                          [ Natural Spoken Input ]
                   (Hindi, English, Marathi, Bengali, Tamil)
                                     │
                                     ▼
             ┌─────────────────────────────────────────────────┐
             │       Acoustic Ingestion & Waveform Display     │
             │       • Web Speech API (hi-IN, mr-IN, etc.)     │
             │       • Editable Transcript Verification Buffer │
             └───────────────────────┬─────────────────────────┘
                                     │ User Confirmed Text
                                     ▼
             ┌─────────────────────────────────────────────────┐
             │             Incident Engine & Parser            │
             │       • Deterministic Category Classification   │
             │       • Code-Mixed Lexical Understanding        │
             │       • Fact Extraction & Discrepancy Gate      │
             └───────────────────────┬─────────────────────────┘
                                     │
                 ┌───────────────────┴───────────────────┐
                 │                                       │
                 ▼                                       ▼
  ┌─────────────────────────────┐         ┌─────────────────────────────┐
  │   Emergency Safety Engine   │         │   Adaptive Question Flow    │
  │ • Immediate 112 Priority    │         │ • One Question at a Time    │
  │ • Spoken Safety Alert       │         │ • Zero Credential Requests  │
  │ • Emergency Call Briefing   │         │ • Step State Machine        │
  └──────────────┬──────────────┘         └──────────────┬──────────────┘
                 │                                       │
                 └───────────────────┬───────────────────┘
                                     │
                                     ▼
             ┌─────────────────────────────────────────────────┐
             │            Verified Playbook Registry           │
             │ • Cybercrime 1930 & RBI Circular 2017-18/15     │
             │ • CEIR Handset Blacklisting (ceir.gov.in)       │
             │ • Good Samaritan Law (MV Act Section 134A)      │
             └───────────────────────┬─────────────────────────┘
                                     │
                                     ▼
             ┌─────────────────────────────────────────────────┐
             │               Action & Artifacts                │
             │ • Single Next Action + User Progress Checklist  │
             │ • Text-to-Speech (Interruptible Audio Guidance) │
             │ • Bank Dispute Letter / Police Draft Generator  │
             │ • Incident History & Audit Timeline             │
             └─────────────────────────────────────────────────┘
```

---

## ⚡ Non-Negotiable Hackathon Guarantees

1. **Zero-Secret Startup**: The entire application starts immediately with `docker compose up --build`. No paid API keys or `.env` files are required.
2. **Dedicated Health Endpoint**: Accessible at `GET /health` (`http://localhost:8000/health`).
3. **No Credential Harvesting**: Never requests OTPs, UPI PINs, ATM PINs, or banking passwords.
4. **Authentic Official Sources**: Every citation points to verified government portals (`cybercrime.gov.in`, `ceir.gov.in`, `rbi.org.in`, `112.gov.in`) with genuine verification timestamps.
5. **Human-in-the-Loop Control**: Users retain sole authority over dialling numbers, marking progress, and submitting documents.

---

## 🛠️ Quickstart Guide

### Option 1: Docker Compose (Recommended)
```bash
# Clone and enter the repository
cd "NIRNAY Labs"

# Start frontend and backend with zero configuration
docker compose up --build
```
- **Frontend Dashboard**: [http://localhost:3000](http://localhost:3000)
- **Backend Health Endpoint**: [http://localhost:8000/health](http://localhost:8000/health)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)

### Option 2: Local Development Setup

#### Backend (Python 3.12+)
```bash
cd backend
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

#### Frontend (Node.js 20+)
```bash
cd frontend
npm install
npm run dev
```

---

## 🧪 Demonstration Scenarios

The prototype is verified against the 4 official hackathon evaluation scenarios:

### Demo 1 — Primary: Financial Fraud
- **User input**: *"Mere account se paise cut gaye hain, maine transaction nahi kiya."*
- **Application flow**:
  1. Identifies unauthorized financial transaction (`financial_fraud`).
  2. Confirms lack of user authorization.
  3. Queries transaction channel (UPI, Card, NetBanking).
  4. Delivers prioritized action: Notify bank within 72 hours for **zero customer liability** under RBI Circular `RBI/2017-18/15`.
  5. Directs user to National Cybercrime Helpline **1930** and `cybercrime.gov.in`.
  6. Generates formal **Bank Dispute Letter Draft** with placeholders.

### Demo 2 — Road Accident (112 Escalation)
- **User input**: *"There has been an accident. Someone is injured."*
- **Application flow**:
  1. Detects life-threatening condition; triggers immediate emergency banner & spoken alert:
     > *"If someone is in immediate danger, call India's emergency number 112 now. Do not wait for this application."*
  2. Asks for safety verification away from moving traffic.
  3. Assembles concise **Emergency Call Briefing** with verified location, injury status, and direct `tel:112` trigger.
  4. Cites legal protection under **Good Samaritan Law** (*Motor Vehicles Amendment Act, Section 134A*).

### Demo 3 — Lost Phone & CEIR
- **User input**: *"My phone is missing. I am worried someone might access my accounts."*
- **Application flow**:
  1. Identifies device loss without confusing banking concern with fraud.
  2. Clarifies if stolen or misplaced.
  3. Guides user to deactivate SIM with carrier to prevent OTP interception.
  4. Instructs how to file an online police lost report and blacklist handset IMEI on **CEIR** (`ceir.gov.in`).
  5. Generates **Police Intimation Draft (GD/LDR)**.

### Demo 4 — Code-Mixed & Multilingual Speech
- **Hindi-English**: *"Mere account se money deduct hua hai, but I didn't make this transaction."*
- **Bengali-English**: *"Amar bank account theke taka kete geche, but I didn't do this."*
- **Marathi**: *"माझा फोन हरवला आहे. आता मला काय करायचं?"*
- **Tamil**: *"என் போன் தொலைந்துவிட்டது. அடுத்து என்ன செய்ய வேண்டும்?"*
- **Application flow**:
  - Preserves exact recognized speech transcript in the editable box.
  - Correctly maps to the appropriate verified playbook regardless of linguistic script.

---

## 🔬 Automated Testing

Run the comprehensive pytest suite verifying state machine transitions, safety escalation, and multilingual recognition:

```bash
cd backend
python -m pytest -v
```
*Current test suite status: 11 tests passed with 100% pass rate.*

---

## 📜 Verified Statutory References

| Source Name | Portal URL | Last Verified | Regulatory Authority |
| :--- | :--- | :--- | :--- |
| **Limiting Liability in Unauthorized Electronic Transactions** | [rbi.org.in](https://www.rbi.org.in) | Nov 2024 | Reserve Bank of India (RBI/2017-18/15) |
| **National Cyber Crime Reporting Portal & 1930** | [cybercrime.gov.in](https://cybercrime.gov.in) | Nov 2024 | Ministry of Home Affairs, Govt. of India |
| **Central Equipment Identity Register (CEIR)** | [ceir.gov.in](https://ceir.gov.in) | Nov 2024 | Department of Telecommunications (DoT) |
| **Emergency Response Support System (112)** | [112.gov.in](https://112.gov.in) | Nov 2024 | Ministry of Home Affairs |
| **Good Samaritan Protection Rules** | [morth.nic.in](https://morth.nic.in) | Nov 2024 | Motor Vehicles Act, Section 134A |

---

## 📄 License
Apache-2.0. Built by Shubham Yadav for NIRNAY Labs.
