from fastapi import HTTPException
from app.schemas import ScribeRequest, ReviewRequest, ComplianceReview
from app.scribe.service import draft, review, finalize
from app.modelpassport import passport
from app.redteam.runner import run
from typing import Literal
from fastapi import APIRouter, Depends, Request
from fastapi.responses import PlainTextResponse
from app.identity.auth import authenticate, require_admin
from app.compliance.evidence import evidence, markdown

router = APIRouter()


@router.get("/v1/evidence")
@router.get("/v1/evidence/export")
def export(request: Request, jurisdiction: Literal["EU", "DE", "US", "ES", "FR", "UK"] | None = None,
           business_line: Literal["hospital", "pharma", "research"] = "hospital",
           format: Literal["json", "markdown"] = "json", framework_id: str | None = None, user=Depends(authenticate)):
    require_admin(user)
    package = evidence(request.app.state.store, jurisdiction, business_line, framework_id)
    return PlainTextResponse(markdown(package)) if format == "markdown" else package




@router.post("/v1/scribe/draft")
def make_draft(body: ScribeRequest, request: Request, user=Depends(authenticate)):
    return draft(request.app.state.store, request.app.state.settings, user, body)


@router.get("/v1/scribe/drafts")
def drafts(request: Request, user=Depends(authenticate)):
    from app.agentguard.broker import Broker
    if user["role"] != "clinician":
        raise HTTPException(403, "Clinician required")
    records = [d for d in request.app.state.store.all("draft") if d["patient_id"] in user["patients"]]
    for item in records:
        Broker(request.app.state.store, request.app.state.settings).authorize(
            user, item["asset_id"], item["patient_id"], "scribe")
    return records


@router.post("/v1/scribe/{draft_id}/review")
def review_draft(draft_id: str, body: ReviewRequest, request: Request, user=Depends(authenticate)):
    return review(request.app.state.store, request.app.state.settings, user, draft_id, body)


@router.post("/v1/scribe/{draft_id}/finalize")
def finalize_draft(draft_id: str, request: Request, user=Depends(authenticate)):
    return finalize(request.app.state.store, request.app.state.settings, user, draft_id)


@router.post("/v1/modelpassport/create")
def create_passport(request: Request, user=Depends(authenticate)):
    require_admin(user)
    return passport.create(request.app.state.store)


@router.post("/v1/modelpassport/verify")
def verify_passport(request: Request, tamper: bool = False, user=Depends(authenticate)):
    require_admin(user)
    return passport.verify(request.app.state.store, tamper)


@router.post("/v1/redteam/run")
def redteam(request: Request, user=Depends(authenticate)):
    require_admin(user)
    settings = request.app.state.settings
    if settings.app_env != "sandbox":
        raise HTTPException(403, "Sandbox only")
    return run(request.app.state.store, settings.policy_mode, settings.opa_url)


@router.get("/v1/redteam/runs")
def redteam_runs(request: Request, user=Depends(authenticate)):
    require_admin(user)
    return request.app.state.store.all("redteam")


@router.get("/v1/redteam/runs/{run_id}")
def redteam_run(run_id: str, request: Request, user=Depends(authenticate)):
    require_admin(user)
    report = request.app.state.store.get("redteam", run_id)
    if not report:
        raise HTTPException(404, "Run not found")
    return report


@router.get("/v1/inventory/discovery")
def discover_inventory(user=Depends(authenticate)):
    require_admin(user)
    from app.inventory.discovery import discover
    return discover()


@router.post("/v1/compliance/reviews")
def record_compliance_review(body: "ComplianceReview", request: Request, user=Depends(authenticate)):
    from uuid import uuid4
    from app.compliance.catalog import frameworks
    from app.persistence.db import now
    require_admin(user)
    if body.framework_id not in {f["framework_id"] for f in frameworks(None, body.business_line)}:
        raise HTTPException(422, "Framework not in selected business-line scope")
    if body.applicability != "NEEDS_REVIEW" and not body.qualified_review_confirmed:
        raise HTTPException(422, "Confirm a qualified reviewer made this determination")
    record = {**body.model_dump(), "id": str(uuid4()), "timestamp": now(), "recorded_by": user["principal"],
              "caveat": "Manually recorded review; reviewer qualifications and external evidence are not independently verified"}
    request.app.state.store.event(user["principal"], "none", "COMPLIANCE_REVIEW", "RECORDED",
                                  correlation=record["id"], records=[("compliance_review", record["id"], record)])
    return record


@router.get("/v1/integrations/configuration")
def provider_configuration(request: Request, user=Depends(authenticate)):
    from app.providers.live import configuration
    require_admin(user)
    return {"active_provider": request.app.state.settings.provider_mode,
            "providers": [configuration(request.app.state.settings, name) for name in ("azure", "bedrock")],
            "tests": request.app.state.store.all("cloud_test")}


@router.post("/v1/integrations/{provider}/smoke")
def provider_smoke(provider: Literal["azure", "bedrock"], request: Request, user=Depends(authenticate)):
    require_admin(user)
    from app.providers.smoke import smoke
    return smoke(request.app.state.store, request.app.state.settings, provider, user["principal"])


@router.get("/v1/assets/{asset_id}/history")
def asset_history(asset_id: str, request: Request, user=Depends(authenticate)):
    require_admin(user)
    return [r for r in request.app.state.store.all("asset_history") if r["asset_id"] == asset_id]
