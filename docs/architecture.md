# Architecture

The project is a URL shortener built from two small microservices and a static
website. Each part has one job and one reason to change.

## System overview

```mermaid
flowchart LR
    Browser[Browser]
    Pages[Static website<br/>GitHub Pages<br/>docs/]
    Link[Link service<br/>FastAPI :8000]
    Redirect[Redirect service<br/>FastAPI :8001]
    DB[(SQLite<br/>short_links)]

    Browser --> Pages
    Pages -->|POST /api/links| Link
    Browser -->|GET /{code}| Redirect
    Redirect -->|GET /api/links/{code}| Link
    Link --> DB
```

- **Link service** owns link data. It validates URLs, creates short codes and
  aliases, and stores links in SQLite.
- **Redirect service** owns redirection. It resolves a short code through the
  link service, caches the target URL for a short time, and sends a `302`
  response.
- **Website** (`docs/`) is a static page. It works on GitHub Pages with no
  server, and can also connect to the link service.

Each service hides its database or network details behind a port (an abstract
interface). Services never read each other's storage. The redirect service is
the only client of the link service API.

## Service boundaries

| Concern | Owner | Notes |
| --- | --- | --- |
| URL validation | Link service | Only `http` and `https` are allowed. |
| Code generation | Link service | 7 random characters from an unambiguous alphabet. |
| Aliases | Link service | 3 to 32 lowercase letters, digits or hyphens. |
| Link storage | Link service | SQLite table `short_links`. |
| Click redirection | Redirect service | `302 Found`, `Cache-Control: no-store`. |
| Lookup cache | Redirect service | In-memory TTL cache, hits only. |
| User interface | Website | Static HTML, CSS and JavaScript. |

Because only the link service touches the database, the storage engine can
change later without a change to the redirect service.

## Request flows

### Create a short link

1. The website sends `POST /api/links` to the link service.
2. The API layer converts the JSON body to a request model.
3. `LinkService.shorten` normalizes the URL, checks the alias rules, and asks
   the `CodeGenerator` for a code.
4. `LinkService` calls `LinkRepository.add`. A duplicate code raises
   `AliasTakenError`; generated codes are retried up to 5 times.
5. The API returns `201 Created` with the code, target URL, short URL and
   creation time.

### Follow a short link

1. The browser requests `/{code}` from the redirect service.
2. The route checks the code format.
3. `CachedResolver` returns the target URL from memory when it is fresh.
4. On a cache miss it calls `LinkServiceResolver`, which sends
   `GET /api/links/{code}` to the link service.
5. The redirect service sends `302 Found` with the target URL, or `404` when
   the code does not exist.

### Failure behavior

- Invalid URL or alias: `422` with a short message.
- Taken alias: `409` with a short message.
- Missing link: `404`.
- Link service down during redirect: `503` (`LinkLookupError`).
- Misses are not cached, so a new link works on the next request.

## SOLID principles in this code

| Principle | How it shows up |
| --- | --- |
| Single responsibility | Domain rules live in `models.py` and `service.py`. HTTP concerns live in `api/routes.py`. Storage lives in `infrastructure/sqlite_repository.py`. |
| Open/closed | New storage (for example Postgres) or a new code generator is added as a new class. `CachedResolver` adds caching without changing `LinkServiceResolver`. |
| Liskov substitution | `SqliteLinkRepository` and `LinkRepository` can be swapped. `LinkServiceResolver` and `CachedResolver` both satisfy `LinkResolver`. |
| Interface segregation | Ports are small: `LinkRepository`, `CodeGenerator`, `LinkResolver`. |
| Dependency inversion | `LinkService` depends on `LinkRepository` and `CodeGenerator`, not SQLite or `secrets`. `main.py` wires the concrete classes at startup. |

The same ideas apply to the website. `api.js` defines one shortener contract.
`BackendShortener` and `DemoShortener` both implement it, and `app.js` does not
know which one it uses.

## Website modes

- **Self-hosted** (`apiBaseUrl` is set in `docs/config.js`): the page calls your
  link service. Custom aliases are available.
- **Demo** (`apiBaseUrl` is empty): the page calls the free is.gd API. This
  keeps the GitHub Pages site usable without a backend. Custom aliases are
  hidden.

## Data model

`short_links`

| Column | Type | Rule |
| --- | --- | --- |
| `code` | `TEXT` | Primary key. Lowercase letters, digits and hyphens. |
| `target_url` | `TEXT` | Absolute `http` or `https` URL. |
| `created_at` | `TEXT` | ISO 8601 UTC timestamp. |

## Deliberate limits

- Links never expire and cannot be deleted yet. Add a delete use case when the
  product needs it.
- The redirect cache is per process and in memory. Use a shared cache when you
  run more than one redirect instance.
- There is no authentication or rate limiting. Put an API gateway in front of
  the services before you open the write API to the public.
- The SQLite file is local to the link service. Back it up or move to a server
  database for multi-instance deployments.

## File naming

All file names use lowercase letters. Python modules use `snake_case` and web
assets use simple lowercase names such as `index.html` and `api.js`. The root
`README.md` keeps its uppercase name because GitHub shows it on the repository
page.
