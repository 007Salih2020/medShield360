# Threat model

Assets: synthetic patient bundles, caller assignments, registered AI assets, demo signing keys,
clinical drafts, audit chain and evidence. Actors: clinician, restricted scheduler, administrator,
untrusted document author, compromised model and privileged host operator.

| Threat | Enforcement / test | Residual risk |
|---|---|---|
| Patient scope injection | Broker checks before Store.patient; detector-disabled negative test | Mock planner is not general LLM testing |
| Client role spoof | Bearer identity resolved from protected seed; extra JSON fields forbidden | Local secret theft; production OIDC absent |
| Policy outage | 503, no record read, event | Policy sidecar availability and trusted network |
| Tool abuse | Rego allowlist; medication writes denied | No clinical write workflow exists |
| Sensitive logs | Fixed event metadata, no body/header logging; bounded requests | Regex misses some identifiers; disk encryption absent |
| Event manipulation | HMAC chain plus projection equality; collision denial | Host key compromise, tail deletion, no WORM |
| Model tamper | Fixed artifact paths and trusted Ed25519 public key | Local signing authority can re-attest; approval manual |
| Concurrent review | Dedicated file lock and DRAFT transition check | Cross-host concurrency needs database transaction design |
| Cloud SSRF/exfiltration | Cloud integration unavailable; deployment binding validates allowlist | Live egress implementation pending |
| Resource exhaustion | 64 KiB HTTP body cap; bounded input fields | No rate limiting or disk quotas; local-only operation |

No ATLAS technique IDs are asserted without source verification. The event atlas array is empty;
case categories are local taxonomy, not fabricated official mappings. Future ATLAS enrichment
requires versioned reference verification. No arbitrary pickle/model execution is performed.
