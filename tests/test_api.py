"""API tests for the link service and the redirect service."""

from fastapi.testclient import TestClient

from services.link_service.config import Settings
from services.link_service.main import create_app as create_link_app
from services.redirect_service.domain.errors import LinkLookupError
from services.redirect_service.domain.resolver import LinkResolver
from services.redirect_service.main import create_app as create_redirect_app


def make_link_client(tmp_path):
    settings = Settings(
        database_path=str(tmp_path / "links.db"),
        public_short_base_url="https://sho.rt",
        cors_origins=("*",),
        code_length=7,
    )
    return TestClient(create_link_app(settings))


def test_link_api_create_fetch_and_errors(tmp_path):
    with make_link_client(tmp_path) as client:
        response = client.post(
            "/api/links", json={"url": "example.com", "alias": "demo-link"}
        )
        assert response.status_code == 201
        payload = response.json()
        assert payload["code"] == "demo-link"
        assert payload["target_url"] == "https://example.com"
        assert payload["short_url"] == "https://sho.rt/demo-link"
        assert payload["created_at"]

        assert client.get("/api/links/demo-link").json()["target_url"] == "https://example.com"
        assert client.get("/health").json() == {"status": "ok"}

        duplicate = client.post(
            "/api/links", json={"url": "https://example.org", "alias": "demo-link"}
        )
        assert duplicate.status_code == 409
        assert client.post("/api/links", json={"url": "not a url"}).status_code == 422
        assert client.get("/api/links/missing").status_code == 404


def test_link_api_generates_code(tmp_path):
    with make_link_client(tmp_path) as client:
        payload = client.post("/api/links", json={"url": "https://example.com"}).json()
        assert len(payload["code"]) == 7
        assert payload["short_url"] == "https://sho.rt/" + payload["code"]


def test_redirect_api_redirects_and_handles_missing():
    class StubResolver(LinkResolver):
        def resolve(self, code):
            return "https://example.com" if code == "demo" else None

    app = create_redirect_app(resolver=StubResolver())
    with TestClient(app) as client:
        response = client.get("/demo", follow_redirects=False)
        assert response.status_code == 302
        assert response.headers["location"] == "https://example.com"
        assert response.headers["cache-control"] == "no-store"
        assert client.get("/missing", follow_redirects=False).status_code == 404
        assert client.get("/INVALID_CODE", follow_redirects=False).status_code == 404
        assert client.get("/health").json() == {"status": "ok"}


def test_redirect_api_returns_503_when_lookup_fails():
    class BrokenResolver(LinkResolver):
        def resolve(self, code):
            raise LinkLookupError("The link service is unavailable.")

    app = create_redirect_app(resolver=BrokenResolver())
    with TestClient(app) as client:
        response = client.get("/demo", follow_redirects=False)
        assert response.status_code == 503
