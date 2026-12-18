"""Composition root for the link service."""

from contextlib import asynccontextmanager
from typing import AsyncIterator, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.routes import build_router
from .config import Settings
from .domain.code_generator import RandomCodeGenerator
from .domain.service import LinkService
from .infrastructure.sqlite_repository import SqliteLinkRepository


def create_app(settings: Optional[Settings] = None) -> FastAPI:
    """Build the FastAPI app and wire dependencies."""
    resolved = settings or Settings.from_env()
    repository = SqliteLinkRepository(resolved.database_path)
    code_generator = RandomCodeGenerator(resolved.code_length)
    service = LinkService(repository, code_generator, resolved.public_short_base_url)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        repository.close()

    app = FastAPI(title="Link service", version="1.0.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(resolved.cors_origins),
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["*"],
    )
    app.include_router(build_router(service))

    @app.get("/health", tags=["system"], summary="Health check")
    def health() -> dict:
        return {"status": "ok"}

    return app
