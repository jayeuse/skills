from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "my-service"
    database_url: str
    debug: bool = False

    # Sign-in. Set PUBLIC_ORIGIN (https://app.example.com) in production.
    public_origin: str | None = None
    cookie_secure: bool = True
    session_idle_minutes: int = 60
    session_absolute_hours: int = 12
    password_min_length: int = 15


settings = Settings()
