# NIRNAY Labs

> **Voice-First Autonomous Decision & Transaction Engine**  
> *Architected for High-Accuracy Indic Speech Interpretation, Deterministic Business Logic, and Transactional Execution.*

---

## 📌 Executive Summary

**NIRNAY Labs** is an enterprise-grade, voice-native platform engineered to eliminate interface friction for real-world transactions. Designed with strict domain-driven architecture, NIRNAY decodes conversational and code-mixed speech, maps spoken intent to structured workflows, verifies business rules through deterministic state machines, and dispatches actions across modern software ecosystems.

---

## 🏛️ System Architecture

```
                                  [ User Spoken Input ]
                                            │
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │          Streaming Audio Ingestion           │
                     │          (Wispr Flow / Speech-to-Text)       │
                     └──────────────────────┬───────────────────────┘
                                            │ Transcribed Text
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │         Semantic Intent & NER Parser         │
                     │         (Indic Code-Mixed Entity Extractor)  │
                     └──────────────────────┬───────────────────────┘
                                            │ Structured Intent Payload
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │            NIRNAY Decision Engine            │
                     │      • Deterministic Validation Rules        │
                     │      • State Machine Transition Logic        │
                     │      • Tax, Ledger, & Dispute Calculus       │
                     └──────────────────────┬───────────────────────┘
                                            │ Verified Action Intent
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │         Two-Phase Transaction Gate           │
                     │         • Idempotency Verification           │
                     │         • Cryptographic Audit Trail          │
                     │         • Audio Confirmation Synthesis       │
                     └──────────────────────┬───────────────────────┘
                                            │ Confirmed Execution
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │             Action Dispatchers               │
                     │   • Invoicing Engine (GST PDF Generation)    │
                     │   • Double-Entry Ledger Store                │
                     │   • Civic Grievance Filing Integration       │
                     │   • Omnichannel Webhooks (WhatsApp / SMS)    │
                     └──────────────────────────────────────────────┘
```

---

## 📂 Repository Structure

```
NIRNAY Labs/
├── backend/                  # FastAPI Core Backend & Decision Engine
│   ├── app/
│   │   ├── api/              # REST & Streaming Endpoints
│   │   ├── core/             # Configuration, Logging, Observability
│   │   ├── domain/           # Domain Entities, Value Objects, Enums
│   │   ├── engine/           # State Machine & Deterministic Calculus
│   │   ├── services/         # Speech Processing & Integrations
│   │   └── db/               # Persistence Layer & Repositories
│   ├── tests/                # Comprehensive Unit and Integration Test Suite
│   ├── requirements.txt      # Production Dependencies
│   └── Dockerfile            # Container Definition
├── frontend/                 # Next.js 15 App Router Frontend
│   ├── src/
│   │   ├── app/              # UI Routes & Streaming Layouts
│   │   ├── components/       # Voice Recorder, Waveform Visualizer, Action Cards
│   │   ├── hooks/            # Web Audio API & WebSocket Streaming Hooks
│   │   └── lib/              # API Client & State Management
│   ├── package.json
│   └── tailwind.config.ts
├── docs/                     # Architecture Decision Records (ADRs) & Specs
│   ├── ARCHITECTURE.md
│   └── API_SPEC.md
├── .github/
│   └── workflows/
│       └── ci.yml            # Automated CI/CD Pipeline (Lint, Test, Typecheck)
├── .env.example              # Environment Configuration Template
├── .gitignore
└── README.md
```

---

## ⚡ Key Engineering Tenets

1. **Deterministic Rule Validation**: Mathematical calculations, tax computations, and regulatory compliance rules are executed by deterministic code algorithms rather than probabilistic LLMs.
2. **Zero Hardcoded Secrets**: All credentials are strictly loaded via validated environment variables and configuration schemas.
3. **Idempotency & Replay Protection**: Each voice command receives an idempotency key to prevent accidental duplicate actions.
4. **Resilient Error Handling**: Fault-tolerant fallback strategies for noisy audio, partial transcriptions, and edge network conditions.
5. **Observability**: Structured logging, request tracing IDs, and performance metrics across the entire ingestion-to-dispatch lifecycle.

---

## 🛠️ Quickstart Guide

### Prerequisites
- Python 3.12+
- Node.js 20+
- Git

### Backend Setup
```bash
cd backend
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/macOS:
# source venv/bin/activate

pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

---

## 🧪 Testing

```bash
cd backend
pytest -v --cov=app tests/
```

---

## 📜 License
Apache-2.0. Built by Shubham Yadav for NIRNAY Labs.
