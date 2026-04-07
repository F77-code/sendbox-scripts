from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

from pydantic import Field, PostgresDsn, RedisDsn, SecretStr, field_validator


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- app ---
    APP_NAME: str = "MyAPI"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    LOG_LEVEL: str = Field("INFO", pattern="^(DEBUG|INFO|WARNING|ERROR|CRITICAL)$")

    # --- server ---
    HOST: str = "0.0.0.0"
    PORT: int = Field(8000, ge=1, le=65535)

    # --- database ---
    DATABASE_URL: PostgresDsn = "postgresql+asyncpg://user:pass@localhost:5432/mydb"

    # --- redis ---
    REDIS_URL: RedisDsn = "redis://localhost:6379/0"

    # --- auth ---
    SECRET_KEY: SecretStr = "change-me-in-production"
    ACCESS_TOKEN_TTL: int = 3600  # seconds

    # --- external services ---
    OPENAI_API_KEY: SecretStr | None = None
    SENTRY_DSN: str | None = None

    # --- validator: LOG_LEVEL uppercase ---
    @field_validator("LOG_LEVEL")
    @classmethod
    def upper_log(cls, v: str) -> str:
        return v.upper()

    @property
    def is_production(self) -> bool:
        return not self.DEBUG


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

print("=== App Settings ===")
print(f"  App:      {settings.APP_NAME} v{settings.APP_VERSION}")
print(f"  Debug:    {settings.DEBUG}")
print(f"  Log:      {settings.LOG_LEVEL}")
print(f"  Host:     {settings.HOST}:{settings.PORT}")
print(f"  DB:       {settings.DATABASE_URL}")
print(f"  Redis:    {settings.REDIS_URL}")
print(f"  Prod:     {settings.is_production}")
if settings.OPENAI_API_KEY:
    print(f"  OpenAI:   {settings.OPENAI_API_KEY.get_secret_value()[:5]}***")

# --- в FastAPI используется так: ---
# from fastapi import Depends
# from pydantic_settings import ...
#
# async def get_db(s: Settings = Depends(get_settings)):
#     ...
