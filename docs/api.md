# API reference

Two services expose HTTP APIs. Both use JSON and return `{"detail": "..."}` for
errors.

## Link service

Base URL in local development: `http://127.0.0.1:8000`

### Create a short link

`POST /api/links`

Request body:

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| `url` | string | yes | Absolute `http` or `https` URL, maximum 2048 characters. A missing scheme gets `https://`. |
| `alias` | string | no | 3 to 32 lowercase letters, digits or hyphens. Cannot be a reserved word. |

```bash
curl -X POST http://127.0.0.1:8000/api/links \
  -H "Content-Type: application/json" \
  -d '{"url": "example.com/docs", "alias": "my-link"}'
```

`201 Created`

```json
{
  "code": "my-link",
  "target_url": "https://example.com/docs",
  "short_url": "http://127.0.0.1:8001/my-link",
  "created_at": "2026-12-18T12:00:00+00:00"
}
```

Error responses:

| Status | Reason |
| --- | --- |
| `409` | The alias is already taken. |
| `422` | The URL or alias is not valid. |
| `503` | No unique code could be generated. Try again. |

### Get a short link

`GET /api/links/{code}`

```bash
curl http://127.0.0.1:8000/api/links/my-link
```

`200 OK` with the same body as the create response, or `404 Not Found` when the
code does not exist.

### Health

`GET /health` returns `{"status": "ok"}`.

## Redirect service

Base URL in local development: `http://127.0.0.1:8001`

### Follow a short link

`GET /{code}`

```bash
curl -i http://127.0.0.1:8001/my-link
```

- `302 Found` with `Location` set to the target URL and
  `Cache-Control: no-store`.
- `404 Not Found` when the code is unknown or has an invalid format.
- `503 Service Unavailable` when the link service cannot be reached.

### Health

`GET /health` returns `{"status": "ok"}`.

## Configuration

### Link service

| Variable | Default | Purpose |
| --- | --- | --- |
| `LINK_DB_PATH` | `data/links.db` | SQLite database file. |
| `PUBLIC_SHORT_BASE_URL` | `http://127.0.0.1:8001` | Base URL used in `short_url`. |
| `CORS_ORIGINS` | `*` | Comma-separated list of allowed website origins. |
| `CODE_LENGTH` | `7` | Length of generated codes. Minimum 3. |

### Redirect service

| Variable | Default | Purpose |
| --- | --- | --- |
| `LINK_SERVICE_URL` | `http://127.0.0.1:8000` | Base URL of the link service. |
| `CACHE_TTL_SECONDS` | `300` | Time a resolved link stays in memory. |
| `REQUEST_TIMEOUT_SECONDS` | `2` | Timeout for link service calls. |

Interactive docs are available at `/docs` on each service when it runs. The
OpenAPI JSON is at `/openapi.json`.
