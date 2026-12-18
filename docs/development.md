# Development guide

## Prerequisites

- Python 3.9 or newer
- A modern browser
- Git

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Run the services

Start the link service:

```bash
uvicorn services.link_service.main:create_app --factory --host 127.0.0.1 --port 8000 --reload
```

Start the redirect service in a second terminal:

```bash
uvicorn services.redirect_service.main:create_app --factory --host 127.0.0.1 --port 8001 --reload
```

## Run the website locally

The website reads `docs/config.js`. For local development, set:

```js
window.SHORTENER_CONFIG = {
  apiBaseUrl: "http://127.0.0.1:8000",
  shortBaseUrl: "http://127.0.0.1:8001",
};
```

Then serve the folder:

```bash
python3 -m http.server 8080 --directory docs
```

Open <http://127.0.0.1:8080>. To try demo mode, set `apiBaseUrl` back to `""`.

Remember to keep `docs/config.js` with empty values when you push, unless the
live website should use your backend.

## Run the tests

```bash
python -m pytest
```

The tests cover domain rules, the SQLite adapter, the resolver cache, and both
HTTP services.

## Project layout

```text
.
├── .github/workflows/pages.yml      # GitHub Pages deployment
├── docs/                            # Website and documentation
│   ├── index.html
│   ├── styles.css
│   ├── config.js
│   ├── api.js
│   ├── app.js
│   ├── architecture.md
│   ├── api.md
│   ├── deployment.md
│   └── development.md
├── services/
│   ├── link_service/
│   │   ├── main.py                  # Composition root
│   │   ├── config.py
│   │   ├── domain/                  # Entities, ports, use cases
│   │   ├── infrastructure/          # SQLite adapter
│   │   └── api/                     # FastAPI routes and schemas
│   └── redirect_service/
│       ├── main.py                  # Composition root
│       ├── config.py
│       ├── domain/                  # Resolver port and errors
│       ├── infrastructure/          # HTTP client and TTL cache
│       └── api/                     # Redirect route
├── tests/
├── requirements.txt
├── requirements-dev.txt
└── .env.example
```

## Conventions

- Keep files lowercase. Python modules use `snake_case`.
- Domain code must not import FastAPI or SQLite.
- Add a new port implementation in `infrastructure/` and wire it in `main.py`.
- Keep services independent. The redirect service talks to the link service
  only through its HTTP API.
- Use small, focused tests for changed logic.

## Common changes

### Use another database

1. Create a class in `services/link_service/infrastructure/` that implements
   `LinkRepository`.
2. Pass it to `LinkService` in `services/link_service/main.py`.

No domain or API code needs to change.

### Change the code format

1. Add a class that implements `CodeGenerator` in
   `services/link_service/domain/code_generator.py`.
2. Pass it to `LinkService` in `services/link_service/main.py`.

### Change the redirect cache

Edit `services/redirect_service/infrastructure/cache.py` or replace
`CachedResolver` in `services/redirect_service/main.py`. Any class that
implements `LinkResolver` works.
