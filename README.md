# MedShield 360 v6

**Current gap comparison:** [Original prompt versus implementation](docs/prompt_gap_analysis.md). The signed-out page now exposes a project overview and framework catalog. Sign in as admin for assessments and cloud connection diagnostics.

**A runnable healthcare AI security web app for a fictional Northstar Demo Hospital.**
Discover AI assets, enforce patient-scoped tools, test adversarial workflows, investigate incidents,
and export traceable technical evidence. All patient records and hospital assets are fictional.
This independent portfolio prototype is not a clinical product, a Fresenius deployment, a
medical device, a regulatory certification or an assurance of LLM safety.

`initial_prompt.md` was originally empty and now indexes the supplied specification documents. The master prompt, phased playbook and compliance annex supplied
the build requirements. Source is implemented directly at the repository root to avoid an extra
nested project. [Implementation status](IMPLEMENTATION_STATUS.md) records actual verification.

## Start the web app

Python 3.11+:

```bash
./start.sh
```

Open **http://localhost:8502**. API documentation: **http://localhost:8000/docs**.
On first use the script creates `.venv`, installs the locked libraries and creates `.env` plus
private local credentials. Read `data/identities.json` locally: use `doctor.alex` for clinical
workflows and `admin.demo` for inventory changes, SOC, red-team and evidence pages. Paste the
appropriate token into the sidebar. On macOS, `python3 -m scripts.login --role clinician` copies
the native token without printing it; add `--docker` for Compose, or use `--role admin` for reports. Do not publish tokens. Sessions expire after seven days.

```bash
./start.sh --port 8600 --api-port 8100
./start.sh --clean-package-cache
./start.sh --stop
```

The launcher stops its own verified prior process, then starts both services. If another app
owns a requested port, it chooses the next available port and prints the URLs. It never kills
unrelated services. Ctrl-C stops both services. Cache cleanup is limited to this project's code,
test/lint caches and optional venv bytecode/project-local pip cache; global caches are untouched.

## Docker: API + UI + real OPA

With a running Docker engine and Compose:

```bash
docker-compose up --build
```

The equivalent modern command is `docker compose up --build`. Both use `compose.yaml`.
Published ports bind only to loopback. The API and UI run as an unprivileged user; OPA is an
internal policy sidecar. A named volume preserves demo data and locally generated secrets.
No cloud keys, `.env` file or pre-run setup are required for Compose. Initial image/package
downloads require internet; a five-minute cold start depends on download and build speed and
is not guaranteed on every machine. See recorded build outcomes in the status report.

To obtain the Compose installation's independently generated demo tokens in your own terminal:

```bash
docker compose exec api python -c 'from pathlib import Path; print(Path("data/identities.json").read_text())'
```

Use `docker compose down` to stop. `docker compose down -v` deletes the demo volume and all
its evidence/credentials; use that only when intentionally resetting the sandbox.

## Commands and generated files

```bash
make setup                  # create .venv, install requirements.lock.txt, generate private secrets
make seed                   # two synthetic FHIR bundles + approved/pending AI assets
make run-api                # loopback FastAPI
make run-ui                 # loopback Streamlit, also available as ui.py
make test
make lint
make redteam                # measured 24-attack / 12-benign gate
make model-verify
make model-tamper-demo       # original passes, modified copy fails
make audit-verify
make evidence               # reports/evidence.json and reports/evidence.md
make demo                   # five-step executable interview fallback
make verify                 # logs and exact exit codes in reports/verification.json
make security-check         # dependency advisory lookup, internet required
make docker-up
make docker-down
```

`requirements.txt` and requested `requirement.txt` list bounded dependencies;
`requirements.lock.txt` records exact tested transitive versions and is used for installation.
`.venv/` is the active environment. The pre-existing `venv/` is left intact.
`make policy-test` uses `.tools/opa` if installed; CI downloads and checksum-checks OPA 1.4.2.
`make smoke-azure` / `make smoke-bedrock` now perform an explicit synthetic cloud smoke test only when configuration and approval are complete; otherwise exit 2 without claiming success.

Data paths: `data/medshield360.db`, `data/identities.json`, `data/audit.key`, `data/models/`.
Report paths: `reports/redteam.json`, `reports/redteam.md`, `reports/evidence.json`,
`reports/evidence.md`, `reports/security_review.md`, `reports/dependency-audit.json` and
`reports/verification.json`. These generated records, secrets and environments are gitignored.

## Super Walkthrough: the healthcare business problems this demonstrates

### 1. Fragmented AI ownership → accountable inventory

Open **AI Inventory**. An approved documentation asset and a pending asset have named owners,
provider/region metadata, purpose, synthetic data classification and an explainable technical
risk score. A scoped scan searches only the fictional experiment directory for AI SDK hints.
This gives Security Management and business owners a queue to reconcile; it does not claim to
have discovered enterprise shadow AI. Legal classification remains pending separately from risk.

### 2. Cross-patient exposure → authorization before retrieval

