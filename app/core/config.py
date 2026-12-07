from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "PeriphStore API"
    secret_key: str = "change-me-to-32-chars-minimum-secret"
    algorithm: str = "HS256"
    access_token_minutes: int = 60 * 24
    database_url: str = "sqlite:///./periph.db"
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: str = "http://localhost:8000,http://localhost:3000"
    celery_eager: bool = True
    admin_email: str = "admin@periph.local"
    admin_password: str = "admin1234"

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    class Config:
        env_file = ".env"


settings = Settings()
