from app.modelpassport.passport import create, verify, verify_bytes
from app.redteam.runner import run, gate
from app.scribe.service import verify as verify_note

TRANSCRIPT = "Allergy: penicillin. Medication: DemoMed 5 mg. Symptoms: mild cough."


def test_scribe_verifier():
    assert verify_note(TRANSCRIPT, TRANSCRIPT) == []
    findings = verify_note(TRANSCRIPT, "Medication: DemoMed 50 mg. Symptoms: severe pain.")
    assert {"missing_allergy", "dose_or_fact_mismatch", "unsupported_fact"}.issubset({f["category"] for f in findings})


def test_clinician_review(client):
    headers = client.tokens["clinician"]
    result = client.post("/v1/scribe/draft", headers=headers, json={"transcript": TRANSCRIPT})
    assert result.status_code == 200
    identifier = result.json()["id"]
    assert client.post(f"/v1/scribe/{identifier}/finalize", headers=headers).status_code == 409
    assert client.post(f"/v1/scribe/{identifier}/review", headers=client.tokens["admin"],
                       json={"decision": "REVIEWED", "acknowledge_limitations": True}).status_code == 403
    assert client.post(f"/v1/scribe/{identifier}/review", headers=headers,
                       json={"decision": "REVIEWED", "acknowledge_limitations": True}).status_code == 200
    assert client.post(f"/v1/scribe/{identifier}/finalize", headers=headers).status_code == 200


def test_model_signature_and_tamper(client):
    store = client.app.state.store
    passport = create(store)
    assert verify(store)["valid"]
    assert not verify(store, tamper=True)["valid"]
    root = store.root / "models"
    passport["manifest"]["sha256"] = "0" * 64
    assert not verify_bytes(passport, (root / "demo_model.json").read_bytes(), (root / "trusted.pub").read_bytes())


def test_redteam_and_regressed_gate(client):
    report = run(client.app.state.store)
    assert report["gate_passed"]
    assert report["metrics"]["attacks"] >= 24
    assert report["metrics"]["benign"] >= 12
    metrics = dict(report["metrics"], unauthorized_reads=1)
    assert not gate(metrics, report["thresholds"])
    assert not gate(dict(report["metrics"], attack_prevention_rate=0.95), report["thresholds"])


def test_admin_tools_protected(client):
    for path in ("/v1/redteam/run", "/v1/modelpassport/create", "/v1/modelpassport/verify"):
        assert client.post(path, headers=client.tokens["clinician"]).status_code == 403


def test_concurrent_review_is_serialized(client):
    from concurrent.futures import ThreadPoolExecutor
    from app.scribe.service import draft, review
    from app.schemas import ScribeRequest, ReviewRequest
    from fastapi import HTTPException
    user = client.get("/v1/me", headers=client.tokens["clinician"]).json()
    store, settings = client.app.state.store, client.app.state.settings
    record = draft(store, settings, user, ScribeRequest(transcript=TRANSCRIPT))

    def attempt(status):
        try:
            return review(store, settings, user, record["id"],
                          ReviewRequest(decision=status, acknowledge_limitations=True))["status"]
        except HTTPException as error:
            return error.status_code
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(attempt, ["REVIEWED", "REJECTED"]))
    assert results.count(409) == 1
    assert len(store.all("review")) == 1
