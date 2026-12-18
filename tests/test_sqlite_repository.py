"""Tests for the SQLite repository adapter."""

import pytest

from services.link_service.domain.errors import AliasTakenError
from services.link_service.domain.models import ShortLink
from services.link_service.infrastructure.sqlite_repository import SqliteLinkRepository


def test_add_get_and_duplicate(tmp_path):
    repository = SqliteLinkRepository(str(tmp_path / "links.db"))
    link = ShortLink(
        code="abc1234",
        target_url="https://example.com",
        created_at="2026-01-01T00:00:00+00:00",
    )
    repository.add(link)
    assert repository.get("abc1234") == link
    assert repository.exists("abc1234")
    assert repository.get("missing") is None
    with pytest.raises(AliasTakenError):
        repository.add(link)
    repository.close()


def test_data_persists_between_connections(tmp_path):
    database_path = str(tmp_path / "links.db")
    first = SqliteLinkRepository(database_path)
    first.add(
        ShortLink(
            code="persist",
            target_url="https://example.com/persist",
            created_at="2026-01-01T00:00:00+00:00",
        )
    )
    first.close()

    second = SqliteLinkRepository(database_path)
    assert second.get("persist").target_url == "https://example.com/persist"
    second.close()
