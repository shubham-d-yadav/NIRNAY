# NIRNAY — From Confusion to Clarity
> **Voice-First Incident Guidance and Response Assistant for India**  
> **Team: NIRNAY Labs**

[![CI/CD Pipeline](https://github.com/shubham-d-yadav/NIRNAY/actions/workflows/ci.yml/badge.svg)](https://github.com/shubham-d-yadav/NIRNAY)
[![Live Demo](https://img.shields.io/badge/Live_Demo-nirnay--guide.vercel.app-brightgreen?style=flat-square&logo=vercel)](https://nirnay-guide.vercel.app/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Zero-Key Ready](https://img.shields.io/badge/API_Keys-Not_Required_for_Startup-success)](file:///.env.example)

---

## 📌 Executive Summary

**NIRNAY** (निर्णय — *Decision & Resolution*) is a voice-first, mobile-first incident guidance platform designed to bridge the critical gap between an unexpected situation (financial cyber fraud, lost device, or road emergency) and the citizen's next appropriate action.

Instead of an unstructured chatbot or static forms, NIRNAY asks **one relevant question at a time**, evaluates context, emotion, and urgency deterministically (plus optional Gemini JSON reasoning), references **official Indian portals**, and guides users through **one practical action at a time** while keeping the user in full control.

All current guidance cards are clearly marked **Unreviewed guidance** until signed off by a qualified doctor, lawyer, or official reviewer. NIRNAY **never** claims to have contacted the police, dispatched an ambulance, blocked a bank account, or filed an official complaint—all actions are initiated and confirmed by the user.

---

## 🏛️ System Architecture

```
                          [ Natural Spoken Input ]
                       (Hindi, Hinglish, English)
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
             │        Curated Playbook Registry (Unreviewed)   │
             │ • Cybercrime 1930 & Bank Fraud Dispute Draft    │
             │ • Sanchar Saathi / CEIR (ceir.gov.in) + iCloud  │
             │ • MoRTH Good Samaritan Protection (morth.gov.in)│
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
4. **Authentic Official Links**: Every citation points directly to official government and OEM support portals (`cybercrime.gov.in`, `sancharsaathi.gov.in`, `ceir.gov.in`, `morth.gov.in`, `112.gov.in`, `telemanas.mohfw.gov.in`) checked against live links, with **Unreviewed guidance** labels until human sign-off.
5. **Human-in-the-Loop Control**: Users retain sole authority over dialling numbers, marking progress, and submitting documents.

---

## 🛠️ Quickstart Guide

### 🌐 Live Production Deployment
- **Live Platform**: [https://nirnay-guide.vercel.app/](https://nirnay-guide.vercel.app/)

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
  4. Delivers prioritized first action: Call **1930** and your bank's 24x7 helpline immediately to stop further payments.
  5. Directs user to report on `cybercrime.gov.in` as soon as possible.
  6. Generates a formal **Bank Dispute Letter Draft** with clear placeholders (`Draft — Review before submission`).

### Demo 2 — Road Accident (112 Escalation)
- **User input**: *"There has been an accident. Someone is injured."*
- **Application flow**:
  1. Detects life-threatening condition; triggers immediate emergency banner & spoken alert:
     > *"If someone is in immediate danger, call India's emergency number 112 now. Do not wait for this application."*
  2. Asks for safety verification away from moving traffic.
  3. Assembles concise **Emergency Call Briefing** with confirmed location, injury status, and direct `tel:112` trigger.
  4. Shares the **MoRTH Good Samaritan Protection** note (`morth.gov.in/en/node/3764`): helpers acting in good faith have legal protection.

### Demo 3 — Lost Phone (Android / iPhone / Unknown OS Branching)
- **User input**: *"My phone is missing. I am worried someone might access my accounts."*
- **Application flow**:
  1. Identifies device loss and asks **Android or iPhone?** (skips OS lock step if unknown — never sends iPhone users to `android.com/lock`).
  2. Guides user to call telecom customer care to block the SIM and suspend UPI/banking apps.
  3. Instructs how to lock Android (`android.com/lock`) or iPhone Lost Mode (`icloud.com/find`) and block handset IMEI via **Sanchar Saathi / CEIR** (`ceir.gov.in`).
  4. Generates **Police Intimation Draft**.

### Demo 4 — Everyday Context, Emotions & Hinglish Speech
- **Fall Check-In**: *"मैं गिर गया हूँ"* asks empathetically if the user is hurt (`Halki chot / dard hai` vs `112`), whereas *"मेरा फोन गिर गया पर टूटा नहीं"* calmly distinguishes object drops from injuries without triggering 112.
- **Idioms & Crisis Care**: Casual phrases like *"mar gaya yaar, phone gayab"* route normally to phone loss, while genuine self-harm expressions route immediately to **Tele-MANAS 14416** and **112**.
- **Voice & Offline Fallback**: Edge Neural Indian voices (`Swara`, `Madhur`, `Neerja Expressive`, `Prabhat`) synthesize Hindi/Devanagari speech cleanly, and frontend bundled core playbooks keep working if the backend is offline.

---

## 🔬 Automated Testing

Run the pytest suite and frontend checks:

```bash
cd backend
python -m pytest -v

cd ../frontend
npx tsc --noEmit && npm run build
```

---

## 📜 Official Reference Portals (Unreviewed Guidance Until Sign-Off)

| Source Name | Portal URL | Last Checked | Authority |
| :--- | :--- | :--- | :--- |
| **Emergency Response Support System (112)** | [112.gov.in](https://112.gov.in) | 2026-11-29 | Ministry of Home Affairs, Govt. of India |
| **National Cyber Crime Reporting Portal (1930)** | [cybercrime.gov.in](https://cybercrime.gov.in) | 2026-11-29 | I4C / Ministry of Home Affairs |
| **Sanchar Saathi & CEIR Portal** | [ceir.gov.in](https://ceir.gov.in) | 2026-11-29 | Department of Telecommunications (DoT) |
| **MoRTH — Good Samaritan Protection** | [morth.gov.in/en/node/3764](https://morth.gov.in/en/node/3764) | 2026-11-29 | Ministry of Road Transport & Highways |
| **Tele-MANAS Mental Health Helpline (14416)** | [telemanas.mohfw.gov.in](https://telemanas.mohfw.gov.in/) | 2026-11-29 | Ministry of Health & Family Welfare |

---

## 📄 License
Apache-2.0. Built by Shubham Yadav for NIRNAY Labs.
