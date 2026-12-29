# MedShield 360 — Phased Coding-Agent Playbook
**Companion to:** `01_MEDSHIELD360_MASTER_AGENT_PROMPT.md`

## How to use this with Codex CLI, Kiro, Cursor, Claude Code, or a similar agent

1. Create an empty folder `medshield360/` and open it with a coding agent that has file-system and terminal permission.
2. First provide **the entire Master Build Prompt** as the engineering contract (as a file attachment or pasted content). Ask the agent to reference the file rather than repeat it in the chat.
3. Send **one phase prompt at a time** (below). Review the acceptance report and run commands locally before moving on. If your agent reliably manages long tasks autonomously, use the single-shot instruction after it has read the master.
4. Start in mock mode; do not paste API keys into chat. Add live Azure OpenAI/AWS Bedrock configuration **only after** the no-key demonstration works.
5. If the agent gets stuck, use the recovery and self-review prompts at the end. Require it to keep `IMPLEMENTATION_STATUS.md` current.

## Phase 0 — Repository and truthful scaffolding

> Read the Master Build Prompt in full. Implement Phase 0 in the current workspace; write files directly, don't merely show examples. Create repository structure, `pyproject.toml`, `.gitignore`, `.env.example`, config loader, a `GET /health` and `GET /ready` FastAPI app, logging sanitization baseline, initial `README.md`, `Makefile` and Docker Compose for API/OPA/UI. Pin or lock tested dependency versions; avoid older hardcoded Azure/Bedrock API examples. Create a failing/passing smoke test for the health route. Run tests and lint; give exact output. Update `IMPLEMENTATION_STATUS.md`. Do not start other features until the scaffold actually boots.

**Gate:** no-key API boots, env loader doesn't expose secrets, health test passes.

## Phase 1 — Synthetic FHIR, AI registry and identity

> Implement seeded synthetic FHIR R4 Patient / AllergyIntolerance / Observation / MedicationStatement records, two patient scopes, authenticated local-demo identities, SQLAlchemy persistence, AI asset registry, transparent risk-scoring formula, and a **scoped** local AI-SDK discovery example. Identity/scopes must be resolved server-side, never trusted from a user-supplied JSON field. Add APIs, tests, README examples, and database seed. Explicitly separate technical internal risk tier from EU AI Act legal classification. Run tests and report observed status.

**Gate:** authenticated doctor can read only assigned synthetic patients; unapproved asset and spoofed identity are rejected.

## Phase 2 — OPA authorization and AgentGuard enforcement

> Implement canonical Rego policies and policy tests, OPA adapter, fail-closed tool broker, typed tools and the deterministic mock AI agent. Ensure *actual attempted tool calls* are intercepted before FHIR reads. Create normal PAT-1001 scenario and malicious document attempt to read PAT-1002. Add provider/region/asset approval enforcement. Add negative test with injection detector disabled, proving patient-level authorization still prevents data access. Simulate denied medication modification without clinician approval. Run `opa test`, Python tests and demo trace; report exact output and any missing OPA executable/Docker blocker.

**Gate:** unauthorized patient data never fetched; security failures deny access; full policy decision visible.

## Phase 3 — Inference gateway, privacy and Azure/Bedrock provider interface

> Implement reusable inference provider abstraction with deterministic mock first, plus Azure OpenAI and AWS Bedrock adapters behind explicit config. Add Presidio/regex PHI screening with reduced-coverage status where NLP packages are absent, injection detection, output checks, data minimization, safe provider error handling and optional `context_docs` as untrusted content. Ensure no unsafe routing/fallback or patient information in logs. Write tests for provider unavailable, wrong region and direct/indirect injection. Add manual opt-in cloud smoke commands that send synthetic, harmless content only; do not perform real calls in normal CI. Verify real SDK usage against installed API signatures, not obsolete examples.

**Gate:** full benign and attack workflow functions offline with no provider keys, and runtime safeguards correctly deny unsafe tool access.

## Phase 4 — SOC/CERT integration and tamper-evident evidence ledger

> Build typed security event schema, incident storage, verified MITRE ATLAS mappings only, RAIDER-compatible configurable adapter (generic schema; never invent proprietary RAIDER endpoint), local simulated SIEM, and incident investigation summaries. Implement auditable HMAC hash-chain ledger with verification, concurrency protections, secure logging and a demonstrated tamper failure. In the dashboard and logs, distinguish persisted/queued/delivered/failed/mock events. Add realistic KQL example under docs for later Sentinel integration. Run tests and inspect logs for sensitive content.

**Gate:** blocked access creates an incident and verifiable evidence; edited audit record fails verification; no false RAIDER delivery claim.

## Phase 5 — RedTeam Clinic and ModelPassport DevSecOps gates

> Add at least 24 attack and 12 benign cases initially, measured attack-prevention rate, benign false-positive rate, p50/p95 latency and sample-size disclosures; expand only if the baseline is stable. Add actual regression tests/CI threshold logic. Implement harmless local demo model, SHA-256 digest, Ed25519 signature, passport, trusted public-key verification and tamper script. Test clean-vs-tampered release outcomes. Optional PyRIT, Promptfoo and ModelScan are adapters not prerequisites. Generate machine-readable artifacts and make CI fail on critical invariants. Use authenticated access for redteam endpoints.

**Gate:** failing controls produce non-zero exit code; a tampered artifact can't be promoted; metrics are computed from actual runs.

## Phase 6 — ScribeShield and human review

