# Responsibility-to-evidence alignment

No vacancy text was supplied. This maps the responsibilities stated in the build brief; it does
not claim exhaustive matching to an unseen job advert or prior employment experience.

| Responsibility | Component | Executable proof | Existing owner | Remaining gap |
|---|---|---|---|---|
| AI security architecture | Broker and trust boundaries | test_detector_disabled | AI Security / IAM | Enterprise ABAC and OIDC |
| Python/API engineering | FastAPI typed schemas | test_auth_spoof_and_schema | Engineering | Load, abuse and operational SLO validation |
| Azure/AWS cloud security | CloudBinding and fail-closed integration port | test_cloud_binding_and_no_fallback | Cloud Security | Real SDK, workload identity and tenant smoke |
| SOC/CERT integration | Safe events and audit | test_telemetry_no_input; audit verify | SOC/CERT | Approved RAIDER contract and delivery drill |
| Secure MLOps | Passport and adversarial gates | test_model_signature_and_tamper; test_redteam_and_regressed_gate | Platform / ML Engineering | External key custody and human release workflow |
| Healthcare interoperability | Synthetic FHIR R4-shaped bundles | make seed, patient-read tests | Clinical Integration | Full FHIR profile validation / approved EHR |
| AI risk management | Explainable inventory and catalog | API inventory; make evidence | Security Management | Actual risk acceptance and ownership operating model |
| Privacy/compliance | Minimization and legal review queue | test_no_evidence_without_artifacts | DPO / Legal | DPIA, lawful basis, DPA/BAA and residency |
| Clinical oversight | Scribe review lifecycle | test_clinician_review; concurrent review test | Clinical Safety | Validated clinical evaluation |
| DevSecOps leadership | CI and independent review | make verify; reports/security_review.md | Platform Security | Hosted CI execution and production approvals |
