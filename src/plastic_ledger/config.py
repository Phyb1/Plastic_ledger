from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    secret_signing_key: str = "change-me-in-production-32-chars-min"
    unlock_price_sats: int = 340
    proof_of_read_passphrase: str = "UNDER-EVERY-RECORD-AN-OLDER-HAND"

    lnbits_base_url: str = ""
    lnbits_api_key: str = ""
    lnbits_webhook_secret: str = "local-dev-webhook-secret"

    nostr_relays: str = "wss://relay.damus.io,wss://nos.lol"
    nostr_private_key_hex: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
