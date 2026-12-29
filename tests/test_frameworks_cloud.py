from types import SimpleNamespace
from unittest.mock import MagicMock, patch
import json
import pytest
from fastapi import HTTPException
from pydantic import SecretStr
from app.config import Settings
from app.compliance.evidence import evidence
from app.providers.live import LiveProvider, configuration


def cloud_settings(provider):
    return Settings(_env_file=None, cloud_approved_providers=provider, cloud_approval_reference="synthetic-test-approval",
        allowed_cloud_regions="westeurope,eu-central-1", azure_openai_endpoint="https://synthetic.openai.azure.com",
        azure_allowed_hosts="synthetic.openai.azure.com", azure_openai_region="westeurope",
        azure_openai_deployment="synthetic-deployment", azure_openai_api_version="test-version",
        azure_openai_api_key="test-key-not-real", enable_bedrock=True, bedrock_region="eu-central-1",
        bedrock_model_id="synthetic-model", aws_bearer_token_bedrock="test-bearer-not-real")


def test_german_framework_scope_and_precise_evidence(client):
    client.post("/v1/agent/workflow", headers=client.tokens["clinician"], json={"patient_id": "PAT-1002"})
    package = evidence(client.app.state.store, "DE")
    ids = {f["framework_id"] for f in package["frameworks"]}
    assert {"GDPR", "BDSG", "ISO-27001", "SGB-V-391"}.issubset(ids)
    assert "HIPAA-HITECH" not in ids
    controls = {c["control_id"]: c for c in package["controls"]}
    assert controls["MS-ABAC-02"]["source_evidence"]
    assert controls["MS-REGION-07"]["source_evidence"] == []
    assert controls["MS-AGENT-08"]["source_evidence"] == []
    assert all(c["control_id"] in next(f for f in package["frameworks"] if f["framework_id"] == "BDSG")["control_ids"]
               for c in evidence(client.app.state.store, "DE", framework_id="BDSG")["controls"])


def test_pharma_scope_and_human_review(client):
    assert "GxP-ANNEX11" not in {f["framework_id"] for f in evidence(client.app.state.store)["frameworks"]}
    assert "GxP-ANNEX11" in {f["framework_id"] for f in evidence(client.app.state.store, business_line="pharma")["frameworks"]}
    body = dict(framework_id="HIPAA-HITECH", jurisdiction="US", applicability="APPLICABLE",
                rationale="Synthetic applicability review by qualified reviewer", evidence_reference="review-demo-01")
    assert client.post("/v1/compliance/reviews", headers=client.tokens["admin"], json=body).status_code == 422
    body["qualified_review_confirmed"] = True
    assert client.post("/v1/compliance/reviews", headers=client.tokens["clinician"], json=body).status_code == 403
    assert client.post("/v1/compliance/reviews", headers=client.tokens["admin"], json=body).status_code == 200
    package = evidence(client.app.state.store, "US")
    hipaa = next(f for f in package["frameworks"] if f["framework_id"] == "HIPAA-HITECH")
    assert hipaa["applicability"] == "APPLICABLE"
    assert hipaa["technical_gaps"] > 0
    assert hipaa["review"]["recorded_by"] == "admin.demo"


def test_alias_when_primary_env_key_empty(tmp_path):
    path = tmp_path / ".env"
    path.write_text("AZURE_OPENAI_API_KEY=\nAZURE_OPENAI_KEY=synthetic-alias\n")
    settings = Settings(_env_file=path)
    assert settings.azure_openai_api_key.get_secret_value() == "synthetic-alias"
    assert "synthetic-alias" not in repr(settings)


def test_cloud_configuration_and_secret_safe_diagnostics():
    settings = cloud_settings("azure")
    assert configuration(settings, "azure")["ready"]
    settings.azure_openai_endpoint = "https://attacker.invalid"
    assert not configuration(settings, "azure")["ready"]
    settings = cloud_settings("bedrock")
    settings.bedrock_region = "us-east-1"
    assert not configuration(settings, "bedrock")["ready"]
    settings.bedrock_region = "eu-central-1"
    settings.bedrock_model_id = "us.synthetic-model"
    assert not configuration(settings, "bedrock")["ready"]
    assert "test-bearer" not in json.dumps(configuration(settings, "bedrock"))


def test_azure_sdk_call_and_error_sanitization():
    settings = cloud_settings("azure")
    fake = MagicMock()
    fake.__enter__.return_value = fake
    fake.chat.completions.create.return_value = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Synthetic draft"))])
    with patch("openai.AzureOpenAI", return_value=fake) as constructor:
        assert LiveProvider(settings, "azure").summarize(["fictional cough"]) == "Synthetic draft"
        assert constructor.call_args.kwargs["max_retries"] == 0
        assert fake.chat.completions.create.call_args.kwargs["model"] == "synthetic-deployment"
    with patch.object(LiveProvider, "_azure", side_effect=ValueError("SECRET-UPSTREAM")):
        with pytest.raises(HTTPException) as error:
            LiveProvider(settings, "azure").generate("synthetic")
        assert error.value.status_code == 502 and "SECRET" not in str(error.value.detail)


def test_bedrock_bearer_converse():
    settings = cloud_settings("bedrock")
    fake = MagicMock()
    fake.__enter__.return_value = fake
    fake.post.return_value.json.return_value = {"output": {"message": {"content": [{"text": "Fictional hello"}]}}}
    with patch("app.providers.live.httpx.Client", return_value=fake):
        assert LiveProvider(settings, "bedrock").generate("synthetic") == "Fictional hello"
        args = fake.post.call_args
        assert args.args[0].startswith("https://bedrock-runtime.eu-central-1.amazonaws.com/")
        assert args.kwargs["json"]["inferenceConfig"]["maxTokens"] == 256


