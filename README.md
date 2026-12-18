# URL-Shortener

A simple URL shortener with a clean website and two small Python services.

**Live website:** <https://anujsaxenadev.github.io/URL-Shortener/>

![Website screenshot](docs/screenshot.png)

## What it does

- Turns a long URL into a short link.
- Shows a copy button and a list of recent links.
- Works on GitHub Pages with no server. In this mode it uses the free is.gd API and does not support custom aliases.
- Runs as two services when you host it yourself: a link service that stores links in SQLite, and a redirect service that sends visitors to the target URL.

## Website

The site is in `docs/` and deploys with GitHub Actions. To connect it to your own services, set the two values in `docs/config.js`. If `apiBaseUrl` is empty, the site runs in demo mode with is.gd.

## Run the services locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Terminal 1: link service
uvicorn services.link_service.main:create_app --factory --host 127.0.0.1 --port 8000

# Terminal 2: redirect service
uvicorn services.redirect_service.main:create_app --factory --host 127.0.0.1 --port 8001
```

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Docs

- [Architecture](docs/architecture.md)
- [API reference](docs/api.md)
- [Deployment](docs/deployment.md)
- [Development guide](docs/development.md)
