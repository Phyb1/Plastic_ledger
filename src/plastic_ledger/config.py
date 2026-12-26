from functools import lru_cache
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    secret_signing_key: str = "change-me-in-production-32-chars-min"
    unlock_price_sats: int = 340
    proof_of_read_passphrase: str = "UNDER-EVERY-RECORD-AN-OLDER-HAND"
    django_shared_secret: str = ""
    manuscript_dir: str = "~/projects/satoshi_soul/01-plastic-ledger/manuscript"
    subscribers_db: str = "~/projects/plastic_ledger/data/subscribers.db"

    coinos_base_url: str = "https://coinos.io/api"
    coinos_api_token: str = ""
    lnbits_base_url: str = ""
    lnbits_api_key: str = ""
    lnbits_webhook_secret: str = "local-dev-webhook-secret"

    nostr_relays: str = "wss://relay.damus.io,wss://nos.lol"
    nostr_private_key_hex: str = ""

    @model_validator(mode="after")
    def _prod_secrets(self):
        if self.app_env == "production" and (
            len(self.secret_signing_key) < 32
            or "change-me" in self.secret_signing_key
            or len(self.lnbits_webhook_secret) < 16
            or self.lnbits_webhook_secret == "local-dev-webhook-secret"
            or len(self.django_shared_secret) < 32):
            raise ValueError("production secrets must be set")
        return self

@lru_cache
def get_settings() -> Settings:
    return Settings()
