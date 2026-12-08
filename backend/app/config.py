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

    # Google Sign-In: OAuth client id (Web application) from Google Cloud Console
    google_client_id: str = ""

    # Public URL of this API (VNPay redirects the browser back here after payment)
    api_url: str = "http://localhost:8000"

    # Bank transfer via VietQR (https://vietqr.io) + SePay webhook (https://sepay.vn) for auto-confirmation
    bank_id: str = ""            # bank BIN or short name, e.g. "MB", "VCB", "970422"
    bank_account_no: str = ""
    bank_account_name: str = ""
    sepay_api_key: str = ""      # SePay sends header "Authorization: Apikey <key>"

    # VNPay (sandbox: https://sandbox.vnpayment.vn/devreg/)
    vnpay_tmn_code: str = ""
    vnpay_hash_secret: str = ""
    vnpay_url: str = "https://sandbox.vnpayment.vn/paymentv2/vpcpay.html"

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
