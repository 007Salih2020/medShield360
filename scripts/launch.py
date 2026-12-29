"""Local supervisor: restarts only processes whose project/run identity matches."""
import argparse
import json
import os
from pathlib import Path
import shutil
import signal
import socket
import subprocess
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / "data/launcher.json"


def choose_port(preferred, excluded=()):
    for port in range(preferred, min(preferred + 100, 65536)):
        if port in excluded:
            continue
        with socket.socket() as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError("No free port in the requested 100-port range")


def stop_previous():
    if not STATE.exists():
        return
    state = json.loads(STATE.read_text())
    pid = state["pid"]
    check = subprocess.run(["ps", "-p", str(pid), "-o", "command="], capture_output=True, text=True)
    expected = str(Path(__file__).resolve())
    if check.returncode == 0 and expected in check.stdout and state["run_id"] in check.stdout:
        os.kill(pid, signal.SIGTERM)
        for _ in range(50):
            if not STATE.exists():
                return
            time.sleep(0.1)
        raise RuntimeError("Previous project process did not stop; refusing to kill unrelated services")
    STATE.unlink(missing_ok=True)


def clean_cache(packages=False):
    roots = [ROOT / name for name in ("app", "scripts", "tests", "dashboard")]
    if packages:
        roots.append(ROOT / ".venv/lib")
    for root in roots:
        for cache in root.rglob("__pycache__"):
            shutil.rmtree(cache, ignore_errors=True)
    for name in (".pytest_cache", ".ruff_cache", ".cache/pip"):
        shutil.rmtree(ROOT / name, ignore_errors=True)


def serve(run_id, ui_port, api_port):
    children = []
    STATE.parent.mkdir(exist_ok=True)
    STATE.write_text(json.dumps(dict(pid=os.getpid(), run_id=run_id, ui_port=ui_port, api_port=api_port)))
    os.chmod(STATE, 0o600)

    def stop(signum=None, frame=None, exit_code=0):
        for child in children:
            if child.poll() is None:
                child.terminate()
        for child in children:
            try:
                child.wait(timeout=8)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        if STATE.exists() and json.loads(STATE.read_text()).get("run_id") == run_id:
            STATE.unlink()
        raise SystemExit(exit_code)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    env = dict(os.environ, API_PORT=str(api_port), BIND_HOST="127.0.0.1", API_URL=f"http://127.0.0.1:{api_port}")
    children.append(subprocess.Popen([sys.executable, "-m", "scripts.serve"], cwd=ROOT, env=env))
    children.append(subprocess.Popen([sys.executable, "-m", "streamlit", "run", str(ROOT / "ui.py"),
                                      "--server.address=127.0.0.1", f"--server.port={ui_port}",
                                      "--browser.serverAddress=localhost", "--browser.gatherUsageStats=false", "--server.headless=true"], cwd=ROOT, env=env))
    print(f"Web app: http://localhost:{ui_port} | API: http://localhost:{api_port}/docs", flush=True)
    print("Credentials: data/identities.json. Synthetic local sandbox only. Ctrl-C or ./start.sh --stop closes this app.", flush=True)
    failed = 1
    try:
        while all(child.poll() is None for child in children):
            time.sleep(0.5)
        failed = next(child.returncode for child in children if child.poll() is not None)
        print(f"A service exited ({failed}); stopping its companion.", flush=True)
    finally:
        stop(exit_code=failed or 1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8502)
    parser.add_argument("--api-port", type=int, default=8000)
    parser.add_argument("--stop", action="store_true")
    parser.add_argument("--clean-package-cache", action="store_true")
    parser.add_argument("--serve", default="")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535 or not 1024 <= args.api_port <= 65535:
        parser.error("Ports must be between 1024 and 65535")
    if args.serve:
        serve(args.serve, args.port, args.api_port)
        return
    stop_previous()
    if args.stop:
        print("Stopped any verified MedShield launcher from this workspace.")
        return
    clean_cache(args.clean_package_cache)
    api_port = choose_port(args.api_port)
    ui_port = choose_port(args.port, excluded=(api_port,))
    os.execv(sys.executable, [sys.executable, str(Path(__file__).resolve()), "--serve", str(uuid.uuid4()),
                             "--port", str(ui_port), "--api-port", str(api_port)])


if __name__ == "__main__":
    main()
