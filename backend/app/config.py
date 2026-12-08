from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./shoplite.db"
    secret_key: str = "change-me-in-production"
    access_token_expire_minutes: int = 60
    reset_token_expire_minutes: int = 30
    cors_origins: list[str] = ["http://localhost:5173"]
    frontend_url: str = "http://localhost:5173"  # used in email links and Stripe redirects

    # Email (SMTP). If smtp_host is empty, emails are only written to the log.
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "ShopLite <no-reply@shoplite.dev>"

    # Stripe (test mode keys: sk_test_..., whsec_...)
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""

    # Observability
    log_level: str = "INFO"
    sentry_dsn: str = ""

    @field_validator("database_url")
    @classmethod
    def _use_psycopg(cls, v: str) -> str:
        # Hosting providers (Render, Railway, Heroku) give postgres:// or postgresql:// URLs.
        for prefix in ("postgres://", "postgresql://"):
            if v.startswith(prefix):
                return "postgresql+psycopg://" + v[len(prefix):]
        return v


settings = Settings()
