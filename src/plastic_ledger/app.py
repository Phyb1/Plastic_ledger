import hmac
import io
import re

import segno
from fastapi.responses import Response
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from plastic_ledger.chapters import CATALOG, get_chapter, read_chapter
from plastic_ledger.chat_engine import generate_terminal_reply
from plastic_ledger.config import Settings, get_settings
from plastic_ledger.lightning import LightningGateway
from plastic_ledger.models import (
    ChatRequest,
    ChatResponse,
    InvoiceCreateRequest,
    InvoiceResponse,
    PingBotReply,
    PuzzleResult,
    PuzzleSubmission,
    SimulationInput,
    SimulationResult,
    WebhookPayload,
)
from plastic_ledger.ping_bot import build_ping_reply, verify_proof_of_read
from plastic_ledger.puzzle import verify_containment_sequence
from plastic_ledger.simulator import evaluate_terminal_state

WEB_DIR = Path(__file__).parent / "web"


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or get_settings()
    app = FastAPI(title="The Plastic Ledger Interactive Engine", version="0.1.0", docs_url=None if cfg.app_env == "production" else "/docs", redoc_url=None if cfg.app_env == "production" else "/redoc", openapi_url=None if cfg.app_env == "production" else "/openapi.json")
    gateway = LightningGateway(cfg)

    @app.middleware("http")
    async def require_django(request, call_next):
        if request.url.path != "/api/webhooks/lnbits" and cfg.django_shared_secret:
            supplied = request.headers.get("x-service-secret", "")
            if not hmac.compare_digest(supplied, cfg.django_shared_secret):
                return JSONResponse(status_code=403, content={"detail": "Forbidden"})
        return await call_next(request)

    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
    app.state.gateway = gateway

    def get_gateway() -> LightningGateway:
        return app.state.gateway

    @app.get("/", response_class=HTMLResponse)
    async def index() -> str:
        return (WEB_DIR / "index.html").read_text(encoding="utf-8")

    @app.post("/api/simulate", response_model=SimulationResult)
    async def simulate(payload: SimulationInput) -> SimulationResult:
        return evaluate_terminal_state(payload)

    @app.post("/api/chat", response_model=ChatResponse)
    async def chat(payload: ChatRequest) -> ChatResponse:
        return generate_terminal_reply(payload)

    @app.post("/api/puzzle/verify", response_model=PuzzleResult)
    async def puzzle_verify(payload: PuzzleSubmission) -> PuzzleResult:
        return verify_containment_sequence(payload)

    @app.post("/api/invoice", response_model=InvoiceResponse)
    async def create_invoice(
        payload: InvoiceCreateRequest,
        gw: LightningGateway = Depends(get_gateway),
    ) -> InvoiceResponse:
        return await gw.create_unlock_invoice(payload.reader_label)

    @app.post("/api/webhooks/lnbits")
    async def lnbits_webhook(
        payload: WebhookPayload,
        x_webhook_secret: str = Header(default=""),
        gw: LightningGateway = Depends(get_gateway),
    ) -> dict[str, str | bool]:
        if not hmac.compare_digest(x_webhook_secret, cfg.lnbits_webhook_secret):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid webhook secret",
            )
        if not payload.paid:
            return {"unlocked": False}
        token = gw.mark_paid(payload.payment_hash)
        return {"unlocked": True, "payment_hash": payload.payment_hash, "unlock_token": token}

    @app.get("/api/preview/{payment_hash}")
    async def read_preview(
        payment_hash: str,
        x_unlock_token: str = Header(default=""),
        gw: LightningGateway = Depends(get_gateway),
    ) -> dict[str, str]:
        if not gw.is_paid(payment_hash) or not gw.verify_unlock_token(payment_hash, x_unlock_token):
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="340-satoshi cold-storage key required to read Chapters 1-3.",
            )
        return {
            "title": "The Plastic Ledger — Chapters 1 to 3 Unlocked",
            "passphrase_hint": "Look beneath the granite seam in Chapter 5.",
        }

    @app.get("/api/chapters")
    async def list_chapters() -> list[dict]:
        return [{k: c[k] for k in ("slug", "title", "free")} for c in CATALOG]

    @app.get("/api/chapters/{slug}")
    async def read_chapter_endpoint(
        slug: str,
        x_payment_hash: str = Header(default=""),
        x_unlock_token: str = Header(default=""),
        gw: LightningGateway = Depends(get_gateway),
    ) -> dict[str, str]:
        chapter = get_chapter(slug)
        if chapter is None:
            raise HTTPException(status_code=404, detail="Chapter not found")
        if not chapter["free"] and not gw.verify_unlock_token(x_payment_hash, x_unlock_token):
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="340-satoshi cold-storage key required to read Chapters 1-3.",
            )
        try:
            body = read_chapter(cfg.manuscript_dir, chapter)
        except FileNotFoundError:
            raise HTTPException(status_code=503, detail="Manuscript unavailable")
        return {"slug": slug, "title": chapter["title"], "markdown": body}

    @app.get("/api/invoice/{payment_hash}/status")
    async def invoice_status(
        payment_hash: str,
        gw: LightningGateway = Depends(get_gateway),
    ) -> dict:
        paid = await gw.check_paid(payment_hash)
        return {"paid": paid,
                "unlock_token": gw.issue_unlock_token(payment_hash) if paid else None}

    @app.get("/api/qr")
    async def invoice_qr(text: str) -> Response:
        if not re.fullmatch(r"ln(bc|tb)[a-z0-9]+", text):
            raise HTTPException(status_code=422, detail="Not a Lightning invoice")
        buf = io.BytesIO()
        segno.make(text.upper(), error="m").save(buf, kind="svg", scale=6, border=2)
        return Response(content=buf.getvalue(), media_type="image/svg+xml")

    @app.post("/api/subscribe")
    async def subscribe(payload: dict) -> dict:
        email = str(payload.get("email", "")).strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise HTTPException(status_code=422, detail="Invalid email")
        db = Path(cfg.subscribers_db).expanduser()
        db.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(db) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS subscribers "
                         "(email TEXT PRIMARY KEY, created_at TEXT)")
            cur = conn.execute(
                "INSERT OR IGNORE INTO subscribers VALUES (?, ?)",
                (email, datetime.now(timezone.utc).isoformat()))
            already = cur.rowcount == 0
        return {"subscribed": True, "already": already}

    @app.get("/api/ping/{handle}", response_model=PingBotReply)
    async def ping_handle(handle: str) -> PingBotReply:
        return build_ping_reply(handle)

    @app.post("/api/badge/verify")
    async def badge_verify(phrase: str) -> dict[str, str | bool]:
        valid = verify_proof_of_read(phrase, cfg.proof_of_read_passphrase)
        return {
            "verified": valid,
            "badge": "Earth 3 Reader (NIP-58 Eligible)" if valid else "Unverified",
        }

    return app


app = create_app()
