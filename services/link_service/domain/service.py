"""Use cases for creating and reading short links."""

import re
from datetime import datetime, timezone
from typing import Optional

from .code_generator import CodeGenerator
from .errors import (
    AliasTakenError,
    CodeGenerationError,
    InvalidAliasError,
    LinkNotFoundError,
)
from .models import ShortLink, normalize_url
from .repository import LinkRepository

ALIAS_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{2,31}$")
RESERVED_CODES = frozenset(
    {"api", "health", "docs", "static", "admin", "login", "favicon.ico"}
)
MAX_GENERATION_ATTEMPTS = 5


class LinkService:
    """Application service. Depends only on ports, not on infrastructure."""

    def __init__(
        self,
        repository: LinkRepository,
        code_generator: CodeGenerator,
        public_short_base_url: str,
        max_generation_attempts: int = MAX_GENERATION_ATTEMPTS,
    ) -> None:
        self._repository = repository
        self._code_generator = code_generator
        self._public_short_base_url = public_short_base_url.rstrip("/")
        self._max_generation_attempts = max_generation_attempts

    def shorten(self, raw_url: str, alias: Optional[str] = None) -> ShortLink:
        """Create a new short link for a target URL."""
        target_url = normalize_url(raw_url)
        requested_alias = (alias or "").strip().lower()
        if requested_alias:
            return self._create_with_alias(target_url, requested_alias)
        return self._create_with_generated_code(target_url)

    def get(self, code: str) -> ShortLink:
        """Return a link by code, or raise LinkNotFoundError."""
        link = self._repository.get(code)
        if link is None:
            raise LinkNotFoundError("Short link not found.")
        return link

    def short_url(self, link: ShortLink) -> str:
        """Return the public short URL for a link."""
        return "{}/{}".format(self._public_short_base_url, link.code)

    def _create_with_alias(self, target_url: str, alias: str) -> ShortLink:
        if alias in RESERVED_CODES or not ALIAS_PATTERN.match(alias):
            raise InvalidAliasError(
                "The alias must be 3 to 32 characters: lowercase letters, digits or hyphens."
            )
        link = self._new_link(alias, target_url)
        try:
            self._repository.add(link)
        except AliasTakenError as exc:
            raise AliasTakenError("That alias is already taken.") from exc
        return link

    def _create_with_generated_code(self, target_url: str) -> ShortLink:
        for _ in range(self._max_generation_attempts):
            link = self._new_link(self._code_generator.generate(), target_url)
            try:
                self._repository.add(link)
            except AliasTakenError:
                continue
            return link
        raise CodeGenerationError(
            "Could not allocate a unique short code. Try again."
        )

    @staticmethod
    def _new_link(code: str, target_url: str) -> ShortLink:
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        return ShortLink(code=code, target_url=target_url, created_at=created_at)
