import json
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.persistence.db import LedgerEntry
from app.compliance.evidence import evidence


def test_audit_tamper(client):
    store = client.app.state.store
    client.post("/v1/agent/workflow", headers=client.tokens["clinician"], json={})
    assert store.verify_audit()["valid"]
    with Session(store.engine) as session, session.begin():
        entry = session.scalar(select(LedgerEntry))
        entry.body = {**entry.body, "result": "EDITED"}
    assert not store.verify_audit()["valid"]


def test_no_evidence_without_artifacts(client):
    package = evidence(client.app.state.store)
    assert all(c["technical_status"] == "GAP" for c in package["controls"])
    assert all(c["applicability"] == "NEEDS_REVIEW" for c in package["controls"])


def test_telemetry_no_input(client):
    secret = "Bearer SuperSecretSyntheticToken123"
    client.post("/v1/agent/workflow", headers=client.tokens["clinician"],
                json={"prompt": secret + " PAT-1002", "context_docs": ["MRN123456"]})
    text = json.dumps(client.app.state.store.all("event")) + json.dumps(evidence(client.app.state.store))
    assert "SuperSecret" not in text and "MRN123456" not in text
    assert any(c["source_evidence"] for c in evidence(client.app.state.store)["controls"])


def test_cross_kind_collision_denied(client):
    store = client.app.state.store
    event = store.event("test", "scribe-demo", "TEST", "DENIED")
    result = client.post("/v1/assets", headers=client.tokens["admin"],
                         json={"asset_id": event["id"], "owner": "test"})
    assert result.status_code == 409
    assert store.verify_audit()["valid"]
    assert len(store.all("event")) == 1


def test_projection_tamper_detected(client):
    store = client.app.state.store
    event = store.event("test", "scribe-demo", "TEST", "DENIED")
    store.put("event", {**event, "result": "EDITED"}, event["id"])
    assert not store.verify_audit()["valid"]
