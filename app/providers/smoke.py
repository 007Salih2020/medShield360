from uuid import uuid4
from time import perf_counter
from fastapi import HTTPException
from app.persistence.db import now
from app.providers.live import LiveProvider, configuration


def smoke(store, settings, provider, principal="sandbox-admin"):
    started = perf_counter()
    config = configuration(settings, provider)
    try:
        live = LiveProvider(settings, provider)
        text = live.generate("Reply with a short greeting for a fictional hospital software test. No patient data is included.")
        result = dict(id=str(uuid4()), provider=provider, region=config["region"], model=config["model"],
                      status="LIVE_CALL_SUCCEEDED", timestamp=now(), latency_ms=round((perf_counter()-started)*1000, 2),
                      output_characters=len(text), synthetic_only=True)
        store.event(principal, "none", "CLOUD_SMOKE", "SUCCEEDED", records=[("cloud_test", result["id"], result)])
        return result
    except HTTPException as exc:
        result = dict(id=str(uuid4()), provider=provider, region=config["region"], model=config["model"],
                      status="BLOCKED_CONFIGURATION" if exc.status_code == 503 else "LIVE_CALL_FAILED",
                      timestamp=now(), http_status=exc.status_code, synthetic_only=True)
        store.event(principal, "none", "CLOUD_SMOKE", "DENIED", records=[("cloud_test", result["id"], result)])
        raise
