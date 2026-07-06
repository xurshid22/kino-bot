import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Bot konfiguratsiyasi .env faylidan o'qiladi."""

    BOT_TOKEN: str = ""
    ADMIN_IDS: str = ""  # Vergul bilan ajratilgan ID'lar: "123,456"
    DB_TYPE: str = "sqlite"  # "sqlite" yoki "postgres"
    DB_PATH: str = "kino_bot.db"
    DB_URL: str = ""
    LOG_CHANNEL_ID: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def admin_ids(self) -> List[int]:
        """Admin ID'lar ro'yxatini qaytaradi."""
        if not self.ADMIN_IDS:
            return []
        return [int(x.strip()) for x in self.ADMIN_IDS.split(",") if x.strip()]

    @property
    def log_channel_id(self) -> int | None:
        return int(self.LOG_CHANNEL_ID) if self.LOG_CHANNEL_ID else None


settings = Settings()
