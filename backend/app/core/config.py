from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PsicoFinancial API"
    debug: bool = True
    api_prefix: str = "/api/v1"

    secret_key: str = "change-me"
    access_token_expire_minutes: int = 30
    refresh_token_expire_minutes: int = 60 * 24 * 7
    algorithm: str = "HS256"

    database_url: str = "sqlite:///./psicofinancial.db"

    cors_origins: str = "http://localhost:5500,http://127.0.0.1:5500,http://localhost:8000"

    timezone: str = "America/Sao_Paulo"

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = "http://localhost:8000/api/v1/google/oauth/callback"
    google_scopes: str = "https://www.googleapis.com/auth/calendar"

    fernet_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
