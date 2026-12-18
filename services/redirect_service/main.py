"""Composition root for the redirect service."""

from typing import Optional

from fastapi import FastAPI

from .api.routes import build_router
from .config import RedirectSettings
from .domain.resolver import LinkResolver
from .infrastructure.cache import CachedResolver
from .infrastructure.link_client import LinkServiceResolver


def create_app(
    settings: Optional[RedirectSettings] = None,
    resolver: Optional[LinkResolver] = None,
) -> FastAPI:
    """Build the FastAPI app and wire dependencies."""
    resolved = settings or RedirectSettings.from_env()
    link_resolver = resolver
    if link_resolver is None:
        link_resolver = CachedResolver(
            LinkServiceResolver(
                resolved.link_service_base_url, resolved.request_timeout_seconds
            ),
            resolved.cache_ttl_seconds,
        )

    app = FastAPI(title="Redirect service", version="1.0.0")

    @app.get("/health", tags=["system"], summary="Health check")
    def health() -> dict:
        return {"status": "ok"}

    # Keep the catch-all code route last so /health is not read as a code.
    app.include_router(build_router(link_resolver))

    return app
