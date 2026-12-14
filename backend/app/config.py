from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    frontend_origin: str = "http://localhost:3000"
    database_url: str = "postgresql+psycopg://edai:change-me@localhost:5432/edai"
    jwt_secret: str = "development-only-change-this-secret-to-a-long-random-value"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 30

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def validate_production_secrets(self):
        if self.app_env == "production":
            if len(self.jwt_secret) < 32 or self.jwt_secret.startswith("development-only"):
                raise ValueError("JWT_SECRET must be a unique random secret of at least 32 characters in production.")
        return self


settings = Settings()
