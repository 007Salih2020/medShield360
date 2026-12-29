# Build versus buy and vendor assessment

| Capability | Build here | Enterprise decision | Supplier evidence needed |
|---|---|---|---|
| AI gateway | Thin typed broker + patient authorization | Integrate existing API/identity platform | Identity propagation, deny semantics, availability |
| DLP / privacy | Reduced regex fixture baseline | Evaluate established DLP/Presidio/clinical entity tooling | Local-language recall/precision, processing locations |
| Model scanning | Digest/signature; no unsafe loader | Adopt scanner for supported artifact formats | Format coverage, sandboxing, CVE/update cadence |
| AI-SPM / discovery | Fixed demo directory scan | Reuse cloud inventory and AI-SPM where justified | Discovery scope, access privileges, ownership workflow |
| AI firewall | Small heuristic observation | Benchmark commercial or open guardrails | Independent attacks/benign controls and drift evidence |
| SOC connector | Local event contract | Reuse enterprise ingestion and response tooling | Real schema, auth, receipts, retries, SLAs |
| Clinical verification | Exact-field synthetic demonstration | Clinical governance-led evaluation | Intended use, validation protocol, error severity |

Do not count existing enterprise SOC/IAM services as new organizations. Assess data flow, vendor
lock-in, operational ownership, cost per request, latency, false positives, exit plan, retention,
subprocessors, audit rights and contractual requirements before selecting products. No vendors
were purchased, benchmarked against competitors or connected in this build.
