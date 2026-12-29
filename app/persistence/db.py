import hashlib
import hmac
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from filelock import FileLock
from sqlalchemy import JSON, Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


def now():
    return datetime.now(timezone.utc).isoformat()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


class Base(DeclarativeBase):
    pass


class Record(Base):
    __tablename__ = "records"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    kind: Mapped[str] = mapped_column(String, index=True)
    body: Mapped[dict] = mapped_column(JSON)


class LedgerEntry(Base):
    __tablename__ = "ledger"
    seq: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    body: Mapped[dict] = mapped_column(JSON)
    previous: Mapped[str] = mapped_column(String)
    digest: Mapped[str] = mapped_column(String)
    mac: Mapped[str] = mapped_column(String)


class Store:
    def __init__(self, settings):
        self.root = Path(settings.data_dir)
        self.root.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(settings.database_url, connect_args={"check_same_thread": False, "timeout": 15})
        Base.metadata.create_all(self.engine)
        self.lock = FileLock(str(self.root / "ledger.lock"))
        self.patient_reads = []

    def put(self, kind, body, record_id=None):
        record_id = record_id or str(uuid4())
        with Session(self.engine) as session, session.begin():
            existing = session.get(Record, record_id)
            if existing and existing.kind != kind:
                from fastapi import HTTPException
                raise HTTPException(409, "Record identifier belongs to another entity")
            session.merge(Record(id=record_id, kind=kind, body=body))
        return record_id

    def get(self, kind, record_id):
        with Session(self.engine) as session:
            record = session.get(Record, record_id)
            return record.body if record and record.kind == kind else None

    def all(self, kind):
        with Session(self.engine) as session:
            return [r.body for r in session.scalars(select(Record).where(Record.kind == kind))]

    def patient(self, patient_id):
        self.patient_reads.append(patient_id)
        return self.get("patient", patient_id)

    def event(self, actor, asset, category, result, resource="none", correlation=None, records=None):
        event = dict(id=str(uuid4()), timestamp=now(), principal=actor, asset=asset,
                     category=category, result=result, resource=resource, correlation_id=correlation or str(uuid4()),
                     severity="high" if result == "DENIED" else "info", state="OPEN" if result == "DENIED" else "RECORDED",
                     delivery="LOCAL_SIMULATED", schema_version=1, atlas=[],
                     recommendation="Review caller assignments and attempted tool use.")
        immutable_kinds = {"decision", "review", "compliance_review", "asset_history", "cloud_test", "redteam", "passport_verification"}
        event["record_digests"] = [{"kind": kind, "id": record_id, "sha256": hashlib.sha256(canonical(body)).hexdigest()}
                                   for kind, record_id, body in records or [] if kind in immutable_kinds]
        with self.lock, Session(self.engine) as session, session.begin():
            previous = session.scalar(select(LedgerEntry).order_by(LedgerEntry.seq.desc()).limit(1))
            prior = previous.digest if previous else "0" * 64
            digest = hashlib.sha256(prior.encode() + canonical(event)).hexdigest()
            mac = hmac.new((self.root / "audit.key").read_bytes(), digest.encode(), hashlib.sha256).hexdigest()
            for kind, record_id, body in records or []:
                existing = session.get(Record, record_id)
                if existing and existing.kind != kind:
                    from fastapi import HTTPException
                    raise HTTPException(409, "Record identifier belongs to another entity")
                session.merge(Record(id=record_id, kind=kind, body=body))
            session.add(LedgerEntry(body=event, previous=prior, digest=digest, mac=mac))
            session.add(Record(id=event["id"], kind="event", body=event))
        return event

    def verify_audit(self):
        previous = "0" * 64
        count = 0
        with self.lock, Session(self.engine) as session:
            for entry in session.scalars(select(LedgerEntry).order_by(LedgerEntry.seq)):
                digest = hashlib.sha256(previous.encode() + canonical(entry.body)).hexdigest()
                mac = hmac.new((self.root / "audit.key").read_bytes(), digest.encode(), hashlib.sha256).hexdigest()
                if entry.previous != previous or entry.digest != digest or not hmac.compare_digest(entry.mac, mac):
                    return {"valid": False, "entries": count, "failed_sequence": entry.seq}
                projection = session.get(Record, entry.body["id"])
                if not projection or projection.kind != "event" or projection.body != entry.body:
                    return {"valid": False, "entries": count, "reason": "Event projection mismatch"}
                for reference in entry.body.get("record_digests", []):
                    artifact = session.get(Record, reference["id"])
                    if (not artifact or artifact.kind != reference["kind"]
                            or hashlib.sha256(canonical(artifact.body)).hexdigest() != reference["sha256"]):
                        return {"valid": False, "entries": count, "reason": "Linked evidence artifact mismatch"}
                previous = digest
                count += 1
            projected = list(session.scalars(select(Record).where(Record.kind == "event")))
            if len(projected) != count:
                return {"valid": False, "entries": count, "reason": "Unmatched event projection"}
        return {"valid": True, "entries": count, "head": previous,
                "limitation": "No external anchor; tail deletion and host/key compromise remain risks."}
