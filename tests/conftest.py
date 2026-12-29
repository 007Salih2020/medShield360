import json
import pytest
from fastapi.testclient import TestClient
from app.config import Settings
from app.main import create_app


@pytest.fixture
def client(tmp_path):
    settings = Settings(_env_file=None, provider_mode="mock", data_dir=str(tmp_path), database_url=f"sqlite:///{tmp_path}/test.db", policy_mode="mock")
    with TestClient(create_app(settings)) as client:
        users = json.loads((tmp_path / "identities.json").read_text())
        client.tokens = {u["role"]: {"Authorization": "Bearer " + u["token"]} for u in users}
        yield client
