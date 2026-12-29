# Architecture and boundaries

```mermaid
flowchart LR
 UI[Streamlit authenticated session] --> API[FastAPI]
 API --> Registry[Approved asset registry]
 API --> Broker[Typed tool broker]
 Broker --> OPA[OPA or explicit test-only mock policy]
 Broker --> FHIR[Synthetic FHIR SQLite store]
 API --> Provider[Deterministic mock provider]
 API --> Audit[HMAC hash-chain ledger]
 Audit --> SOC[Local simulated SOC]
 API --> Evidence[Technical evidence with manual gaps]
```

Untrusted boundaries are HTTP bodies, retrieved documents, provider output and agent tool requests.
Authentication binds roles and patient assignments on the server. Policy precedes record reads.
No model has a database connection. Sensitive tool writes are denied. Audit entries contain identifiers
and decision metadata, not clinical text, credentials or request bodies. Streamlit calls the API.
SQLite is a single-node sandbox store. Local filesystem administrators remain trusted.
Cloud adapters must reject missing configuration without fallback; tenant integration is not implied.

## Layout refinements

The implementation remains at the workspace root. Related small modules are consolidated:
`persistence/db.py` contains SQLAlchemy records and the locked audit chain;
`main.py` and `api_extra.py` contain HTTP routes; `scribe/service.py` contains draft verification
and lifecycle transitions. `dashboard/app.py` implements the nine views and root `ui.py` is the
requested entry point. Tests are grouped by behavior directly under tests. This avoids dozens
of empty forwarding files while preserving the required enforcement boundaries.
SQLite is the only supported database; no PostgreSQL migrations/profile are represented as ready.
The provider protocol and CloudBinding are implemented, but tenant SDK calls remain unavailable.
