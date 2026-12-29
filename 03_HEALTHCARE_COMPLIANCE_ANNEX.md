# MedShield 360 — Healthcare Jurisdiction & Compliance Annex
**Audience:** Coding agent, technical reviewer, DPO/Legal reviewer and AI Security Lead interviewer.  
**Purpose:** Framework inventory and *illustrative engineering-control mapping*, not legal advice or certification.  
**Review date:** 18 October 2026. Verify consolidated laws and local implementation before production decisions.

## 1. Regulatory terms and applicability

- **GDPR = DSGVO** (German: Datenschutz-Grundverordnung). The German federal **BDSG** complements rather than replaces GDPR. **GIDR** is not the standard name for the German privacy legislation.
- **Germany's current hospital cybersecurity provision is § 391 SGB V**, formerly § 75c SGB V. Don't embed the outdated number as the primary current citation.
- **HIPAA** governs qualifying US covered entities/business associates; do not treat it as the governing law for a German hospital merely because healthcare data is processed.
- **EU AI Act** rules depend on system use, actor roles, risk class, current amendments and application dates. A scribe is not automatically a high-risk medical device.
- **EHDS** has staged application. Do not mark it fully applicable to every EHR dataset in October 2026.
- **MDR/IVDR** apply conditionally to regulated medical devices and diagnostic products. A technical research prototype has no CE marking.
- **NIS2/BSIG** legal classification depends on national implementation and organization/entity size/type and thresholds.
- Distinguish **law/regulation**, **contractual/industry standard**, **security methodology**, **voluntary assurance scheme**, and **future roadmap**.

## 2. Suggested jurisdiction catalog

| Jurisdiction / sector | Framework | Type | Product treatment |
| --- | --- | --- | --- |
| EU | GDPR (EU) 2016/679 / German label DSGVO | Binding regulation if scope criteria met | Core privacy mapping with Legal/DPO review |
| Germany | BDSG; appropriate state privacy and hospital statutes | National/state legal overlay | DE-specific catalog and review queue |
| Germany hospitals | § 391 SGB V; applicable B3S | Law / optional standard approach | Hospital IT security overlay |
| Germany | BSIG / NIS2 implementation; critical infrastructure if in scope | Conditional legal | Applicability questionnaire, no blanket assertions |
| EU | EU AI Act (EU) 2024/1689, as amended | Conditional risk- and role-based regulation | AI system classification workflow, manual legal confirmation |
| EU healthcare | EHDS (EU) 2025/327 | Staged regulation | Interoperability and governance roadmap |
| EU medical devices | MDR (EU) 2017/745, IVDR (EU) 2017/746 | Conditional regulation | Medical device determination review |
| EU life sciences | EU GMP Annex 11, applicable GxP | Regulated-sector standards/rules | Optional pharma manufacturing overlay |
| United States | HIPAA Privacy / Security / Breach Notification, HITECH | Conditional US legal | US overlay; BAA, PHI and incident mapping |
| United States | FTC Health Breach Notification Rule | Conditional US legal | Consumer health apps not covered by HIPAA, applicability review |
| Spain | GDPR + LOPDGDD Organic Law 3/2018 | National overlay | Optional ES healthcare layer |
| France | GDPR + HDS health-data hosting requirements as applicable | National overlay | Optional FR hosting layer |
| United Kingdom | UK GDPR + Data Protection Act 2018; NHS DSPT if in scope | Separate national regime / sector toolkit | Optional UK deployment overlay |
| Global | ISO/IEC 27001, 27002, 27701, 42001, 23894 | Standards/guidance | AI/ISMS/privacy governance evidence crosswalk |
| Global | NIST AI RMF, NIST CSF, MITRE ATLAS, OWASP | Voluntary frameworks / methods | Threat model, testing and risk methods |
| Med device / pharma | ISO 13485, ISO 14971, IEC 62304, IEC 81001-5-1, GAMP 5 | Conditional sector standards / guidance | Future device/pharma extension |
| Financial-sector edge case | DORA | Sector-specific EU regulation | Not a default healthcare requirement |

## 3. Engineering control examples with traceable evidence

Mapping references below are **illustrative**: code the source URL, status and legal-review flag for each. A passing unit test does not establish fulfillment of an entire law/standard clause.

