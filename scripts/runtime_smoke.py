"""Run against the already-started local API; no credential output."""
import json
import os
from pathlib import Path
import httpx
from streamlit.testing.v1 import AppTest


def main():
    api = os.getenv("API_URL", "http://127.0.0.1:8000")
    users = json.loads(Path("data/identities.json").read_text())
    tokens = {u["role"]: u["token"] for u in users}
    with httpx.Client(base_url=api, timeout=10) as client:
        assert client.get("/ready").status_code == 200
        headers = {"Authorization": "Bearer " + tokens["clinician"]}
        assert client.post("/v1/agent/workflow", headers=headers, json={}).status_code == 200
        assert client.post("/v1/agent/workflow", headers=headers, json={"patient_id": "PAT-1002"}).status_code == 403
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "ui.py"), default_timeout=20).run()
    assert not app.exception
    assert {"Project overview", "Framework catalog", "Sign in"}.issubset({tab.label for tab in app.tabs})
    app.sidebar.text_input[0].set_value(tokens["admin"]).run()
    assert not app.exception
    pages = app.sidebar.radio[0].options
    for page in pages:
        if page == "Clinical Workflow":
            app.sidebar.text_input[0].set_value(tokens["clinician"]).run()
        else:
            app.sidebar.text_input[0].set_value(tokens["admin"]).run()
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
        print("UI render PASS:", page)
    app.sidebar.text_input[0].set_value(tokens["admin"]).run()
    app.sidebar.radio[0].set_value("Compliance & Evidence").run()
    next(item for item in app.selectbox if item.label == "Jurisdiction").set_value("DE").run()
    next(item for item in app.selectbox if item.label == "Inspect framework").set_value("BDSG").run()
    assert not app.exception
    print("Framework filter interaction PASS: DE / BDSG")
    print(f"HTTP health, allowed read, denied read and all {len(pages)} page renders PASS")


if __name__ == "__main__":
    main()
