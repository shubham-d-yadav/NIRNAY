# NIRNAY Labs - System Architecture Document

## 1. Context and Goals
NIRNAY Labs is engineered as an autonomous decision and transaction system driven by natural spoken inputs. It targets high-throughput and high-precision use cases where speech in mixed Indian languages (Hinglish, Hindi, regional dialects) is translated into validated, legally and mathematically sound actions.

### Core Objectives
1. **Low Latency Processing**: Sub-second round-trip from voice transcript completion to structured decision synthesis.
2. **Deterministic Computation**: 0% hallucination rate on arithmetic, billing, taxation, and statutory rules by offloading domain logic to verified state machines.
3. **Auditability and Traceability**: Every decision carries a unique hash, timestamp, user context, input transcript, and state transition graph.
4. **Security & Zero Secrets**: Strict zero-trust posture with environment-based configuration, role-based access tokens, and zero hardcoded credentials.

---

## 2. Hexagonal Architecture (Ports and Adapters)

NIRNAY is partitioned into clear abstraction boundaries:

```
┌─────────────────────────────────────────────────────────────┐
│                      Presentation Layer                     │
│  - REST API Controllers (FastAPI)                           │
│  - WebSocket Streaming Audio Ingestion Handler              │
│  - Next.js Web Client UI                                    │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│                      Application Layer                      │
│  - Voice Intent Orchestrator                                │
│  - Transaction Lifecycle Coordinator                        │
│  - Audit and Telemetry Dispatcher                           │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│                        Domain Layer                         │
│  - Decision State Machine                                   │
│  - Invoicing, Taxation & Ledger Models                      │
│  - Civic Grievance Verification Rules                       │
│  - Value Objects (Money, Currency, GSTIN, IdempotencyKey)   │
└──────────────────────────────┬──────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────┐
│                    Infrastructure Layer                     │
│  - Speech Recognition Adapters (Wispr Flow / Whisper)       │
│  - LLM Semantic Entity Extraction Adapter (Gemini / Claude) │
│  - Persistence Adapter (SQLAlchemy 2.0 Async, SQLite/Postgres│
│  - Document Generator (PDF Invoicing Engine)                │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. Decision Pipeline Lifecycle

```mermaid
sequenceDiagram
    autonumber
    actor User as User / Client
    participant API as Ingestion Gateway
    participant ASR as Wispr Flow / Speech Adapter
    participant Parser as Semantic Intent Parser
    participant Engine as Nirnay Decision Engine
    participant Store as Transaction Store
    participant Dispatch as Execution Dispatcher

    User->>API: Post Voice Input (Audio or Streaming)
    API->>ASR: Process Audio Stream
    ASR-->>API: Canonical Transcript (Indic / Code-Mixed)
    API->>Parser: Parse Entities & Action Intent
    Parser-->>API: Raw Intent Payload (Amounts, Parties, Verbs)
    API->>Engine: Evaluate Action Rules & Invariants
    Engine->>Engine: Verify Arithmetic, Tax & Ledger Rules
    Engine-->>API: Verified Decision State (Status: READY_TO_EXECUTE)
    API-->>User: Return Summary + Audio Confirmation Prompt
    User->>API: Confirm Action (or Auto-execute if pre-approved)
    API->>Store: Persist Action with Idempotency Key
    API->>Dispatch: Trigger Invoices / WhatsApp / Webhook
    Dispatch-->>User: Return Generated Artifact (Invoice / Receipt / Tracking ID)
```

---

## 4. Security & Compliance
- **Zero Hardcoded Secrets**: Scanned continuously with automated secret detection.
- **Input Sanitization**: Strictly typed Pydantic v2 schemas reject malformed or adversarial payloads.
- **Idempotency Guarantee**: Prevents duplicate double-entry debits or multi-billing from packet retries.
