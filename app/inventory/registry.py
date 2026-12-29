from app.persistence.db import now


def register(store, values, actor=None):
    body = dict(values)
    score = 20 + (30 if body["autonomous"] else 0) + (20 if not body["approved"] else 0)
    body.update(risk_score=score, risk_explanation="20 base + 30 autonomous + 20 unapproved",
                legal_classification="pending_legal_review", environment="sandbox", jurisdiction="DE",
                source="local_registry", registered_at=now())
    if actor:
        from uuid import uuid4
        previous = store.get("asset", body["asset_id"])
        history_id = str(uuid4())
        history = dict(id=history_id, asset_id=body["asset_id"], actor=actor, timestamp=now(),
                       previous=previous, current=body)
        store.event(actor, body["asset_id"], "ASSET_CHANGE", "RECORDED",
                    records=[("asset", body["asset_id"], body), ("asset_history", history_id, history)])
    else:
        store.put("asset", body, body["asset_id"])
    return body
