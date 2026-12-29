# Five-minute executive demonstration

Preparation: `make demo` once, then `./start.sh`; have the two local tokens available privately.
If using Compose, use the Compose volume's tokens, not native data/ credentials.

| Time | Action and narration | Observable proof |
|---|---|---|
| 0:00–1:00 | Admin Executive Posture/Inventory: “We register ownership and approval before AI use. Legal classification is separate.” Switch to clinician; run benign workflow. | Actual assets and allowed policy decision |
| 1:00–2:00 | Attack Lab, poisoned document: “The mock agent follows this malicious patient reference; the broker blocks the resulting tool request.” Attempt medication update. | 403 decision; test suite asserts zero unauthorized reads |
| 2:00–3:10 | Admin SOC/CERT: “The denial is an incident with correlation, not a clinical transcript in logs.” Verify chain. | LOCAL_SIMULATED event and valid audit result |
| 3:10–4:15 | RedTeam Clinic: run corpus, show 24/12 denominators and gate. ModelPassport: create, verify, tamper-copy verify. | Real run metrics; clean valid and tampered invalid |
| 4:15–5:00 | Evidence: DE/EU context, explain review gaps and conditional US overlay; download package. | Timestamp, hash, references, PARTIAL/GAP, NEEDS_REVIEW |

Fallback: `make demo` performs the numbered chain and exits nonzero on failed assertions.
A supplemental Scribe demo shows incorrect dose/missing allergy, correction, review and export.
Do not narrate any cloud deployment, clinician validation, time savings, regulatory certification,
ATLAS technique mapping or live RAIDER integration as implemented. The entire hospital is fictional.
