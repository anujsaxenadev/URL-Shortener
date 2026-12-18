"""Unit tests for the link service domain layer."""

import pytest

from services.link_service.domain.code_generator import CodeGenerator
from services.link_service.domain.errors import (
    AliasTakenError,
    CodeGenerationError,
    InvalidAliasError,
    InvalidUrlError,
    LinkNotFoundError,
)
from services.link_service.domain.models import ShortLink, normalize_url
from services.link_service.domain.repository import LinkRepository
from services.link_service.domain.service import LinkService


class InMemoryLinkRepository(LinkRepository):
    def __init__(self):
        self.links = {}

    def add(self, link):
        if link.code in self.links:
            raise AliasTakenError("That code is already in use.")
        self.links[link.code] = link

    def get(self, code):
        return self.links.get(code)

    def exists(self, code):
        return code in self.links

    def close(self):
        pass


class SequenceCodeGenerator(CodeGenerator):
    def __init__(self, codes):
        self._codes = iter(codes)

    def generate(self):
        return next(self._codes)


def make_service(codes=("abc1234",), short_base_url="https://sho.rt"):
    repository = InMemoryLinkRepository()
    service = LinkService(repository, SequenceCodeGenerator(codes), short_base_url)
    return service, repository


def test_shorten_creates_link_with_generated_code():
    service, _ = make_service()
    link = service.shorten("example.com/path")
    assert link.code == "abc1234"
    assert link.target_url == "https://example.com/path"
    assert service.short_url(link) == "https://sho.rt/abc1234"
    assert service.get("abc1234") == link


@pytest.mark.parametrize(
    "raw_url",
    ["", "   ", "https://example.com/a b", "ftp://example.com/file", "https://"],
)
def test_shorten_rejects_invalid_urls(raw_url):
    service, _ = make_service()
    with pytest.raises(InvalidUrlError):
        service.shorten(raw_url)


def test_normalize_url_keeps_existing_url():
    assert normalize_url(" https://example.com/a?b=1 ") == "https://example.com/a?b=1"


def test_shorten_accepts_custom_alias():
    service, _ = make_service(codes=("unused1",))
    link = service.shorten("https://example.com", alias="  My-Link ")
    assert link.code == "my-link"


@pytest.mark.parametrize("alias", ["api", "no spaces", "ab", "-leading", "UPPER!"])
def test_shorten_rejects_bad_or_reserved_alias(alias):
    service, _ = make_service()
    with pytest.raises(InvalidAliasError):
        service.shorten("https://example.com", alias=alias)


def test_shorten_rejects_taken_alias():
    service, _ = make_service(codes=("abc1234", "def5678"))
    service.shorten("https://example.com", alias="taken")
    with pytest.raises(AliasTakenError):
        service.shorten("https://example.org", alias="taken")


def test_shorten_retries_on_generated_code_collision():
    service, _ = make_service(codes=("abc1234", "abc1234", "def5678"))
    assert service.shorten("https://example.com").code == "abc1234"
    assert service.shorten("https://example.org").code == "def5678"


def test_shorten_fails_when_code_attempts_are_exhausted():
    service, _ = make_service(codes=("abc1234",) * 6)
    service.shorten("https://example.com")
    with pytest.raises(CodeGenerationError):
        service.shorten("https://example.org")


def test_get_missing_link_raises():
    service, _ = make_service()
    with pytest.raises(LinkNotFoundError):
        service.get("missing")


def test_repository_stores_short_link():
    repository = InMemoryLinkRepository()
    link = ShortLink(code="abc", target_url="https://example.com", created_at="now")
    repository.add(link)
    assert repository.exists("abc")
    assert repository.get("abc") == link
