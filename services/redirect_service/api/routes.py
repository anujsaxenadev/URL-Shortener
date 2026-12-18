"""HTTP routes for the redirect service."""

import re

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import RedirectResponse

from ..domain.errors import LinkLookupError
from ..domain.resolver import LinkResolver

CODE_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,31}$")


def build_router(resolver: LinkResolver) -> APIRouter:
    router = APIRouter()

    @router.get(
        "/{code}",
        summary="Redirect to the target URL",
        response_class=RedirectResponse,
        status_code=status.HTTP_302_FOUND,
    )
    def redirect(code: str) -> RedirectResponse:
        if not CODE_PATTERN.match(code):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Short link not found.",
            )
        try:
            target_url = resolver.resolve(code)
        except LinkLookupError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
            ) from exc
        if target_url is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Short link not found.",
            )
        return RedirectResponse(
            url=target_url,
            status_code=status.HTTP_302_FOUND,
            headers={"Cache-Control": "no-store"},
        )

    return router
