# NIRNAY — Production Roadmap
> **From Confusion to Clarity**  
> *Scalable Architecture Evolution: Hackathon Prototype to Real-World Startup Venture*

---

## 1. Implemented in Prototype (Working End-to-End)

These components are fully implemented, verified, and operational in the current release:

- **Voice-First Interaction**:
  - Live microphone dictation using Web Speech API with real-time waveform visualizer.
  - Spoken audio responses via SpeechSynthesis API with instant interrupt ("Stop Audio") and repeat controls.
  - Interactive transcript editor allowing manual correction of unclear words before submission.
- **Incident Understanding & Urgency Engine**:
  - Deterministic classification for `financial_fraud`, `lost_phone`, `road_accident`, and `unknown` inputs.
  - Multilingual support for Hindi (`hi-IN`), Marathi (`mr-IN`), Bengali (`bn-IN`), Tamil (`ta-IN`), and English (`en-IN`), including code-mixed phrases (Hinglish/Bengali-English).
  - Urgency categorization (`emergency`, `urgent`, `normal`, `unclear`).
- **Emergency Safety Engine**:
  - Immediate, non-delayed 112 priority escalation triggered upon detection of life-threatening cues.
  - Automated generation of structured Emergency Call Briefings with editable operator scripts and direct `tel:112` dialer integration.
- **Adaptive Single-Question Dialogue Flow**:
  - Step-by-step guidance asking one relevant question at a time.
  - Strict zero-credential posture: never requests OTPs, UPI PINs, ATM PINs, or banking passwords.
- **Verified Statutory Playbooks**:
  - Official, genuine government-verified references (Cybercrime 1930, cybercrime.gov.in, RBI Circular RBI/2017-18/15, DoT CEIR portal ceir.gov.in, Good Samaritan Law Section 134A).
  - User-controlled progress checklist with persistent state.
- **Official Document Draft Generator**:
  - Formal Bank Dispute Letters (citing RBI limited liability circular) and Lost Phone Police Reports (GD/LDR) with explicit `[PLACEHOLDERS]` and mandatory "Draft — Review before submission" watermark.
- **Incident Timeline & History**:
  - SQLite async persistent storage.
  - History viewer, single-record deletion, and total data purge controls.
- **Zero-Secret Bootstrap**:
  - The entire application starts immediately via `docker compose up --build` without requiring paid API keys or a `.env` file.
  - Dedicated root health check at `GET /health`.

---

## 2. Partially Implemented (Prototype Scope Limitations)

- **Regional Speech Recognition Quality**:
  - Relies on browser-native SpeechRecognition engines. Accuracy varies across different mobile operating systems and browsers (Safari vs. Chrome/Brave).
- **Offline Mode**:
  - Local database functions offline, but browser speech recognition may require active network connectivity depending on the device OS.
- **Static Playbook Scope**:
  - Three comprehensive playbooks are currently active (Financial Fraud, Lost Phone, Road Accident). General civic and consumer court grievances route through standardized fallback guidance.

---

## 3. Planned for Production Startup Scale

Architecture and engineering milestones for enterprise/consumer launch:

- **Dedicated Indic Streaming ASR & Speech-to-Intent**:
  - Deploy fine-tuned Whisper / IndicConformer / Bhashini streaming models via WebSocket for zero-latency code-switching and dialect adaptation.
  - Custom acoustic noise cancellation tailored to noisy Indian street environments.
- **Production Database & Multi-Tenancy**:
  - Migrate repository layer from SQLite to PostgreSQL with `pgvector` for playbook semantic search and distributed clustering.
- **Official API & Direct Integration Pipeline**:
  - Partner with telecom operators and banking APIs (Account Aggregators / NPCI Bharat BillPay) to provide one-tap authorized dispute handoffs.
  - Integration with State Citizen Police Portals via standard DigiLocker / CCTNS APIs.
- **Enterprise Security & Privacy Compliance**:
  - End-to-end client-side encryption (E2EE) for incident transcripts.
  - ISO 27001 & Digital Personal Data Protection Act (DPDP Act, 2023) compliant retention and automated shredding policies.
  - Role-based access control (RBAC) and audit logging for institutional support workers.
- **Verified Playbook Freshness Monitor**:
  - Automated crawling of gazette notifications from RBI, TRAI, and Ministry of Road Transport to flag regulatory amendments.
