# Deployment

## Website on GitHub Pages

The website is the `docs/` folder. The workflow in
`.github/workflows/pages.yml` uploads that folder to GitHub Pages on every push
to `master` that changes `docs/`.

Live URL: <https://anujsaxenadev.github.io/URL-Shortener/>

To enable it the first time:

1. Push the repository to GitHub.
2. Open the repository **Settings → Pages**.
3. Under **Build and deployment**, set **Source** to **GitHub Actions**.
4. Run the **Deploy website** workflow from the **Actions** tab, or push a
   change to `docs/`.

The workflow asks GitHub to enable Pages automatically. If the token cannot do
that, set the source by hand as shown above.

### Demo mode (default)

`docs/config.js` ships with an empty `apiBaseUrl`. The page then shortens links
through the free is.gd API in the browser. No server is needed, so the website
works on GitHub Pages as soon as it deploys.

### Connect the website to your own services

Run the two services on a host with a public address, then edit
`docs/config.js`:

```js
window.SHORTENER_CONFIG = {
  apiBaseUrl: "https://links.example.com",
  shortBaseUrl: "https://links.example.com",
};
```

- `apiBaseUrl` is the link service address.
- `shortBaseUrl` is the address of the redirect service.
- Add your website origin to `CORS_ORIGINS` on the link service, for example
  `CORS_ORIGINS=https://anujsaxenadev.github.io`.

With both values set, the website shows the custom alias field.

## Running the backend

Install the runtime dependencies and start each service:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

uvicorn services.link_service.main:create_app --factory --host 127.0.0.1 --port 8000
uvicorn services.redirect_service.main:create_app --factory --host 127.0.0.1 --port 8001
```

Set the environment variables from `.env.example` before you start the
services. For production, set at least:

```bash
export LINK_DB_PATH=/var/lib/shortener/links.db
export PUBLIC_SHORT_BASE_URL=https://links.example.com
export CORS_ORIGINS=https://anujsaxenadev.github.io
export LINK_SERVICE_URL=http://127.0.0.1:8000
```

## One public domain with a reverse proxy

Use a reverse proxy to put both services behind one domain:

- `https://links.example.com/api/*` and `/health` go to the link service.
- `https://links.example.com/{code}` goes to the redirect service.
- `https://links.example.com/docs` and `/openapi.json` can be closed in
  production if you do not want to publish the API docs.

Example Caddyfile:

```caddyfile
links.example.com {
    handle /api/* {
        reverse_proxy 127.0.0.1:8000
    }
    handle /health {
        reverse_proxy 127.0.0.1:8000
    }
    handle {
        reverse_proxy 127.0.0.1:8001
    }
}
```

With this setup, set `PUBLIC_SHORT_BASE_URL=https://links.example.com` and
`apiBaseUrl: "https://links.example.com"` in `docs/config.js`.

## Hosting notes

- The backend needs a host that keeps a Python process running and stores the
  SQLite file on a persistent disk. Serverless hosts with read-only or
  temporary disks will lose links.
- The redirect service is stateless. You can run more than one copy behind a
  load balancer. The cache is per copy, which is safe because links never
  change.
- GitHub Pages only serves static files. It cannot run the Python services.
