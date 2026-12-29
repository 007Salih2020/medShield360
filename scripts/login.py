"""Copy a local sandbox token to the clipboard without printing credentials."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--role", choices=["clinician", "admin", "scheduler"], default="clinician")
    parser.add_argument("--docker", action="store_true", help="Use this project's Compose API credentials")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    try:
        if args.docker:
            result = subprocess.run(["docker", "compose", "exec", "-T", "api", "python", "-c",
                                     "from pathlib import Path; print(Path('data/identities.json').read_text())"],
                                    cwd=root, capture_output=True, text=True, check=True)
            users = json.loads(result.stdout)
        else:
            users = json.loads((root / "data/identities.json").read_text())
        user = next(user for user in users if user["role"] == args.role)
        if not user["active"] or datetime.fromisoformat(user["expires"]) <= datetime.now(timezone.utc):
            print("Session expired or revoked. Follow the credential rotation instructions in docs/runbook.md.")
            return 1
        command = None
        for binary, arguments in [("pbcopy", []), ("wl-copy", []), ("xclip", ["-selection", "clipboard"])]:
            if shutil.which(binary):
                command = [binary, *arguments]
                break
        if not command:
            print("Clipboard tool unavailable. Read the protected local identity file as described in README.md.")
            return 1
        subprocess.run(command, input=user["token"], text=True, check=True, capture_output=True)
        print(f"Copied {args.role} demo token. Paste into the app's Local demo login field. Clear your clipboard after login.")
        return 0
    except (OSError, ValueError, KeyError, StopIteration, subprocess.CalledProcessError):
        print("Could not copy the demo login. Check that the selected native/Compose installation is running.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
