# Operations runbook

Use Python 3.11+ and `./start.sh`, or Docker with Compose. `./start.sh --port 8600 --api-port 8100`
selects requested ports, then the next available ports if busy. A prior verified launcher from
this workspace is stopped with SIGTERM. Unrelated processes are never killed. `./start.sh --stop`
stops this project's managed processes. Ctrl-C also stops both child services.

The launcher clears workspace Python/test/lint caches. `--clean-package-cache` additionally
clears `.venv` Python bytecode and project-local pip download cache. Global package caches,
installed libraries, clinical data, credentials and evidence are not deleted. It does not repair
arbitrary broken environments; `make setup` reinstalls the tested lockfile.

Credentials: local `data/identities.json`, mode 0600 under mode-0700 data directory; seven-day
expiry. Use clinician for patient workflows, admin for evidence/SOC/model operations. To revoke,
stop the app, set the relevant identity active=false in that protected file, restart. To rotate
all sessions, stop the app, remove only identities.json, run make setup. Never publish this file.
Compose tokens: `docker compose exec api python -c 'from pathlib import Path; print(Path("data/identities.json").read_text())'`
prints local demo secrets to your own terminal; do not paste them into chat or logs.

If OPA is down, /ready and patient calls return 503. Start the sidecar and verify health. Do not
change to mock policy as an automatic recovery. For a deliberate test-only standalone session,
POLICY_MODE=mock is explicit. Unknown provider mode also fails closed.

If Streamlit reports backend unavailable, inspect API health and API_URL. If credentials expired,
rotate sessions. If an audit check fails, preserve data and investigate; never overwrite history
to make the badge green. A broken model manifest blocks verification. Signing a new manifest
is a local sandbox administrative action, not human release approval.

For backup experiments, stop services and copy the entire data directory including SQLite and
keys to a protected location. Restore into an isolated sandbox and run audit/model verification.
No backup automation, retention purge, restore drill or production disaster recovery is claimed.

## Configuration actually consumed

| Setting | Behavior |
|---|---|
| APP_ENV | Must be sandbox; other environments refuse local-demo startup |
| PROVIDER_MODE | mock works; all others fail closed |
| POLICY_MODE | mock (explicit test-only) or opa (HTTP sidecar); unknown mode denies |
| DATABASE_URL | SQLite file URL only in this implementation |
| DATA_DIR | Local secret/model directory, default data |
| OPA_URL | Trusted configured OPA base URL; never supplied by requests |
| API_URL | Streamlit backend URL |
| API_PORT / BIND_HOST | Native API bind settings; launcher forces loopback |

Cloud/region/webhook variables in .env.example document future tenant integration inputs;
they do not enable cloud connectivity. AUDIT_HMAC_KEY is not consumed: this sandbox generates
and uses protected data/audit.key. Remove that example field before adopting an enterprise
vault-backed configuration to avoid ambiguity. Presidio coverage is not claimed or auto-enabled.

## Updated cloud behavior and project location

The active source is MedShield360. Compose keeps its original project name to preserve the existing
volume and tokens after the rename. Public overview/catalog are visible at http://localhost:8502.
Cloud settings are now consumed by the API; the older configuration table above describes the
initial mock-only checkpoint. See docs/cloud_integration.md for current settings and authentication.
The local `.env` is never overwritten by setup. The restored .env.example contains no secrets.
