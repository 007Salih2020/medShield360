PY = .venv/bin/python
.PHONY: setup seed test lint run-api run-ui docker-up docker-down
setup:
	python3 -m venv .venv
	$(PY) -m pip install -r requirements.lock.txt
	$(PY) -m scripts.setup
seed:
	$(PY) -m scripts.seed
test:
	$(PY) -m pytest -q
lint:
	$(PY) -m ruff check app scripts tests dashboard ui.py
run-api:
	$(PY) -m scripts.serve
run-ui:
	$(PY) -m streamlit run ui.py --server.address=127.0.0.1
docker-up:
	docker compose up --build
docker-down:
	docker compose down

redteam model-verify model-tamper-demo audit-verify evidence smoke-azure smoke-bedrock:
	$(PY) -m scripts.operations $@
demo:
	$(PY) -m scripts.demo
policy-test:
	.tools/opa test policies/rego -v
security-check:
	$(PY) -m pip_audit -r requirements.lock.txt
verify:
	$(PY) -m scripts.verify_all
