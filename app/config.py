from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://apikey:apikey_secret@localhost:5432/apikey_db"
    secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
    api_key_prefix: str = "sk_live_"

    # Rate limits (requests per day)
    rate_limit_free: int = 100
    rate_limit_premium: int = 1000

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
