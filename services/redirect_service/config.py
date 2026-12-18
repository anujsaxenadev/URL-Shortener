"""Configuration for the redirect service, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class RedirectSettings:
    link_service_base_url: str = "http://127.0.0.1:8000"
    cache_ttl_seconds: int = 300
    request_timeout_seconds: float = 2.0

    @classmethod
    def from_env(cls) -> "RedirectSettings":
        return cls(
            link_service_base_url=os.getenv(
                "LINK_SERVICE_URL", "http://127.0.0.1:8000"
            ).rstrip("/"),
            cache_ttl_seconds=int(os.getenv("CACHE_TTL_SECONDS", "300")),
            request_timeout_seconds=float(os.getenv("REQUEST_TIMEOUT_SECONDS", "2")),
        )