def test_bedrock_iam_converse():
    settings = cloud_settings("bedrock")
    settings.bedrock_auth_mode = "iam"
    settings.aws_bearer_token_bedrock = SecretStr("")
    fake = MagicMock()
    fake.client.return_value.converse.return_value = {"output": {"message": {"content": [{"text": "Synthetic IAM result"}]}}}
    with patch("boto3.Session", return_value=fake):
        assert LiveProvider(settings, "bedrock").generate("synthetic") == "Synthetic IAM result"
        fake.client.return_value.close.assert_called_once()


def test_live_workflow_still_checks_scope(client):
    from app.schemas import WorkflowRequest
    from app.gateway.service import workflow
    settings = cloud_settings("azure")
    settings.provider_mode = "azure"
    store = client.app.state.store
    asset = store.get("asset", "scribe-demo")
    asset.update(provider="azure", region="westeurope", model="synthetic-deployment")
    store.put("asset", asset, "scribe-demo")
    user = client.get("/v1/me", headers=client.tokens["clinician"]).json()
    with patch.object(LiveProvider, "_azure", return_value="Synthetic cloud draft") as invoke:
        assert workflow(store, settings, user, WorkflowRequest())["provider"] == "azure"
        assert invoke.call_count == 1
        before = len(store.patient_reads)
        with pytest.raises(HTTPException) as error:
            workflow(store, settings, user, WorkflowRequest(patient_id="PAT-1002"))
        assert error.value.status_code == 403
        assert len(store.patient_reads) == before and invoke.call_count == 1


def test_minimization_and_redaction():
    from app.gateway.privacy import redact
    assert redact("KVNR A123456789, MRN123456 and demo@example.invalid")["matches"] == 3


def test_cloud_config_endpoint_hides_secrets(client):
    client.app.state.settings.azure_openai_api_key = SecretStr("SECRET-NO-EXPORT")
    assert client.get("/v1/integrations/configuration", headers=client.tokens["clinician"]).status_code == 403
    result = client.get("/v1/integrations/configuration", headers=client.tokens["admin"])
    assert result.status_code == 200 and "SECRET-NO-EXPORT" not in result.text


def test_invalid_endpoint_is_configuration_error():
    settings = cloud_settings("azure")
    settings.azure_openai_endpoint = "https://synthetic.openai.azure.com:invalid"
    assert not configuration(settings, "azure")["ready"]


def test_managed_identity_mode_uses_managed_identity_only():
    settings = cloud_settings("azure")
    settings.azure_auth_mode = "managed_identity"
    fake = MagicMock()
    fake.__enter__.return_value = fake
    fake.chat.completions.create.return_value = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Synthetic MI draft"))])
    with patch("azure.identity.ManagedIdentityCredential") as managed, patch("azure.identity.DefaultAzureCredential") as default, patch("openai.AzureOpenAI", return_value=fake):
        assert LiveProvider(settings, "azure").generate("synthetic") == "Synthetic MI draft"
        managed.assert_called_once()
        default.assert_not_called()


def test_audit_binds_decision_artifact(client):
    store = client.app.state.store
    client.post("/v1/agent/workflow", headers=client.tokens["clinician"], json={"patient_id": "PAT-1002"})
    assert store.verify_audit()["valid"]
    decision = store.all("decision")[0]
    store.put("decision", {**decision, "allow": True}, decision["id"])
    assert not store.verify_audit()["valid"]
    assert all(c["technical_status"] == "GAP" for c in evidence(store)["controls"])


def test_asset_history_and_review_are_persisted(client):
    result = client.post("/v1/assets", headers=client.tokens["admin"],
                         json={"asset_id": "new-test", "owner": "Synthetic owner", "approved": True})
    assert result.status_code == 200
    history = client.get("/v1/assets/new-test/history", headers=client.tokens["admin"]).json()
    assert len(history) == 1 and history[0]["current"]["approved"]
    assert client.app.state.store.verify_audit()["valid"]


def test_review_persistence_rolls_back_on_audit_failure(client):
    from app.scribe.service import draft, review
    from app.schemas import ScribeRequest, ReviewRequest
    from sqlalchemy import event
    store = client.app.state.store
    settings = client.app.state.settings
    user = client.get("/v1/me", headers=client.tokens["clinician"]).json()
    note = draft(store, settings, user, ScribeRequest(transcript="Allergy: penicillin. Medication: DemoMed 5 mg. Symptoms: mild cough."))

    def fail_review_ledger(conn, cursor, statement, parameters, context, executemany):
        if statement.startswith("INSERT INTO ledger") and "CLINICIAN_REVIEW" in str(parameters):
            raise RuntimeError("simulated storage failure")
    event.listen(store.engine, "before_cursor_execute", fail_review_ledger)
    try:
        with pytest.raises(RuntimeError):
            review(store, settings, user, note["id"], ReviewRequest(decision="REVIEWED", acknowledge_limitations=True))
    finally:
        event.remove(store.engine, "before_cursor_execute", fail_review_ledger)
    assert store.get("draft", note["id"])["status"] == "DRAFT"
    assert not store.all("review")
    assert store.verify_audit()["valid"]
