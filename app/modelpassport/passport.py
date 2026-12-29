import base64
import hashlib
import json
import os
from uuid import uuid4
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from filelock import FileLock
from app.persistence.db import canonical, now


def create(store):
    root = store.root / "models"
    root.mkdir(exist_ok=True, mode=0o700)
    with FileLock(str(root / "signing.lock")):
        private_path = root / "signing.key"
        public_path = root / "trusted.pub"
        if not private_path.exists():
            key = Ed25519PrivateKey.generate()
            fd = os.open(private_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as handle:
                handle.write(key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption()))
            public_path.write_bytes(key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw))
        key = Ed25519PrivateKey.from_private_bytes(private_path.read_bytes())
        artifact = root / "demo_model.json"
        if not artifact.exists():
            artifact.write_text(json.dumps({"format": "safe-json", "weights": [0.1, 0.2, 0.3], "synthetic": True}))
        manifest = dict(id=str(uuid4()), sha256=hashlib.sha256(artifact.read_bytes()).hexdigest(),
                        artifact="demo_model.json", format="JSON", source="local harmless fixture", license="MIT",
                        dataset_lineage="fixtures/synthetic_fhir; illustrative reference only", timestamp=now(),
                        code_version="6.0.0", approval="PENDING_HUMAN_RELEASE", scan="NOT_RUN: ModelScan unavailable",
                        test_results="See reports; signature does not establish safety or training provenance")
        signature = base64.b64encode(key.sign(canonical(manifest))).decode()
        passport = dict(manifest=manifest, signature=signature)
        (root / "passport.json").write_text(json.dumps(passport, indent=2))
        store.put("passport", {"id": manifest["id"], **passport}, manifest["id"])
        return passport


def verify_bytes(passport, artifact, trusted_public_key):
    try:
        Ed25519PublicKey.from_public_bytes(trusted_public_key).verify(
            base64.b64decode(passport["signature"], validate=True), canonical(passport["manifest"]))
        return hashlib.sha256(artifact).hexdigest() == passport["manifest"]["sha256"]
    except (InvalidSignature, ValueError, KeyError, TypeError):
        return False


def verify(store, tamper=False):
    root = store.root / "models"
    try:
        passport = json.loads((root / "passport.json").read_text())
        artifact = (root / "demo_model.json").read_bytes()
        if tamper:
            artifact = artifact + b" "
        valid = verify_bytes(passport, artifact, (root / "trusted.pub").read_bytes())
    except (OSError, ValueError):
        valid = False
    event = store.event("model-verifier", "scribe-demo", "MODEL_INTEGRITY", "VERIFIED" if valid else "DENIED")
    result = {"id": str(uuid4()), "event_reference": event["id"], "valid": valid, "tamper_simulation": tamper, "timestamp": now(),
              "promotion": "PENDING_HUMAN_RELEASE" if valid else "BLOCKED"}
    store.put("passport_verification", result, result["id"])
    return result
