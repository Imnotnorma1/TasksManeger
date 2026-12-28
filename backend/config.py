# Внешние зависимости
from typing import Any
import os
import logging
from pydantic import Field, SecretStr, PrivateAttr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL
# Внутренние модули
from backend.logger import setup_logger


class CoreSettings(BaseSettings):
    model_config = SettingsConfigDict(
        extra="ignore",
        hide_input_in_errors=True,
    )

    postgres_host: str = Field(alias="POSTGRES_HOST", default="db")
    postgres_port: int = Field(alias="POSTGRES_PORT", default=5432)
    postgres_db: str = Field(alias="POSTGRES_DB")
    postgres_user: str = Field(alias="POSTGRES_USER")
    postgres_password: SecretStr = Field(alias="POSTGRES_PASSWORD")

    app_version: str = Field(alias="APP_VERSION", default="1.0.0")

    _logger: logging.Logger = PrivateAttr()

    def model_post_init(self, __context: Any) -> None:
        # Настройка логгера
        logger = setup_logger(
            level=os.getenv("LOG_LEVEL", "INFO")
        )

        # Используем object.__setattr__ для PrivateAttr
        object.__setattr__(self, "_logger", logger)

        self._logger.info("Configuration and Cipher initialized")

    @property
    def logger(self) -> logging.Logger:
        return self._logger

    @property
    def DATABASE_URL(self) -> URL:
        """Корректно обрабатываем специальные символы в пароле."""
        return URL.create(
            "postgresql+asyncpg",
            username=self.postgres_user,
            password=self.postgres_password.get_secret_value(),
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db
        )


cfg = CoreSettings()