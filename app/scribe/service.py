import re
from uuid import uuid4
from filelock import FileLock
from fastapi import HTTPException
from app.agentguard.broker import Broker
from app.gateway.privacy import redact
from app.persistence.db import now


def verify(transcript, candidate):
    findings = []
    facts = {}
    for key in ("allergy", "medication", "symptoms"):
        match = re.search(rf"{key}:\s*([^\n.]+)", transcript, flags=re.I)
        if match:
            fact = match.group(1).strip()
            facts[key] = fact
            if fact.lower() not in candidate.lower():
                findings.append(dict(category="missing_allergy" if key == "allergy" else "dose_or_fact_mismatch",
                                     source_span=fact, confidence="deterministic exact-field comparison"))
    candidate_facts = re.findall(r"(?:allergy|medication|symptoms):\s*([^\n.]+)", candidate, flags=re.I)
    for fact in candidate_facts:
        if fact.strip().lower() not in transcript.lower():
            findings.append(dict(category="unsupported_fact", source_span=fact.strip(), confidence="exact-field comparison"))
    source_sentences = {s.strip().lower() for s in re.split(r"[\n.]", transcript) if s.strip()}
    for sentence in re.split(r"[\n.]", candidate):
        if sentence.strip() and sentence.strip().lower() not in source_sentences:
            findings.append(dict(category="unmatched_statement", source_span=sentence.strip(), confidence="low; may be paraphrase"))
    if redact(candidate)["matches"]:
        findings.append(dict(category="sensitive_identifier", source_span="[REDACTED]", confidence="regex match"))
    if not facts:
        findings.append(dict(category="unstructured_source", source_span="", confidence="low; expected Allergy/Medication/Symptoms fields"))
    return findings


def draft(store, settings, user, request):
    Broker(store, settings).authorize(user, request.asset_id, request.patient_id, "scribe")
    if settings.provider_mode == "mock":
        candidate = request.candidate if request.candidate is not None else request.transcript
    else:
        from app.providers.live import LiveProvider
        live = LiveProvider(settings, settings.provider_mode)
        asset = store.get("asset", request.asset_id)
        if asset["provider"] != settings.provider_mode or asset["region"] != live.config["region"] or asset.get("model") != live.config["model"]:
            raise HTTPException(403, "Asset does not match approved cloud deployment")
        candidate = request.candidate if request.candidate is not None else live.generate(
            "Draft a synthetic note using only the Allergy, Medication and Symptoms facts below. Preserve exact dose/allergy values and headings. Do not add advice.\n" + redact(request.transcript)["text"])
    findings = verify(request.transcript, candidate)
    identifier = str(uuid4())
    record = dict(id=identifier, patient_id=request.patient_id, asset_id=request.asset_id,
                  source_reference="synthetic-transcript:" + identifier, transcript=request.transcript,
                  draft=redact(candidate)["text"], findings=findings, status="DRAFT", author=user["principal"],
                  reviewer=None, timestamp=now(), provider="mock deterministic extractive draft" if settings.provider_mode == "mock" else settings.provider_mode,
                  limitations="Selected exact-field checks only; not validated clinical safety assurance.", history=[])
    store.put("draft", record, identifier)
    return record


def review(store, settings, user, draft_id, request):
    with FileLock(str(store.root / "scribe-review.lock")):
        return _review_locked(store, settings, user, draft_id, request)


def _review_locked(store, settings, user, draft_id, request):
    record = store.get("draft", draft_id)
    if not record:
        raise HTTPException(404, "Draft not found")
    Broker(store, settings).authorize(user, record["asset_id"], record["patient_id"], "review")
    if record["status"] != "DRAFT":
        raise HTTPException(409, "Draft already reviewed")
    if not request.acknowledge_limitations:
        raise HTTPException(422, "Clinician acknowledgement required")
    if request.correction is not None:
        record["draft"] = redact(request.correction)["text"]
        record["findings"] = verify(record["transcript"], request.correction)
    if request.decision == "REVIEWED" and record["findings"]:
        raise HTTPException(409, "Resolve verifier findings before approving this demo draft")
    record.update(status=request.decision, reviewer=user["principal"])
    trail = dict(id=str(uuid4()), draft_id=draft_id, reviewer=user["principal"], status=request.decision, timestamp=now())
    record["history"].append(trail)
    store.event(user["principal"], record["asset_id"], "CLINICIAN_REVIEW", request.decision,
                records=[("draft", draft_id, record), ("review", trail["id"], trail)])
    return record


def finalize(store, settings, user, draft_id):
    record = store.get("draft", draft_id)
    if not record:
        raise HTTPException(404, "Draft not found")
    Broker(store, settings).authorize(user, record["asset_id"], record["patient_id"], "review")
    if record["status"] != "REVIEWED":
        raise HTTPException(409, "Authenticated clinician review required")
    return {"draft_id": draft_id, "status": "REVIEWED", "export": record["draft"], "ehr_delivery": "not configured"}
