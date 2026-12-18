"""Request and response models for the link service HTTP API."""

from typing import Optional

from pydantic import BaseModel, Field


class CreateLinkRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048)
    alias: Optional[str] = Field(default=None, max_length=64)


class LinkResponse(BaseModel):
    code: str
    target_url: str
    short_url: str
    created_at: str


class ErrorResponse(BaseModel):
    detail: str
