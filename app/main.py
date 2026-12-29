from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.config import Settings
from app.identity.auth import authenticate, require_admin
from app.inventory.registry import register
from app.persistence.db import Store
from app.schemas import AssetInput, WorkflowRequest
from app.gateway.service import workflow
from scripts.setup import setup
from scripts.seed import seed


def create_app(settings=None):
    settings = settings or Settings()

    @asynccontextmanager
    async def lifespan(app):
        if settings.app_env != "sandbox":
            raise RuntimeError("Local demo authentication is restricted to sandbox")
        setup(settings.data_dir)
        app.state.store = Store(settings)
        app.state.settings = settings
        seed(app.state.store)
        yield
        app.state.store.engine.dispose()

    app = FastAPI(title="MedShield 360", version="6.0.0", lifespan=lifespan)

    from app.middleware import BodyLimitMiddleware
    app.add_middleware(BodyLimitMiddleware)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        return JSONResponse(status_code=422, content={"detail": "Invalid request schema"})

    @app.get("/health")
    def health():
        return {"status": "ok", "synthetic_only": True}

    @app.get("/ready")
    def ready(request: Request):
        from app.policy.client import Policy
        Policy(settings).allow(dict(active=False, approved=False, provider="mock", region="local",
                                    environment="sandbox", role="none", action="none", patient="none", assignments=[]))
        return {"status": "ready", "policy": settings.policy_mode}

    @app.get("/v1/me")
    def me(user=Depends(authenticate)):
        return user

    @app.get("/v1/assets")
    def assets(request: Request, user=Depends(authenticate)):
        return request.app.state.store.all("asset")

    @app.post("/v1/assets")
    def add_asset(body: AssetInput, request: Request, user=Depends(authenticate)):
        require_admin(user)
        return register(request.app.state.store, body.model_dump(), user["principal"])

    @app.post("/v1/gateway/chat")
    @app.post("/v1/agent/workflow")
    def agent(body: WorkflowRequest, request: Request, user=Depends(authenticate)):
        return workflow(request.app.state.store, settings, user, body)

    @app.get("/v1/security/events")
    def events(request: Request, user=Depends(authenticate)):
        require_admin(user)
        return request.app.state.store.all("event")

    @app.get("/v1/policy/decisions")
    def decisions(request: Request, user=Depends(authenticate)):
        rows = request.app.state.store.all("decision")
        return rows if user["role"] == "admin" else [r for r in rows if r["actor"] == user["principal"]]

    @app.get("/v1/audit/verify")
    def audit(request: Request, user=Depends(authenticate)):
        require_admin(user)
        return request.app.state.store.verify_audit()

    @app.get("/v1/integrations/status")
    def integrations(user=Depends(authenticate)):
        return {"provider": settings.provider_mode,
                "policy": "live OPA" if settings.policy_mode == "opa" else "mock test-only",
                "SIEM": "LOCAL_SIMULATED", "RAIDER": "not configured", "Azure": "adapter implemented; see Connections for configuration/test status",
                "Bedrock": "adapter implemented; see Connections for configuration/test status", "Presidio": "not configured; reduced regex coverage",
                "EHR": "planned", "ModelScan": "NOT_RUN"}

    @app.exception_handler(Exception)
    async def internal_error(request, exc):
        return JSONResponse(status_code=500, content={"detail": "Operation failed; no authorization fallback"})

    from app.api_extra import router
    app.include_router(router)
    return app


app = create_app()
