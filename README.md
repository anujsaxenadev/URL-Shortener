# URL-Shortener

A clean, minimal URL shortener. It has a static website for GitHub Pages and
two small Python microservices for self-hosted short links and redirects.

**Live website:** <https://anujsaxenadev.github.io/URL-Shortener/>

## Features

- Shorten any `http` or `https` URL in one step.
- Optional custom alias in self-hosted mode.
- Two independent services: link service and redirect service.
- Clean architecture with SOLID boundaries and small interfaces.
- Responsive, minimal website with light and dark themes.
- Works on GitHub Pages in demo mode with no server.
- Tests for domain rules, storage, cache and HTTP APIs.

## Architecture

```text
Browser ──> Static website (docs/, GitHub Pages)
              │ POST /api/links
              ▼
          Link service (:8000) ──> SQLite

Browser ──> Redirect service (:8001) ──GET /api/links/{code}──> Link service
```

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Terminal 1: link service
uvicorn services.link_service.main:create_app --factory --host 127.0.0.1 --port 8000

# Terminal 2: redirect service
uvicorn services.redirect_service.main:create_app --factory --host 127.0.0.1 --port 8001
```

Set the values from `.env.example` in your shell to change defaults.

## Website

The GitHub Pages site is in `docs/` and deploys through
`.github/workflows/pages.yml`. By default it runs in demo mode and uses the
free is.gd API. To connect it to your own services, edit `docs/config.js`.

## Documentation

- [Architecture](docs/architecture.md)
- [API reference](docs/api.md)
- [Deployment](docs/deployment.md)
- [Development guide](docs/development.md)

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```