> Implement fictional transcript-to-draft clinical notes, mock + optional provider, selected deterministic checks for allergies, medication/dose and ungrounded text, and explicit review state. Verify wrong dose and omitted allergy get flagged using synthetic reference transcripts. Separate `draft`, `review`, `approved` lifecycle; only authenticated clinician may approve/correct. Never present the verifier as a medical-device-grade validator. Add tests for unauthorized approval and unreviewed finalization.

**Gate:** safe draft works; incorrect draft flagged; no auto-finalization.

## Phase 7 — Jurisdiction-aware compliance and working UI

> Use the compliance annex and Master Build Prompt to populate `controls/catalog.yaml` and jurisdiction overlays (EU, DE, US, ES, FR, UK). Separate laws from voluntary standards. Add GDPR/DSGVO, BDSG, §391 SGB V, EU AI Act, EHDS, NIS2, MDR/IVDR conditional, HIPAA conditional, ISO 42001, ISO 27001, NIST AI RMF, optional UK/Spanish/French overlays, with Legal/DPO review required. Implement evidence statuses directly from test runs, policy decisions and signed/verified artifacts. Create at least 18 engineering controls with manual-gap tracking. Implement functional Streamlit pages that read the FastAPI/database state. Test that no artifact means no `EVIDENCED` control status and that HIPAA is `NOT_APPLICABLE` or `NEEDS_REVIEW` for a German demo context rather than assumed law.

**Gate:** filtered jurisdiction reports produce meaningful traced evidence, and the UI displays accurate backend data.

## Phase 8 — Launch hardening, interview artifacts and final verification

> Implement documented no-key `make setup`, `make seed`, `make demo`, `make test`, `make redteam`, `make audit-verify`, `make model-tamper-demo`, `make evidence`, `make lint`, `make docker-up`, plus a clean 5-minute scripted walkthrough. Add GitHub Actions for lint, tests, OPA rules, redteam gates, model integrity and evidence artifacts. Write technical architecture, threat model, real-vs-simulated matrix, compliance applicability notes, operations runbook, three-year roadmap, stakeholder RACI, rough investment-case assumptions and 90-second pitch. Run all feasible commands and paste actual outputs without fabricating results. Give a concise list of P0/P1 acceptance checks, missing items, and exact reproduction steps.

**Gate:** reliable local demo; CI gates proven with negative tests; honest limitations and job-alignment narrative.

---

## Single-shot instruction for a capable autonomous agent

> The full Master Build Prompt in `01_MEDSHIELD360_MASTER_AGENT_PROMPT.md` is the binding engineering contract. Implement phases 0–8 in the current repository, writing files and executing terminal commands. Prioritize passing the P0 end-to-end demonstration before P1 additions, testing after each phase. Do not ask permission for routine project decisions. Never use actual patient data or leak secrets. If blocked, describe the blocker, implement the safe local substitute, and track it in `IMPLEMENTATION_STATUS.md`. At the end show real verification results and do not claim cloud, legal, or production compliance achievements that were not tested.

## Independent security review prompt

> Act as a skeptical healthcare AI security assessor. Inspect this repository for fail-open authorization, client-supplied identity, unsafe tool execution, direct FHIR access bypass, prompt-injection/indirect injection, multilingual evasions, log/trace leaks, hardcoded credentials, SSRF in webhooks, cross-region provider fallback, insecure model deserialization, unsigned artifacts, signature-verification bypass, audit log tampering, dependency vulnerabilities and exaggerated compliance claims. Create `reports/security_review.md` with severity, affected code, evidence, fix, and verification test. Implement fixes and add regression tests; rerun tests. Distinguish scope-limited demo risks from production blockers.

## Gap-repair prompt

> Compare the current repository against every numbered acceptance criterion in the Master Build Prompt. Mark each `PASS`, `FAIL`, `NOT_TESTED`, or `OUT_OF_SCOPE`, with file/test evidence. Start with the top three FAIL items that block the five-minute no-key demonstration. Implement only those fixes, run targeted tests and update `IMPLEMENTATION_STATUS.md`. Do not add new features or redesign the UI until the blockers are fixed.

## Real cloud smoke test prompt (after the offline build succeeds)

> Add two disabled-by-default, manual smoke commands for Azure OpenAI and AWS Bedrock. Read endpoint/deployment/model/access-region from environment or approved cloud identities. Perform ONE harmless synthetic test each; never include real patient data and never print tokens. Reject or skip if required settings are absent. Record actual provider, region, model, latency, decision and test outcome without inventing data-sovereignty claims. Do not run these tests on untrusted pull requests.

## Fresenius interview preparation prompt

> Use the actually implemented MedShield 360 repository and the Fresenius AI Security Lead job description. Write a 90-second first-person pitch; exact 5-minute demo narration; a ten-question architecture defense with technical answers; a 3-year roadmap with staffing/vendor/tool categories and rough, explicitly hypothetical assumptions; SOC/CERT–IAM–Cloud–Platform–Security Management integration responsibilities; and a mapping between requirements and verified demo evidence. Keep public Fresenius context separate from hypotheses. Avoid presenting MedShield 360 as a currently deployed Fresenius system or claiming the user's existing RAIDER/Control Tower integration is functioning unless integration tests prove it.

## Recommended workflow

**Day 1–2:** Phases 0–2 (working blocked attack)  
**Day 3–4:** Phases 3–4 (gateway and incident)  
**Day 5–6:** Phase 7 core evidence + minimal UI (even if completed earlier than planned sequence)  
**Day 7–10:** Phases 5–6, more UI, CI and interview materials  
**Next:** Phase 8 hardening and cloud smoke tests.

These are **planning estimates, not promises**. Delay optional adapters or advanced UI until the attack → deny → incident → evidence chain is reproducible.
