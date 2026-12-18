"""HTTP adapter that asks the link service for a target URL."""

import http.client
import json
from typing import Optional
from urllib import error, parse, request

from ..domain.errors import LinkLookupError
from ..domain.resolver import LinkResolver


class LinkServiceResolver(LinkResolver):
    """Resolves codes by calling GET /api/links/{code} on the link service."""

    def __init__(self, base_url: str, timeout_seconds: float) -> None:
        self._base_url = base_url.rstrip("/")
        self._timeout_seconds = timeout_seconds

    def resolve(self, code: str) -> Optional[str]:
        encoded_code = parse.quote(code, safe="")
        url = "{}/api/links/{}".format(self._base_url, encoded_code)
        http_request = request.Request(url, headers={"Accept": "application/json"})
        try:
            with request.urlopen(http_request, timeout=self._timeout_seconds) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except error.HTTPError as exc:
            if exc.code == 404:
                return None
            raise LinkLookupError(
                "The link service returned HTTP {}.".format(exc.code)
            ) from exc
        except (
            error.URLError,
            http.client.HTTPException,
            TimeoutError,
            ValueError,
            OSError,
        ) as exc:
            raise LinkLookupError("The link service is unavailable.") from exc
        target_url = payload.get("target_url") if isinstance(payload, dict) else None
        if not isinstance(target_url, str):
            raise LinkLookupError("The link service returned an invalid response.")
        return target_url
