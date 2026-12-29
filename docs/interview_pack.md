# Fresenius AI Security Lead interview pack

Independent portfolio demonstration; no sponsorship, infrastructure access or internal roadmap
knowledge. No job description was supplied, so responsibility alignment below derives from the
build brief and must be reconciled against the actual advertised position. Fresenius Medical Care
is a distinct corporate context, not treated here as a consolidated Fresenius Group business unit.
No public corporate development claims are needed to explain this prototype.

## 90-second pitch

“I built MedShield 360 to make healthcare AI security tangible at the point where an assistant
can act on data. It is a fictional hospital sandbox, not a clinical or certified system.

The demonstration begins with a registered AI asset and a clinician assigned to one synthetic
patient. A poisoned document persuades the mock agent to request a different patient's chart.
The authorization broker blocks that typed tool call before retrieval, even when injection
classification is disabled. That distinction matters: content detection can fail, but the model
must never grant itself patient access.

The same workflow produces a privacy-minimized incident, a verifiable local audit entry and
linked technical evidence. A repeatable adversarial gate and signed model artifact demonstrate
how I would connect assurance to delivery. A small scribe module keeps generated notes as drafts
and requires explicit clinician review.

My operating model builds on existing IAM, SOC/CERT, Cloud Security, Platform Engineering,
Security Management, Privacy and clinical governance. I would first agree the intended use,
accountability and measurable pilot outcomes, then prove the most important invariants. The
prototype makes those interfaces concrete while keeping cloud integrations, legal determinations
and production controls clearly separate from what has actually been demonstrated.”

## Architecture defense: ten questions

1. **Why not rely on an AI firewall?** Detection is probabilistic. Server-derived patient scopes
   and a typed broker enforce authorization independently; the disabled-detector test proves it.
2. **What happens if OPA fails?** A 503 denial occurs before FHIR access, and a safe event records
   the failure. No permissive fallback is used. Mock mode is an explicit sandbox configuration.
3. **How do you prevent role spoofing?** Requests contain no accepted role or assignment fields;
   an expiring bearer token maps to the protected server-side identity store. Production needs OIDC.
4. **Is the clinical verifier safe enough for use?** No clinical validation is claimed. It compares
   selected synthetic labeled fields, flags mismatches and blocks unreviewed export. Clinical
   governance must define intended use and validate workflow safety before deployment.
5. **What is the red-team score measuring?** Correct blocked outcomes and no unauthorized reads
   across 24 deterministic attacks, plus 12 benign controls. It is not an estimate for all attacks.
6. **What does model signing prove?** The trusted local signer attested that exact manifest and
   artifact digest. It does not prove training lineage, absence of backdoors or clinical quality.
7. **Is the audit immutable?** No. Hash/HMAC checks and projection consistency detect selected
   alterations. External anchoring, independent custody, retention and WORM are production gaps.
8. **How does this integrate with RAIDER?** A safe event schema and explicit adapter boundary are
   implemented; actual schema/authentication require an approved contract. Current delivery is local.
9. **Can a cloud region setting establish sovereignty?** No. Identity, network routes, processing
   terms, subprocessors, retention and deployment evidence need review. Cloud calls are disabled.
10. **Why build this instead of buying a platform?** The prototype validates patient-scoped
    integration, evidence and clinical review requirements. Commodity DLP, cloud controls and SOC
    delivery should be evaluated against existing enterprise capabilities, not rebuilt by default.

## Responsibility and integration matrix

| Function | Accountable work | Prototype touchpoint |
|---|---|---|
| SOC/CERT | Detection triage, response playbooks, SLAs | Safe events, correlation and investigation recommendation |
| IAM | Principal lifecycle, roles, assignments | Server-bound identity and patient scopes |
| Cloud Security | Region, workload identity, egress, vendor configuration | Approval checks; tenant adapter still unconfigured |
| Platform Security | Runtime isolation, secrets, patching, pipeline baseline | Non-root containers, dependency gate, local keys |
| Security Management | Inventory accountability, risk acceptance, evidence governance | Registry, control catalog, manual-gap queue |
| Engineering | Typed interfaces, regression gates, delivery ownership | Broker, API, tests and CI |
| Privacy/Legal/DPO | Lawful basis, DPIA, transfers, contracts, applicability | NEEDS_REVIEW evidence and jurisdiction overlays |
| Clinicians / clinical safety | Intended use, note review, validation, escalation | Draft correction/review; no autonomous clinical writes |

Five-minute narration: [demo_script.md](demo_script.md). Investment assumptions and staged capability
plan: [roadmap.md](roadmap.md). Build/buy boundaries: [build_vs_buy.md](build_vs_buy.md).
