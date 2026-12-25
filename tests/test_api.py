from fastapi.testclient import TestClient
from plastic_ledger.app import create_app
from plastic_ledger.config import Settings


def get_test_client() -> TestClient:
    settings = Settings(
        secret_signing_key="unit-test-signing-key-32-bytes-long",
        lnbits_webhook_secret="test-webhook-secret",
        unlock_price_sats=340,
        django_shared_secret="test-django-secret-32-bytes-long",
    )
    return TestClient(create_app(settings), headers={"X-Service-Secret": "test-django-secret-32-bytes-long"})


def test_index_serves_stone_core_transceiver():
    client = get_test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert "STONE-CORE TRANSCEIVER" in resp.text


def test_brask_chat_is_interrupted_by_sera():
    client = get_test_client()
    resp = client.post("/api/chat", json={"mode": "brask", "message": "Tell me about the pool"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["interrupted_by_sera"] is True
    assert "SERA" in body["reply"]


def test_340_sat_invoice_webhook_and_unlock_flow():
    client = get_test_client()

    inv = client.post("/api/invoice", json={"reader_label": "Kael"}).json()
    assert inv["amount_sats"] == 340
    payment_hash = inv["payment_hash"]

    locked = client.get(f"/api/preview/{payment_hash}")
    assert locked.status_code == 402

    bad_hook = client.post(
        "/api/webhooks/lnbits",
        json={"payment_hash": payment_hash, "paid": True},
        headers={"X-Webhook-Secret": "wrong"},
    )
    assert bad_hook.status_code == 401

    ok_hook = client.post(
        "/api/webhooks/lnbits",
        json={"payment_hash": payment_hash, "paid": True},
        headers={"X-Webhook-Secret": "test-webhook-secret"},
    )
    assert ok_hook.status_code == 200
    token = ok_hook.json()["unlock_token"]

    unlocked = client.get(
        f"/api/preview/{payment_hash}",
        headers={"X-Unlock-Token": token},
    )
    assert unlocked.status_code == 200
    assert "Chapters 1 to 3 Unlocked" in unlocked.json()["title"]
