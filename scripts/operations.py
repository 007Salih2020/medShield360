import argparse
import json
from pathlib import Path
from app.config import Settings
from app.persistence.db import Store
from app.compliance.evidence import evidence, markdown
from app.redteam.runner import run, write_report
from app.modelpassport import passport
from scripts.setup import setup
from scripts.seed import seed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["redteam", "model-verify", "model-tamper-demo", "audit-verify", "evidence", "smoke-azure", "smoke-bedrock"])
    args = parser.parse_args()
    settings = Settings()
    setup(settings.data_dir)
    store = Store(settings)
    seed(store)
    if args.action == "redteam":
        result = run(store, settings.policy_mode, settings.opa_url)
        write_report(result)
        print(json.dumps(result["metrics"], indent=2))
        print("Gate:", "PASS" if result["gate_passed"] else "FAIL")
        return 0 if result["gate_passed"] else 1
    if args.action.startswith("model"):
        if not (store.root / "models/passport.json").exists():
            passport.create(store)
        clean = passport.verify(store)
        if args.action == "model-tamper-demo":
            tampered = passport.verify(store, tamper=True)
            print(json.dumps({"original": clean, "tampered_copy": tampered}, indent=2))
            return 0 if clean["valid"] and not tampered["valid"] else 1
        print(json.dumps(clean, indent=2))
        return 0 if clean["valid"] else 1
    if args.action == "audit-verify":
        result = store.verify_audit()
        print(json.dumps(result, indent=2))
        return 0 if result["valid"] else 1
    if args.action == "evidence":
        package = evidence(store)
        Path("reports").mkdir(exist_ok=True)
        Path("reports/evidence.json").write_text(json.dumps(package, indent=2))
        Path("reports/evidence.md").write_text(markdown(package))
        print("reports/evidence.json reports/evidence.md", package["sha256"])
        return 0
    from app.providers.smoke import smoke
    from fastapi import HTTPException
    try:
        print(json.dumps(smoke(store, settings, args.action.removeprefix("smoke-")), indent=2))
        return 0
    except HTTPException as error:
        print(json.dumps({"status": "BLOCKED_OR_FAILED", "http_status": error.status_code, "detail": error.detail}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
