import hashlib
from uuid import uuid4
from app.compliance.catalog import frameworks, controls
from app.persistence.db import canonical, now


def evidence(store, jurisdiction=None, business_line="hospital", framework_id=None):
    selected = frameworks(jurisdiction, business_line)
    if framework_id:
        selected = [f for f in selected if f["framework_id"] == framework_id]
    selected_ids = {cid for f in selected for cid in f["control_ids"]}
    records = {kind: store.all(kind) for kind in ("decision", "event", "redteam", "review", "passport_verification", "compliance_review")}
    audit = store.verify_audit()
    output = []
    for control in controls():
        cid = control["control_id"]
        if cid not in selected_ids:
            continue
        kind = control["evidence_kind"]
        refs = []
        if cid in {"MS-ABAC-02", "MS-AGENT-08", "MS-REGION-07", "MS-AI-03"}:
            refs = [r["id"] for r in records["decision"] if not r["allow"] and cid in r.get("violated_rule_ids", [])]
        elif cid == "MS-ID-01":
            refs = [r["id"] for r in records["event"] if r["category"] == "AUTH_FAILURE"]
        elif kind == "event":
            refs = [r["id"] for r in records[kind] if r["result"] == "DENIED" and r["category"] == "TOOL_ACCESS"]
        elif kind == "redteam":
            refs = [r["id"] for r in records[kind] if r["gate_passed"]]
        elif kind == "passport":
            verifications = sorted(records["passport_verification"], key=lambda r: r["timestamp"])
            current = [r for r in verifications if not r["tamper_simulation"]]
            refs = [current[-1]["id"]] if current and current[-1]["valid"] else []
        elif kind == "review":
            refs = [r["id"] for r in records[kind] if r["status"] == "REVIEWED"]
        elif kind == "audit" and audit["valid"] and audit["entries"]:
            refs = ["audit-head:" + audit["head"]]
        if not audit["valid"]:
            refs = []
        output.append({**control, "technical_status": "PARTIAL" if refs else "GAP",
                       "applicability": "NEEDS_REVIEW", "source_evidence": refs[-20:],
                       "reviewed_by": None, "business_line": business_line})
    assessments = []
    for framework in selected:
        mapped = [c for c in output if c["control_id"] in framework["control_ids"]]
        reviews = sorted([r for r in records["compliance_review"] if r["framework_id"] == framework["framework_id"]
                          and r["business_line"] == business_line and r["jurisdiction"] == (jurisdiction or "all")],
                         key=lambda r: r["timestamp"])
        assessments.append({**framework, "mapped_controls": len(mapped),
                            "controls_with_evidence": sum(bool(c["source_evidence"]) for c in mapped),
                            "technical_gaps": sum(c["technical_status"] == "GAP" for c in mapped),
                            "applicability": reviews[-1]["applicability"] if reviews else "NEEDS_REVIEW",
                            "review": reviews[-1] if reviews else None,
                            "assurance": "Technical mappings only; not framework compliance"})
    package = dict(id=str(uuid4()), timestamp=now(), tool_version="6.1.0", scope="synthetic sandbox",
                   jurisdiction=jurisdiction or "all", business_line=business_line, controls=output,
                   frameworks=assessments, audit=audit,
                   disclaimer="Illustrative technical mappings; no regulatory compliance or certification.")
    package["sha256"] = hashlib.sha256(canonical(package)).hexdigest()
    return package


def markdown(package):
    lines = ["# MedShield 360 technical evidence", package["disclaimer"],
             f"Generated: {package['timestamp']}", f"Package: {package['id']}", f"SHA-256: {package['sha256']}",
             "", "## Framework assessments", "| Framework | Mapped controls | With evidence | Gaps | Applicability |",
             "|---|---:|---:|---:|---|"]
    for f in package["frameworks"]:
        lines.append(f"| {f['framework_id']} | {f['mapped_controls']} | {f['controls_with_evidence']} | {f['technical_gaps']} | {f['applicability']} |")
    lines.extend(["", "## Engineering controls", "| Control | Technical status | References | Manual gaps |", "|---|---|---|---|"])
    for c in package["controls"]:
        lines.append(f"| {c['control_id']} | {c['technical_status']} | {', '.join(c['source_evidence'])} | {'; '.join(c['manual_evidence_required'])} |")
    return "\n".join(lines)
