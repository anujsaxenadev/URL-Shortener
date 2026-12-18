"""Caching decorator for link resolvers."""

import threading
import time
from typing import Callable, Dict, Optional, Tuple

from ..domain.resolver import LinkResolver


class CachedResolver(LinkResolver):
    """Caches successful lookups for a short time. Misses are never cached."""

    def __init__(
        self,
        delegate: LinkResolver,
        ttl_seconds: int,
        clock: Callable[[], float] = time.monotonic,
        max_entries: int = 1024,
    ) -> None:
        self._delegate = delegate
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._max_entries = max_entries
        self._lock = threading.Lock()
        self._entries: Dict[str, Tuple[str, float]] = {}

    def resolve(self, code: str) -> Optional[str]:
        now = self._clock()
        with self._lock:
            cached = self._entries.get(code)
            if cached is not None and cached[1] > now:
                return cached[0]
        target_url = self._delegate.resolve(code)
        if target_url is not None:
            with self._lock:
                if len(self._entries) >= self._max_entries:
                    self._entries.clear()
                self._entries[code] = (target_url, self._clock() + self._ttl_seconds)
        return target_url