| Control ID | Testable engineering control | Example evidence | Candidate mapping |
| --- | --- | --- | --- |
| MS-ID-01 | Authenticated identities bound server-side | AuthN unit tests, session claims schema | ISO 27001 access control; HIPAA access control where applicable |
| MS-ABAC-02 | Patient-specific authorization before data retrieval | OPA deny decision + no DB-read trace | GDPR Art. 5/25/32, BDSG where applicable, HIPAA technical safeguards |
| MS-AI-03 | AI asset registered and approved before inference | Asset state, policy deny tests | ISO 42001, NIST AI RMF Govern |
| MS-RISK-04 | Independent technical tier and legal assessment | Scoring explanation, legal-review queue | NIST AI RMF Map; EU AI Act classification review |
| MS-DATA-05 | Purpose/data minimization prior to LLM call | Synthetic fields removed, test results | GDPR Art. 5/25, HIPAA minimum necessary as applicable |
| MS-PHI-06 | Tested identifier detection and masking | Labeled synthetic dataset, precision/recall | GDPR Art. 9/32; HIPAA privacy/security safeguards |
| MS-REGION-07 | Explicit model/provider/region allowlist | OPA policy decision, config trace | GDPR transfer/privacy reviews; sovereignty requirements require vendor verification |
| MS-AGENT-08 | Tool allowlist and bounded agent identity | Denied unauthorized tool execution | ISO 27001, MITRE ATLAS, NIST AI RMF |
| MS-INJ-09 | Direct/indirect prompt injection regression suite | Redteam case results | ISO 42001 risk controls; EU AI Act robustness where applicable |
| MS-OUT-10 | Output screening and review labels | Output guard tests and logs | ISO 42001; NIST AI RMF Measure |
| MS-HUMAN-11 | Clinician review mandatory for scribe drafts | Reviewer ID, rejection of unreviewed finalization | EU AI Act human oversight where applicable; clinical governance |
| MS-DRIFT-12 | Continuous benchmark on model/prompt changes | CI workflow and archived test run | ISO 42001; NIST AI RMF Measure/Manage |
| MS-PROV-13 | Local model artifact signature and digest verification | Signed passport, success/failure trace | ISO 27001 supply chain; AI model provenance |
| MS-RELEASE-14 | CI gating for unauthorized changes | Pipeline run and failing security gate | ISO 27001 development controls; ISO 42001 lifecycle |
| MS-LOG-15 | Safe audit logging and verifiable ledger | HMAC verification, tamper test | GDPR Art. 32, HIPAA audit control where applicable |
| MS-SOC-16 | SOC incident event on denied attempt | Correlated local event and investigation summary | NIS2/BSIG, ISO 27001 incident management |
| MS-DPIA-17 | DPIA request + manual review record | Assessment placeholder with owner, date, status | GDPR Art. 35: not automatically completed |
| MS-DPA-18 | Third-party provider legal/contract review | DPA/BAA review required field | GDPR Art. 28; HIPAA BAA where applicable |
| MS-RET-19 | Scoped retention and deletion test | Config, purge tests and log retention limits | GDPR Art. 5/17 where applicable |
| MS-BCP-20 | Recovery/backup plan check | Restore-test record or manual gap | §391 SGB V, NIS2 scope review, ISO 27001 continuity |
| MS-INT-21 | Healthcare interoperable data structure | FHIR R4 schema validation | EHDS phased interoperability review |
| MS-GXP-22 | Traceable pharma data/model change approvals | GxP-specific e-sign/validation gaps | EU GMP Annex 11 where in scope |

### Evidence rules

For each entry store:

```yaml
control_id: MS-ABAC-02
framework_id: GDPR
jurisdiction: DE
reference: "Art. 25 / Art. 32 (technical mapping; legal review required)"
applicability: NEEDS_REVIEW
technical_status: EVIDENCED
source_evidence:
  - "policy-decision:<actual-id>"
  - "pytest:<actual-run-id>"
manual_gaps:
  - "DPO review of lawful basis, necessity, retention and hospital-specific statutes"
reviewed_by: null
as_of: "<actual-run-timestamp>"
```

`technical_status: EVIDENCED` means only this narrow implementation control has machine-generated evidence; **it never means `GDPR compliant`**. `applicability: NEEDS_REVIEW` can coexist with engineering evidence.

## 4. Official verification links

- EU AI Act current consolidated version: https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng
- EU EHDS Regulation (EU) 2025/327: https://eur-lex.europa.eu/eli/reg/2025/327/oj/eng
- GDPR text: https://eur-lex.europa.eu/eli/reg/2016/679/oj
- BDSG: https://www.gesetze-im-internet.de/bdsg_2018/
- Current German hospital security provision, §391 SGB V: https://www.gesetze-im-internet.de/sgb_5/__391.html
- German Hospital Association on historic §75c / current §391: https://www.dkgev.de/themen/digitalisierung-daten/informationssicherheit-und-technischer-datenschutz/informationssicherheit-im-krankenhaus/
- U.S. HHS HIPAA overview: https://www.hhs.gov/hipaa/for-professionals/index.html
- U.S. HHS HIPAA Security Rule: https://www.hhs.gov/hipaa/for-professionals/security/laws-regulations/index.html
- U.S. HHS Breach Rule: https://www.hhs.gov/hipaa/for-professionals/breach-notification/index.html
- HL7 FHIR R4 Patient resource: https://hl7.org/fhir/R4/patient.html
- Fresenius 2025 AI governance statement (business context, not legal text): https://report.fresenius.com/2025/annual-report/sustainability-statement/social-information/s-digital-transformation.html

All URLs and clause/application dates must be verified again against the version in force when the software is implemented or reviewed. Standards such as ISO may require licensed texts; do not copy protected standard text verbatim into the repository.
