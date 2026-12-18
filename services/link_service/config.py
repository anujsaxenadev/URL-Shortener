"""Configuration for the link service, read from environment variables."""

import os
from dataclasses import dataclass
from typing import Tuple


@dataclass(frozen=True)
class Settings:
    database_path: str = "data/links.db"
    public_short_base_url: str = "http://127.0.0.1:8001"
    cors_origins: Tuple[str, ...] = ("*",)
    code_length: int = 7

    @classmethod
    def from_env(cls) -> "Settings":
        origins = os.getenv("CORS_ORIGINS", "*")
        return cls(
            database_path=os.getenv("LINK_DB_PATH", "data/links.db"),
            public_short_base_url=os.getenv(
                "PUBLIC_SHORT_BASE_URL", "http://127.0.0.1:8001"
            ).rstrip("/"),
            cors_origins=tuple(
                origin.strip() for origin in origins.split(",") if origin.strip()
            ),
            code_length=int(os.getenv("CODE_LENGTH", "7")),
        )
