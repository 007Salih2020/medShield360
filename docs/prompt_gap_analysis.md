# Original specification versus implementation

Review date: 2026-10-18. `initial_prompt.md` was originally **0 bytes**. Its replacement is an index
to the supplied master prompt, playbook and annex. Those documents govern this comparison.
There is no meaningful “100% healthcare compliance” completion score: software features, clinical
validation, legal applicability and enterprise integration are different deliverables.

| Master section | Implemented and evidence | Remaining boundary |
|---|---|---|
| 0. Execution contract | Source implemented; checkpoint logs and tests in reports/ | Hosted CI is supplied but not run on GitHub |
| 1. Mission / positioning | Discover, enforce, test, detect, prove; interview pack | Independent fictional project, no corporate access or claimed savings |
| 2. Engineering / safety | Server scopes, denial before reads, synthetic seeds, safe events, human review | Local credentials; production identity, quotas and infrastructure controls remain |
| 3. Stack | FastAPI/Pydantic, SQLAlchemy/SQLite, Streamlit, OPA, pytest/Ruff, Compose | PostgreSQL and optional NLP/scanner packages not implemented |
| 4. Architecture | Typed tool broker and provider boundary; diagrams | Single-node local persistence; no enterprise network deployment |
| 5. Repository | Working app, policies, fixtures, controls, dashboard, scripts, tests, docs, CI | Related modules consolidated rather than creating empty forwarding files |
| 6. Domain/API contracts | Strict request schemas, OpenAPI and working endpoints | Some stored/output entities remain structured JSON rather than separate versioned Pydantic classes |
| 7. AgentGuard P0 | Assigned read, injected cross-patient attempt, denied writes, policy outage | Cloud workflows use bounded deterministic tool routing; no unrestricted cloud agent |
| 8. ScribeShield P1 | Draft, selected facts, corrections, clinician review, export; atomic review/audit writes | Not clinically validated; cloud phrasing may trigger conservative mismatch findings |
| 9. RedTeam P1 | 24 adversarial + 12 benign cases, real measurements, failing gate regression | Larger corpus / external frameworks remain expansion work, not universal coverage |
| 10. ModelPassport P1 | Harmless JSON, SHA-256/Ed25519, trusted key, tamper rejection | No ModelScan execution, proprietary weight access or automatic release approval |
| 11. SOC / evidence | Safe events, local SIEM, audit chain/projection checks; new decision/review artifacts hash-bound | No external WORM anchor or real RAIDER/Sentinel delivery; ATLAS IDs left empty pending verification |
| 12. Compliance | 23 framework entries, 22 controls, distinct crosswalks, jurisdiction/sector filters, framework gap counts, manual-review records | Illustrative mappings only; licensed standards/full clause coverage/current legal review not established |
| 13. Dashboard | Nine original workspaces plus public overview, framework catalog and Connections | Protected assessment/workflow data requires login; public catalog is not live compliance evidence |
| 14. Developer experience | One-click localhost:8502, port fallback, scoped caches, env template, lock, non-root Compose | Five-minute clean download depends on network; no public production deployment |
| 15. CI/security | Regression, policy, dependency, tamper and evidence gates; independent review | No production penetration test or hosted CI execution |
| 16. Demo | Executable five-step demo, actual incidents and exports | Mock AI is labelled; cloud calls require separate approval/configuration |
| 17. Acceptance | P0 local workflow and P1 core verified; source/test logs in reports/ | Live tenant success is not claimed; see Connections for actual configuration and smoke history |
| 18. Documentation | README Super Walkthrough, runbook, threat model, legal scope, roadmap, RACI, pitch, questions | No actual vacancy text supplied; alignment is against the brief |
| 19. Reporting | Exact commands, results, generated paths and limitations recorded | No regulatory certification or real-hospital integration claimed |

## Fixed in this gap-repair pass

- Public overview and framework catalog replace the login-only first impression; authentication remains enforced.
- Distinct framework-control mapping and inherited EU/global filters replace the overly generic catalog view.
- A patient denial no longer counts automatically as region/tool evidence; tampered audit evidence suppresses status.
- Framework applicability reviews can be recorded with rationale, reviewer identity, time and an external reference.
- Azure OpenAI SDK, Entra/managed identity and Bedrock Converse adapters implemented with no provider fallback.
- Azure key-name alias, safe configuration diagnostics, explicit approvals, region/host/model binding and admin smoke tests.
- Existing `.env` is passed only to the API container; UI receives no cloud credentials. Secret values are not exported.
- Inventory registration/change history and executive evidence/red-team counts added; reviewed drafts persist atomically.
- Renamed project folder repaired; stable Compose project name preserves existing data and tokens.
- Missing `.env.example` restored without overwriting user credentials.

## Framework scope

GDPR/DSGVO, BDSG, §391 SGB V, EU AI Act, EHDS, NIS2/BSIG, conditional MDR/IVDR and HIPAA/HITECH,
Spain LOPDGDD, France HDS and UK GDPR/DPA are mapped alongside ISO 42001, ISO 27001, NIST AI RMF
and grouped optional standards/methodologies. Pharma adds Annex 11/GxP. DORA is explicitly conditional
financial-sector context. **Mapped** does not mean all clauses are tested, applicable or fulfilled.

## What still needs your environment or qualified reviewers

Azure needs the actual deployment region and approved exact resource host, authentication, and a
recorded cloud approval. Bedrock us-east-1 is not silently added to the EU allowlist. No live call
is made solely because keys exist. Corporate contracts, legal basis, DPIA, entity thresholds,
clinical validation, retention/restore evidence and real connector contracts cannot be fabricated.
P2 EHR/SAP/Avelios, Terraform, PostgreSQL, external scanner/red-team tooling remain explicitly planned.
