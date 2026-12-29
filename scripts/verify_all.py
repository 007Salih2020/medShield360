import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

COMMANDS = [
    [sys.executable, "-m", "pytest", "-q"],
    [sys.executable, "-m", "ruff", "check", "app", "scripts", "tests", "dashboard", "ui.py"],
    [sys.executable, "-m", "scripts.seed"],
    [sys.executable, "-m", "scripts.demo"],
    [sys.executable, "-m", "scripts.operations", "redteam"],
    [sys.executable, "-m", "scripts.operations", "model-tamper-demo"],
    [sys.executable, "-m", "scripts.operations", "audit-verify"],
    [sys.executable, "-m", "scripts.operations", "evidence"],
]


def main():
    root = Path("reports")
    root.mkdir(exist_ok=True)
    commands = list(COMMANDS)
    if Path(".tools/opa").exists():
        commands.append([".tools/opa", "test", "policies/rego", "-v"])
    records = []
    for index, command in enumerate(commands):
        process = subprocess.run(command, capture_output=True, text=True)
        path = root / f"verification-{index+1}.txt"
        path.write_text(process.stdout + process.stderr)
        records.append(dict(command=command, exit_code=process.returncode, output=str(path),
                            timestamp=datetime.now(timezone.utc).isoformat()))
        print("PASS" if process.returncode == 0 else "FAIL", " ".join(command))
    (root / "verification.json").write_text(json.dumps(records, indent=2))
    return int(any(r["exit_code"] for r in records))


if __name__ == "__main__":
    raise SystemExit(main())
