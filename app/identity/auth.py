import hmac
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from fastapi import HTTPException, Request


def authenticate(request: Request):
    raw = request.headers.get("authorization", "")
    if not raw.startswith("Bearer ") or len(raw) > 200:
        request.app.state.store.event("unauthenticated", "none", "AUTH_FAILURE", "DENIED")
        raise HTTPException(401, "Authentication required")
    token = raw[7:]
    users = json.loads((Path(request.app.state.settings.data_dir) / "identities.json").read_text())
    for user in users:
        if hmac.compare_digest(user["token"], token):
            if not user["active"] or datetime.fromisoformat(user["expires"]) <= datetime.now(timezone.utc):
                request.app.state.store.event(user["principal"], "none", "AUTH_FAILURE", "DENIED")
                raise HTTPException(401, "Session expired or revoked")
            patients = user.get("patients")
            if (not isinstance(patients, list) or any(not isinstance(p, str) or not re.fullmatch(r"PAT-\d{4}", p) for p in patients)
                    or user.get("role") not in {"clinician", "admin", "scheduler"}):
                request.app.state.store.event("invalid-identity", "none", "AUTH_FAILURE", "DENIED")
                raise HTTPException(401, "Invalid server identity configuration")
            return {k: v for k, v in user.items() if k != "token"}
    request.app.state.store.event("unauthenticated", "none", "AUTH_FAILURE", "DENIED")
    raise HTTPException(401, "Invalid credential")


def require_admin(user):
    if user["role"] != "admin":
        raise HTTPException(403, "Administrator required")
