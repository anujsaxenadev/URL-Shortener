"""HTTP routes for the link service. Translates HTTP to use cases."""

from fastapi import APIRouter, HTTPException, status

from ..domain.errors import (
    AliasTakenError,
    CodeGenerationError,
    InvalidAliasError,
    InvalidUrlError,
    LinkNotFoundError,
)
from ..domain.models import ShortLink
from ..domain.service import LinkService
from .schemas import CreateLinkRequest, ErrorResponse, LinkResponse


def build_router(service: LinkService) -> APIRouter:
    router = APIRouter(prefix="/api", tags=["links"])

    def to_response(link: ShortLink) -> LinkResponse:
        return LinkResponse(
            code=link.code,
            target_url=link.target_url,
            short_url=service.short_url(link),
            created_at=link.created_at,
        )

    @router.post(
        "/links",
        response_model=LinkResponse,
        status_code=status.HTTP_201_CREATED,
        responses={409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}},
        summary="Create a short link",
    )
    def create_link(payload: CreateLinkRequest) -> LinkResponse:
        try:
            link = service.shorten(payload.url, payload.alias)
        except (InvalidUrlError, InvalidAliasError) as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
            ) from exc
        except AliasTakenError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail=str(exc)
            ) from exc
        except CodeGenerationError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)
            ) from exc
        return to_response(link)

    @router.get(
        "/links/{code}",
        response_model=LinkResponse,
        responses={404: {"model": ErrorResponse}},
        summary="Get a short link",
    )
    def get_link(code: str) -> LinkResponse:
        try:
            link = service.get(code)
        except LinkNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
            ) from exc
        return to_response(link)

    return router
