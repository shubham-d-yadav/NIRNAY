# NIRNAY Labs - REST & Streaming API Specification

Version: 1.0.0  
Protocol: HTTP/2 & WebSocket  
Format: JSON (`application/json`)  

---

## 1. Health & Readiness

### `GET /api/v1/health`
Returns the operational status of the service, database connectivity, and active AI adapters.

**Response `200 OK`**:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2026-11-28T15:00:00Z",
  "services": {
    "database": "connected",
    "speech_provider": "available",
    "decision_engine": "operational"
  }
}
```

---

## 2. Voice Ingestion & Intent Extraction

### `POST /api/v1/voice/process`
Ingests audio or pre-transcribed spoken text, extracts business entities, and invokes the NIRNAY decision engine.

**Request (`application/json`)**:
```json
{
  "text": "Ramesh ko 50 bori cement 350 rupaye me becha hai, 5000 rupaye advance mila baki udhaar",
  "language": "hi-IN",
  "audio_base64": null,
  "idempotency_key": "9f1d8c22-b91a-4c91-92b5-ef4a37651a02"
}
```

**Response `200 OK`**:
```json
{
  "intent": "CREATE_INVOICE_AND_LEDGER",
  "confidence": 0.98,
  "decision_id": "dec_89fa7210",
  "status": "PENDING_CONFIRMATION",
  "entities": {
    "counterparty": "Ramesh",
    "item": "Cement",
    "quantity": 50,
    "unit_price": 350.0,
    "total_amount": 17500.0,
    "amount_received": 5000.0,
    "balance_due": 12500.0,
    "payment_mode": "MIXED"
  },
  "verification": {
    "is_valid": true,
    "rules_passed": [
      "POSITIVE_QUANTITY",
      "ARITHMETIC_CONSISTENCY",
      "CREDIT_LIMIT_ACCEPTABLE"
    ],
    "discrepancies": []
  },
  "confirmation_prompt": "Sell 50 bags of Cement to Ramesh for ₹17,500 with ₹5,000 advance and ₹12,500 due. Confirm?"
}
```

---

## 3. Decision Execution & Dispatch

### `POST /api/v1/decision/execute`
Commits a verified decision into the ledger, generates documentation, and triggers external dispatchers.

**Request (`application/json`)**:
```json
{
  "decision_id": "dec_89fa7210",
  "idempotency_key": "9f1d8c22-b91a-4c91-92b5-ef4a37651a02",
  "confirmed": true
}
```

**Response `200 OK`**:
```json
{
  "status": "EXECUTED",
  "transaction_id": "txn_33018eef",
  "ledger_entry_id": "led_48210abc",
  "invoice_number": "INV-2026-0042",
  "artifacts": {
    "invoice_url": "/api/v1/invoices/INV-2026-0042.pdf"
  },
  "executed_at": "2026-11-28T15:00:02Z"
}
```

---

## 4. Ledger & Analytics Queries

### `GET /api/v1/ledger/transactions`
Retrieves paginated ledger entries created via voice decisions.
