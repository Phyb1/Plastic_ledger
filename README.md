# The Plastic Ledger — Interactive Promotional Engine

A modular, testable Python + Web interactive companion for *The Plastic Ledger* (Book 1 of *The Plastic Ledger Saga*).

## Included Modules

1. **Stone-Core Transceiver Web App (`GET /`)**:
   - **Living Ink Ledger Simulator**: Evaluates State `1` uptime vs. waking-dream drift, models Eternity Locks (e.g., Kael's 21-night circuit), and renders a Data Remnant Receipt.
   - **Dual-Mode Terminal Chat**: Switch between **Sera Mode** (calm, everyday analogies for the lexicon) and **Brask / Ledger Trap Mode** (satirical high-leverage pool pitch interrupted by Sera).
   - **Block-Height Serialized Reader**: Syncs with a live block ticker (or offline fallback), reveals Data Remnant footnotes, and includes an **"Unscanned Room" Toggle** (Mara's hearth privacy mode).
2. **340-Sat Lightning Unlock & LNbits Webhook (`POST /api/invoice`, `POST /api/webhooks/lnbits`)**:
   - Generates a 340-satoshi Lightning invoice matching Kael's cold-storage hardware key balance and verifies HMAC-signed unlock tokens upon payment.
3. **Cursed Cluster Containment Puzzle (`POST /api/puzzle/verify`)**:
   - Interactive validation of the Five-Line Equation (*Time, Value, Aware Digits, Dimensions, Names*) to neutralize Vane's 400-satoshi negative-value cluster.
4. **State `0` Ping Bot (`src/plastic_ledger/ping_bot.py`)**:
   - Deterministic lore engine for `#PingMyPage` / `#AuditMySoul` social replies (assigns Earth 1/2/3 archive fragments and Sera-voiced prophetic pings) plus Proof-of-Read badge verification.

## Quickstart Setup

### 1. Create a virtual environment & install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` to add your LNbits API key/URL (optional—runs in local simulation mode out of the box) and Nostr relay/private key settings if running the live social worker.

### 3. Run the test suite

```bash
pytest
```

### 4. Start the web server & simulator

```bash
uvicorn plastic_ledger.app:app --reload --port 8000
```

Open `http://127.0.0.1:8000` in your browser.

### 5. Run a CLI `#PingMyPage` simulation

```bash
python -m plastic_ledger.ping_bot --handle "@kael_ridge"
```
