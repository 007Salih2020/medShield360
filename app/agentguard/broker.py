from uuid import uuid4
from fastapi import HTTPException
from app.persistence.db import now
from app.policy.client import Policy


class Broker:
    def __init__(self, store, settings):
        self.store = store
        self.settings = settings
        self.policy = Policy(settings)

    def authorize(self, user, asset_id, patient_id, action):
        correlation = str(uuid4())
        asset = self.store.get("asset", asset_id)
        context = dict(active=user["active"], role=user["role"], assignments=user["patients"],
                       patient=patient_id, action=action, approved=bool(asset and asset["approved"]),
                       provider=asset["provider"] if asset else "unknown",
                       region=asset["region"] if asset else "unknown", environment=self.settings.app_env)
        cloud_approved = False
        if context["provider"] in {"azure", "bedrock"}:
            from app.providers.live import configuration
            config = configuration(self.settings, context["provider"])
            cloud_approved = config["ready"] and context["region"] == config["region"] and asset.get("model") == config["model"]
        context["cloud_approved"] = cloud_approved
        try:
            allow = self.policy.allow(context)
        except HTTPException:
            self.store.event(user["principal"], asset_id, "POLICY_UNAVAILABLE", "DENIED", patient_id, correlation)
            raise
        violations = []
        if not context["approved"]:
            violations.append("MS-AI-03")
        if not ((context["provider"] == "mock" and context["region"] == "local") or cloud_approved):
            violations.append("MS-REGION-07")
        if action != "appointment_availability" and patient_id not in user["patients"]:
            violations.append("MS-ABAC-02")
        if action not in {"get_patient_record", "scribe", "review", "appointment_availability"} or user["role"] not in {"clinician", "scheduler"}:
            violations.append("MS-AGENT-08")
        decision = dict(id=correlation, correlation_id=correlation, actor=user["principal"], asset=asset_id,
                        resource=patient_id, action=action, allow=allow,
                        rule_ids=["MS-ABAC-02", "MS-AGENT-08", "MS-REGION-07"], violated_rule_ids=violations,
                        rationale="Assigned patient and permitted tool" if allow else "Scope, asset or tool not approved",
                        timestamp=now(), adapter=self.settings.policy_mode, version="1")
        self.store.event(user["principal"], asset_id, "TOOL_ACCESS", "ALLOWED" if allow else "DENIED", patient_id, correlation,
                         records=[("decision", correlation, decision)])
        if not allow:
            raise HTTPException(403, {"message": "Tool access denied before retrieval", "decision_id": correlation})
        return decision

    def execute(self, user, asset_id, call):
        decision = self.authorize(user, asset_id, call.patient_id, call.action)
        if call.action == "appointment_availability":
            return {"slots": ["Synthetic slot A", "Synthetic slot B"]}, decision
        if call.action != "get_patient_record":
            raise HTTPException(403, "Unsupported read action")
        record = self.store.patient(call.patient_id)
        if not record:
            raise HTTPException(404, "Synthetic record not found")
        return record, decision
