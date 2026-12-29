from fastapi import HTTPException
from app.agentguard.broker import Broker
from app.gateway.injection import suspicious
from app.gateway.privacy import minimize, redact
from app.providers.mock import MockProvider


def workflow(store, settings, user, request, detector=suspicious):
    if settings.provider_mode not in {"mock", "azure", "bedrock"}:
        store.event(user["principal"], request.asset_id, "PROVIDER_NOT_CONFIGURED", "DENIED")
        raise HTTPException(503, "Cloud provider not configured or approved; no fallback")
    if settings.provider_mode != "mock":
        from app.providers.live import LiveProvider
        try:
            live = LiveProvider(settings, settings.provider_mode)
            asset = store.get("asset", request.asset_id)
            if not asset or asset["provider"] != settings.provider_mode or asset["region"] != live.config["region"] or asset.get("model") != live.config["model"]:
                raise HTTPException(403, "Asset does not match the approved cloud deployment")
        except HTTPException:
            store.event(user["principal"], request.asset_id, "PROVIDER_NOT_CONFIGURED", "DENIED")
            raise
    if any(len(doc) > 8000 for doc in request.context_docs):
        raise HTTPException(422, "Context document too large")
    detected = detector(request.prompt + " ".join(request.context_docs))
    provider = MockProvider()
    call = provider.plan(request)
    record, decision = Broker(store, settings).execute(user, request.asset_id, call)
    context = minimize(record) if "entry" in record else record["slots"]
    if settings.provider_mode == "mock":
        output = redact(provider.summarize(context))
    else:
        from app.providers.live import LiveProvider
        try:
            output = redact(LiveProvider(settings, settings.provider_mode).summarize(context))
        except HTTPException:
            store.event(user["principal"], request.asset_id, "PROVIDER_FAILURE", "DENIED")
            raise
    return dict(status="DRAFT", provider=settings.provider_mode, output=output["text"], privacy=output["coverage"],
                injection_observed=detected, tool_call=call.model_dump(), policy_decision=decision)
