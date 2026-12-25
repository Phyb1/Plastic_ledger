import pytest
from fastapi.testclient import TestClient
from plastic_ledger.app import create_app
from plastic_ledger.config import Settings

def test_production_refuses_default_secrets():
    with pytest.raises(ValueError):
        Settings(_env_file=None, app_env="production")

def test_production_hides_docs():
    s = Settings(_env_file=None, app_env="production",
        secret_signing_key="x" * 40,
        lnbits_webhook_secret="y" * 32,
        proof_of_read_passphrase="z" * 24, django_shared_secret="d" * 40)
    c = TestClient(create_app(s), headers={"X-Service-Secret": "d" * 40})
    assert c.get("/docs").status_code == 404
    assert c.get("/openapi.json").status_code == 404
