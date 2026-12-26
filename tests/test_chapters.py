import pytest
from fastapi.testclient import TestClient
from plastic_ledger.app import create_app
from plastic_ledger.config import Settings

SECRET = "test-django-secret-32-bytes-long"

@pytest.fixture()
def client(tmp_path):
    (tmp_path / "01-prologue.md").write_text("# Prologue\n\nFree text here.")
    (tmp_path / "02-chapter-1-the-execution-gap.md").write_text(
        "# Chapter 1\n\n" + " ".join(["word"] * 1000))
    (tmp_path / "03-chapter-2-the-woman-who-didnt-rush.md").write_text("# Chapter 2\n\nLocked text.")
    (tmp_path / "04-chapter-3-nodes-in-the-dark.md").write_text("# Chapter 3\n\nLocked text.")
    settings = Settings(
        secret_signing_key="unit-test-signing-key-32-bytes-long",
        lnbits_webhook_secret="test-webhook-secret",
        django_shared_secret=SECRET,
        manuscript_dir=str(tmp_path),
        subscribers_db=str(tmp_path / 'subs.db'),
    )
    return TestClient(create_app(settings), headers={"X-Service-Secret": SECRET})

def test_catalog_lists_free_and_locked(client):
    chapters = client.get("/api/chapters").json()
    by_slug = {c["slug"]: c for c in chapters}
    assert by_slug["prologue"]["free"] is True
    assert by_slug["chapter-1-excerpt"]["free"] is True
    assert by_slug["chapter-2"]["free"] is False

def test_prologue_is_free(client):
    resp = client.get("/api/chapters/prologue")
    assert resp.status_code == 200
    assert "Free text here" in resp.json()["markdown"]

def test_excerpt_is_truncated(client):
    body = client.get("/api/chapters/chapter-1-excerpt").json()["markdown"]
    assert len(body.split()) < 800
    assert "Excerpt ends" in body

def test_locked_chapter_requires_payment(client):
    assert client.get("/api/chapters/chapter-2").status_code == 402

def test_unknown_chapter_404(client):
    assert client.get("/api/chapters/chapter-99").status_code == 404

def test_bad_token_rejected(client):
    resp = client.get("/api/chapters/chapter-2",
                      headers={"X-Payment-Hash": "abc", "X-Unlock-Token": "pl340.fake.fake"})
    assert resp.status_code == 402

def test_full_unlock_flow(client):
    inv = client.post("/api/invoice", json={"reader_label": "Kael"}).json()
    h = inv["payment_hash"]
    status = client.get(f"/api/invoice/{h}/status").json()
    assert status == {"paid": False, "unlock_token": None}

    client.post("/api/webhooks/lnbits",
                json={"payment_hash": h, "paid": True},
                headers={"X-Webhook-Secret": "test-webhook-secret"})

    status = client.get(f"/api/invoice/{h}/status").json()
    assert status["paid"] is True
    token = status["unlock_token"]

    resp = client.get("/api/chapters/chapter-2",
                      headers={"X-Payment-Hash": h, "X-Unlock-Token": token})
    assert resp.status_code == 200
    assert "Locked text" in resp.json()["markdown"]

def test_static_assets_served(client):
    for path in ["/static/css/world.css", "/static/js/app.js",
                 "/static/js/reader.js", "/static/views/reader.html"]:
        assert client.get(path).status_code == 200, path

def test_index_has_no_absolute_api_paths(client):
    # regression: absolute /api/ breaks behind the Django /ledger/world/ proxy
    for path in ["/", "/static/js/app.js", "/static/js/reader.js"]:
        assert "fetch('/api/" not in client.get(path).text, path

def test_secret_gate_blocks_anonymous(client):
    anon = TestClient(client.app)
    assert anon.get("/api/chapters").status_code == 403

def test_subscribe_flow(client):
    r = client.post("/api/subscribe", json={"email": "Reader@Example.com"})
    assert r.json() == {"subscribed": True, "already": False}
    r = client.post("/api/subscribe", json={"email": "reader@example.com"})
    assert r.json() == {"subscribed": True, "already": True}
    assert client.post("/api/subscribe", json={"email": "nope"}).status_code == 422

def test_qr_endpoint(client):
    r = client.get("/api/qr", params={"text": "lnbc3400n1ptest"})
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("image/svg+xml")
    assert client.get("/api/qr", params={"text": "hello"}).status_code == 422
