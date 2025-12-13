from __future__ import annotations
import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


APP_ENV = os.getenv("APP_ENV", "dev")
BASE_DIR = Path(__file__).resolve().parents[2]  # پروژه
ENV_FILE = BASE_DIR / f".env.{APP_ENV}"


class Settings(BaseSettings):
    # App
    APP_ENV: str = APP_ENV

    # RabbitMQ
    RABBITMQ_HOST:str
    RABBITMQ_PORT:int
    RABBITMQ_USER:str
    RABBITMQ_PASSWORD:str

    @property
    def RABBITMQ_URL(self) -> str:
        return (
            f"amqp://{self.RABBITMQ_USER}:{self.RABBITMQ_PASSWORD}@{self.RABBITMQ_HOST}:{self.RABBITMQ_PORT}"
            )

    WELCOME_EMAIL_QUEUE: str = "email.send"

    # SMTP
    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_USE_TLS: bool = False
    SMTP_STARTTLS: bool = True
    SMTP_TIMEOUT: float = 10.0

    EMAIL_FROM: str
    EMAIL_FROM_NAME: str | None = None

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE)
    )


settings = Settings()
