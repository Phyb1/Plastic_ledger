import hashlib
import hmac
import secrets
import httpx
from plastic_ledger.config import Settings
from plastic_ledger.models import InvoiceResponse


class LightningGateway:
    """Handles 340-satoshi invoice creation and signed unlock token issuance."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._paid_hashes: set[str] = set()

    async def create_unlock_invoice(self, reader_label: str) -> InvoiceResponse:
        amount = self.settings.unlock_price_sats
        if self.settings.coinos_api_token:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    f"{self.settings.coinos_base_url.rstrip('/')}/invoice",
                    json={"invoice": {"type": "lightning", "amount": amount}},
                    headers={"Authorization": f"Bearer {self.settings.coinos_api_token}"},
                )
            resp.raise_for_status()
            data = resp.json()
            return InvoiceResponse(
                payment_hash=data.get("paymentHash") or data["hash"],
                payment_request=data["text"],
                amount_sats=amount,
                mock_mode=False,
            )
        if not self.settings.lnbits_base_url or not self.settings.lnbits_api_key:
            payment_hash = hashlib.sha256(
                f"{reader_label}:{secrets.token_hex(8)}".encode()
            ).hexdigest()
            mock_bolt11 = f"lnbc{amount}n1pplasticledger{payment_hash[:24]}"
            return InvoiceResponse(
                payment_hash=payment_hash,
                payment_request=mock_bolt11,
                amount_sats=amount,
                mock_mode=True,
            )

        url = f"{self.settings.lnbits_base_url.rstrip('/')}/api/v1/payments"
        headers = {"X-Api-Key": self.settings.lnbits_api_key}
        body = {
            "out": False,
            "amount": amount,
            "memo": f"The Plastic Ledger — 340-Sat Preview ({reader_label})",
        }
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(url, json=body, headers=headers)
            resp.raise_for_status()
            data = resp.json()

        return InvoiceResponse(
            payment_hash=data["payment_hash"],
            payment_request=data["payment_request"],
            amount_sats=amount,
            mock_mode=False,
        )

    def mark_paid(self, payment_hash: str) -> str:
        self._paid_hashes.add(payment_hash)
        return self.issue_unlock_token(payment_hash)

    async def check_paid(self, payment_hash: str) -> bool:
        if self.is_paid(payment_hash):
            return True
        if not self.settings.coinos_api_token:
            return False
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(
                    f"{self.settings.coinos_base_url.rstrip('/')}/invoice/{payment_hash}",
                    headers={"Authorization": f"Bearer {self.settings.coinos_api_token}"},
                )
            if resp.status_code != 200:
                return False
            data = resp.json()
        except httpx.HTTPError:
            return False
        if int(data.get("received") or 0) >= self.settings.unlock_price_sats:
            self.mark_paid(payment_hash)
            return True
        return False

    def is_paid(self, payment_hash: str) -> bool:
        return payment_hash in self._paid_hashes

    def issue_unlock_token(self, payment_hash: str) -> str:
        mac = hmac.new(
            self.settings.secret_signing_key.encode("utf-8"),
            payment_hash.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"pl340.{payment_hash[:16]}.{mac[:24]}"

    def verify_unlock_token(self, payment_hash: str, token: str) -> bool:
        expected = self.issue_unlock_token(payment_hash)
        return hmac.compare_digest(expected, token)
