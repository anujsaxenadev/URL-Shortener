"""Tests for the redirect service resolver cache."""

import pytest

from services.redirect_service.domain.errors import LinkLookupError
from services.redirect_service.domain.resolver import LinkResolver
from services.redirect_service.infrastructure.cache import CachedResolver


class FakeResolver(LinkResolver):
    def __init__(self, targets=None, error=None):
        self.targets = targets or {}
        self.error = error
        self.calls = []

    def resolve(self, code):
        self.calls.append(code)
        if self.error is not None:
            raise self.error
        return self.targets.get(code)


class FakeClock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


def test_cache_returns_cached_value_until_expiry():
    delegate = FakeResolver({"abc": "https://example.com"})
    clock = FakeClock()
    resolver = CachedResolver(delegate, ttl_seconds=60, clock=clock)
    assert resolver.resolve("abc") == "https://example.com"
    assert resolver.resolve("abc") == "https://example.com"
    assert delegate.calls == ["abc"]
    clock.now += 61
    assert resolver.resolve("abc") == "https://example.com"
    assert delegate.calls == ["abc", "abc"]


def test_cache_does_not_store_misses():
    delegate = FakeResolver({})
    resolver = CachedResolver(delegate, ttl_seconds=60)
    assert resolver.resolve("missing") is None
    assert resolver.resolve("missing") is None
    assert delegate.calls == ["missing", "missing"]


def test_cache_propagates_lookup_errors():
    delegate = FakeResolver(error=LinkLookupError("down"))
    resolver = CachedResolver(delegate, ttl_seconds=60)
    with pytest.raises(LinkLookupError):
        resolver.resolve("abc")


def test_cache_respects_max_entries():
    delegate = FakeResolver({"a": "https://a.example", "b": "https://b.example"})
    resolver = CachedResolver(delegate, ttl_seconds=60, max_entries=1)
    resolver.resolve("a")
    resolver.resolve("b")
    resolver.resolve("a")
    assert delegate.calls == ["a", "b", "a"]
