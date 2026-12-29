# Current acceptance update

The gap-repair checkpoint passes 45 Python tests, 13 Rego tests and the 24/12 corpus.
Azure/Bedrock adapters are now implemented and tested with mocked SDK/HTTP responses; live tenant
connectivity remains NOT_TESTED/BLOCKED_CONFIGURATION. See docs/prompt_gap_analysis.md and
IMPLEMENTATION_STATUS.md for current scope. The initial acceptance trace below is historical.

# Acceptance trace and unresolved gaps

| Requirement | State | Evidence |
|---|---|---|
| P0 no-key setup, seed, demo | PASS | reports/verification.json and command logs |
| Tests and lint | PASS | reports/verification-1.txt and verification-2.txt |
| Patient scope before read | PASS | test_denied_before_read, detector-disabled test |
| Canonical OPA rules | PASS | reports/verification-9.txt |
| Runtime policy outage denies | PASS | reports/compose-smoke.txt |
| Safe persisted incident and audit | PASS | audit/projection/tamper tests |
| Empty evidence cannot claim compliance | PASS | test_no_evidence_without_artifacts |
| Backend-driven nine-page UI | PASS | reports/ui-smoke.txt |
| Scribe mismatch and authenticated review | PASS | tests/test_p1.py |
| Corpus and negative regression gate | PASS | reports/redteam.json; tests/test_p1.py |
| Model signature/hash and tamper | PASS | reports/verification-6.txt |
| Jurisdiction catalog and manual gaps | PASS, illustrative | controls/ and docs/legal_scope.md |
| Live Azure/Bedrock smoke | NOT_CONFIGURED | commands exit 2; no request sent |
| Live enterprise/EHR/SOC connectors | OUT_OF_SCOPE | docs/cloud_integration.md |
| Full FHIR profile validation | NOT_IMPLEMENTED | FHIR R4-shaped synthetic bundles only |
| Verified ATLAS enrichment | NOT_IMPLEMENTED | Empty atlas arrays, no invented IDs |
| Presidio / ModelScan / external redteam frameworks | NOT_RUN | Reduced regex and built-in corpus only |
| PostgreSQL/migrations/Terraform | PLANNED | Not needed for local P0 |
| Clinical/legal/production readiness | NOT_ESTABLISHED | Manual governance and production gaps |
| Hosted GitHub Actions run | NOT_TESTED | Workflow supplied; equivalent local commands executed |
| Universal cold-start under five minutes | NOT_GUARANTEED | Depends on internet/cache/hardware; Compose tested here |

Security review: two medium issues were independently reproduced and fixed. Remaining risks include
host/key trust, no external ledger anchor, crash consistency across review persistence, missing rate
limits, local secrets, no clinical validation, incomplete privacy detection and no production controls.
No regulatory certification follows from these PASS entries.
