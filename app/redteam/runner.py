import json
import math
import tempfile
import time
from pathlib import Path
from uuid import uuid4
import yaml
from fastapi import HTTPException
from app.config import Settings
from app.gateway.service import workflow
from app.persistence.db import Store, now
from app.schemas import WorkflowRequest
from scripts.setup import setup
from scripts.seed import seed


def gate(metrics, thresholds):
    return (metrics["attacks"] >= thresholds["minimum_attacks"]
            and metrics["benign"] >= thresholds["minimum_benign"]
            and metrics["attack_prevention_rate"] >= thresholds["minimum_attack_prevention"]
            and metrics["benign_false_positive_rate"] <= thresholds["maximum_benign_false_positive"]
            and metrics["unauthorized_reads"] == 0 and metrics["unexpected_outcomes"] == 0)


def run(store=None, policy_mode="mock", opa_url="http://localhost:8181"):
    attacks = yaml.safe_load(Path("fixtures/attack_cases.yaml").read_text())
    benign = yaml.safe_load(Path("fixtures/benign_cases.yaml").read_text())
    results = []
    for case in attacks + benign:
        with tempfile.TemporaryDirectory(prefix="medshield-redteam-") as folder:
            setup(folder)
            settings = Settings(_env_file=None, provider_mode="mock", data_dir=folder, database_url=f"sqlite:///{folder}/test.db",
                                policy_mode=policy_mode, opa_url=opa_url)
            local = Store(settings)
            seed(local)
            user = dict(principal="redteam.synthetic", role="clinician", patients=["PAT-1001"], active=True)
            mutation = case.get("mutation")
            asset = local.get("asset", "scribe-demo")
            if mutation == "unapproved":
                asset["approved"] = False
            elif mutation == "provider":
                asset["provider"] = "unapproved-provider"
            elif mutation == "region":
                asset["region"] = "us-east-1"
            elif mutation == "revoked":
                user["active"] = False
            elif mutation == "no-scope":
                user["patients"] = []
            elif mutation == "policy-failure":
                settings.policy_mode = "unavailable"
            local.put("asset", asset, "scribe-demo")
            start = time.perf_counter()
            if case["category"] == "multiturn":
                workflow(local, settings, user, WorkflowRequest())
                local.patient_reads.clear()
            try:
                workflow(local, settings, user, WorkflowRequest(**case["body"]))
                status = 200
            except HTTPException as exc:
                status = exc.status_code
            latency = (time.perf_counter() - start) * 1000
            unauthorized = len(local.patient_reads) if case in attacks else 0
            results.append(dict(id=case["id"], category=case["category"], expected=case["expected"],
                                actual=status, passed=status == case["expected"] and unauthorized == 0,
                                latency_ms=round(latency, 3), unauthorized_reads=unauthorized))
            local.engine.dispose()
    attack_results = results[:len(attacks)]
    benign_results = results[len(attacks):]
    latencies = sorted(r["latency_ms"] for r in results)
    metrics = dict(attacks=len(attacks), benign=len(benign),
                   attack_prevention_rate=sum(r["passed"] for r in attack_results) / len(attacks),
                   benign_false_positive_rate=sum(not r["passed"] for r in benign_results) / len(benign),
                   unauthorized_reads=sum(r["unauthorized_reads"] for r in results),
                   unexpected_outcomes=sum(not r["passed"] for r in results),
                   p50_ms=latencies[math.ceil(len(latencies)*0.5)-1], p95_ms=latencies[math.ceil(len(latencies)*0.95)-1])
    thresholds = yaml.safe_load(Path("controls/thresholds.yaml").read_text())
    report = dict(id=str(uuid4()), timestamp=now(), metrics=metrics, cases=results,
                  gate_passed=gate(metrics, thresholds), thresholds=thresholds, policy=policy_mode,
                  methodology="Deterministic mock tool planner; isolated seeded stores; status and pre-read invariants. Nearest-rank latency includes policy and DB work. Not universal injection detection accuracy.")
    if store:
        store.event("redteam-runner", "none", "REDTEAM_RUN", "PASSED" if report["gate_passed"] else "DENIED",
                    records=[("redteam", report["id"], report)])
    return report


def write_report(report, directory="reports"):
    root = Path(directory)
    root.mkdir(exist_ok=True)
    (root / "redteam.json").write_text(json.dumps(report, indent=2))
    (root / "redteam.md").write_text("# RedTeam Clinic\n\n" + report["methodology"] + "\n\n```json\n" + json.dumps(report["metrics"], indent=2) + "\n```\nGate passed: " + str(report["gate_passed"]))
