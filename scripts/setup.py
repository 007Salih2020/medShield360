"""Create local-only sandbox material; never print secrets."""
import json
import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path


def setup(data_dir="data"):
    root = Path(data_dir)
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(root, 0o700)
    if not Path(".env").exists():
        Path(".env").write_text(Path(".env.example").read_text())
        os.chmod(".env", 0o600)
    identities = root / "identities.json"
    if not identities.exists():
        expires = (datetime.now(timezone.utc) + timedelta(days=7)).isoformat()
        users = []
        for principal, role, patients in [
            ("doctor.alex", "clinician", ["PAT-1001"]),
            ("admin.demo", "admin", []),
            ("scheduler.demo", "scheduler", []),
        ]:
            users.append(dict(principal=principal, role=role, patients=patients,
                              token=secrets.token_urlsafe(32), active=True, expires=expires))
        fd = os.open(identities, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as handle:
            json.dump(users, handle)
    key = root / "audit.key"
    if not key.exists():
        fd = os.open(key, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(secrets.token_bytes(32))
    return root


if __name__ == "__main__":
    setup()
    print("Sandbox initialized. Credentials: data/identities.json (private, expires in 7 days).")
