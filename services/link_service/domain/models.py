"""Domain entities and pure validation rules."""

from dataclasses import dataclass
from urllib.parse import urlparse

from .errors import InvalidUrlError

MAX_URL_LENGTH = 2048
ALLOWED_SCHEMES = ("http", "https")


@dataclass(frozen=True)
class ShortLink:
    """A short code mapped to a target URL."""

    code: str
    target_url: str
    created_at: str


def normalize_url(raw_url: str) -> str:
    """Return a safe absolute HTTP(S) URL. Add https:// when the scheme is missing."""
    candidate = (raw_url or "").strip()
    if not candidate:
        raise InvalidUrlError("Enter a URL to shorten.")
    if len(candidate) > MAX_URL_LENGTH:
        raise InvalidUrlError("The URL is too long (maximum 2048 characters).")
    if any(character.isspace() for character in candidate):
        raise InvalidUrlError("The URL must not contain spaces.")
    if "://" not in candidate:
        candidate = "https://" + candidate
    try:
        parsed = urlparse(candidate)
        hostname = parsed.hostname
        _ = parsed.port  # Raises ValueError when the port is not valid.
    except ValueError as exc:
        raise InvalidUrlError("The URL is not valid.") from exc
    if parsed.scheme.lower() not in ALLOWED_SCHEMES:
        raise InvalidUrlError("Only http:// and https:// URLs are supported.")
    if not hostname:
        raise InvalidUrlError("The URL must include a host name.")
    return candidate