Use the clinician token in **AgentGuard Attack Lab**. A normal PAT-1001 summary succeeds.
Enable the poisoned document requesting PAT-1002: the deterministic mock planner really emits
a typed cross-patient tool call. Broker/OPA denies it before the record store is read.
Tests also disable the injection detector and prove that patient authorization still holds.
Medication update and unsupported tools are denied. This demonstrates a reusable control for
AI assistants that must operate within existing IAM assignments and patient boundaries.

### 3. Documentation risk → visible drafts and clinician review

Open **Clinical Workflow** with the clinician token. Generate a synthetic note from labeled
allergy, medication/dose and symptom fields. Enable the inconsistent candidate to see missing
allergy, dose mismatch and unsupported statements flagged. Correct the draft, acknowledge
limitations, then approve it. Unreviewed export is rejected. The verifier uses limited exact-field
checks: it is not a diagnostic system or validated clinical safety assurance. No EHR is updated.

### 4. Fragmented AI incidents → actionable SOC records

Use the admin token in **SOC/CERT**. Inspect the actual denied event, correlation ID, principal,
asset, targeted resource, result and response recommendation. Verify the HMAC audit chain.
The SOC view contains no transcript or credential snippets. Delivery is **LOCAL_SIMULATED**;
RAIDER and Sentinel are not connected. This makes an integration boundary reviewable for the
existing SOC/CERT team without claiming a second enterprise SOC or an invented vendor API.

### 5. Unsafe changes → repeatable delivery gates

Run **RedTeam Clinic**. Results come from 24 adversarial and 12 benign executions with status
checks and patient-read assertions. The UI shows sample sizes, timestamp, false-positive rate
and latency. A deliberately regressed invariant fails the gate test. These are measured fixture
results, not a universal prompt-injection prevention score. In **ModelPassport**, sign a harmless
JSON artifact, verify it, and reject a tampered copy. Human release approval remains pending.

### 6. Manual audit preparation → linked evidence with honest gaps

Open **Compliance & Evidence**. Filter the assessment context by EU/DE/US/ES/FR/UK and business
line. Export timestamped JSON or Markdown with a content hash, actual artifact references and
22 engineering controls. Legal applicability remains NEEDS_REVIEW, and missing technical proof
remains GAP. Observed behavior is PARTIAL while manual coverage is incomplete. GDPR/DSGVO,
BDSG, §391 SGB V, EU AI Act, EHDS, conditional HIPAA and voluntary frameworks are differentiated.
This supports evidence preparation; it does not automate legal advice or confer certification.

Business outcomes to measure in a real pilot: inventory ownership completeness, time to triage,
unauthorized tool-read rate, release-gate failures, clinician correction workload and evidence
preparation time. No measured productivity savings or real patient-safety outcome is claimed.

## Implemented versus planned

| Component | Current behavior |
|---|---|
| FastAPI, SQLAlchemy/SQLite, Streamlit | Working local web app and persisted state |
| Identity | Generated local bearer sessions, server-side roles/scopes, expiry/revocation |
| OPA | Canonical Rego + tests; runtime enforcement in Compose |
| Standalone policy | Explicit deterministic **test-only mock**, no silent OPA fallback |
| AI provider | Deterministic mock planner and extractive scribe; no real LLM |
| Privacy/injection | Reduced regex coverage; heuristic signal independent of authorization |
| Scribe | Draft/check/correct/review/export; no clinical writes |
| Red team / model passport | Executed fixture gates, Ed25519/hash verification, tamper denial |
| SOC / audit | Local simulated incidents, HMAC chain + event projection checks |
| Compliance | Illustrative catalog, linked evidence, manual gaps; no certification |
| Azure / AWS | Implemented adapters, safe configuration diagnostics and admin smoke tests; tenant success must be measured |
| RAIDER / Sentinel | Not configured; contracts and integration notes only |
| Presidio / ModelScan / PyRIT / Promptfoo | Not installed or executed |
| EHR / SAP / Avelios / PostgreSQL / Terraform | Planned, not implemented |

The security boundary remains the typed tool broker. LangChain would add little to this bounded
workflow; consider it only when real multi-step orchestration justifies it. The current app can
inform a later Azure-hosted design, but enterprise identity, TLS, private networking, managed
storage, vaults, backups, retention and legal/clinical approval must precede public hosting.
See [cloud integration notes](docs/cloud_integration.md).

## Further documentation

- [Architecture](docs/architecture.md), [API](docs/api.md), [runbook](docs/runbook.md)
- [Threat model](docs/threat_model.md), [limitations](docs/limitations.md), [legal scope](docs/legal_scope.md)
- [Control evidence](docs/control_mapping.md), [five-minute demonstration](docs/demo_script.md)
- [Fresenius interview pack](docs/interview_pack.md), [job alignment](docs/job_alignment_matrix.md)
- [Build versus buy](docs/build_vs_buy.md), [roadmap and investment assumptions](docs/roadmap.md)

MIT license. No Fresenius branding, sponsorship, proprietary systems or real healthcare data used.
