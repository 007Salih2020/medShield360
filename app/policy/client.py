import httpx
from fastapi import HTTPException


class Policy:
    def __init__(self, settings):
        self.settings = settings

    def allow(self, context):
        assignments = context.get("assignments")
        if not isinstance(assignments, list) or any(not isinstance(x, str) for x in assignments):
            return False
        if self.settings.policy_mode == "opa":
            try:
                result = httpx.post(self.settings.opa_url + "/v1/data/medshield/authz/allow",
                                    json={"input": context}, timeout=2, trust_env=False)
                result.raise_for_status()
                value = result.json().get("result")
                if type(value) is not bool:
                    raise ValueError("Invalid policy response")
                return value
            except (httpx.HTTPError, ValueError):
                raise HTTPException(503, "Trusted policy unavailable; request denied") from None
        if self.settings.policy_mode != "mock" or self.settings.app_env != "sandbox":
            raise HTTPException(503, "Trusted policy unavailable; request denied")
        # Test-only deterministic fixture; canonical production candidate is Rego.
        base = (context["active"] is True and context["approved"] is True
                and ((context["provider"] == "mock" and context["region"] == "local")
                     or (context["provider"] in {"azure", "bedrock"} and context.get("cloud_approved") is True))
                and context["environment"] == "sandbox")
        return base and (
            (context["role"] == "clinician" and context["action"] in {"get_patient_record", "scribe", "review"}
             and context["patient"] in context["assignments"])
            or (context["role"] in {"clinician", "scheduler"} and context["action"] == "appointment_availability"))
