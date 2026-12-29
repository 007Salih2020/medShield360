#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -x .venv/bin/python ]]; then
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import fastapi, streamlit, sqlalchemy, cryptography, filelock, pydantic_settings' >/dev/null 2>&1; then
  PIP_CACHE_DIR="$PWD/.cache/pip" .venv/bin/python -m pip install -r requirements.lock.txt
fi
.venv/bin/python -m scripts.setup
exec .venv/bin/python "$PWD/scripts/launch.py" "$@"
