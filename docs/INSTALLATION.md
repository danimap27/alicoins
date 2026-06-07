# Installation

> Get Alicoins running locally in 5 minutes. For production deployment, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Table of contents

- [Prerequisites](#prerequisites)
- [Quickstart (Docker)](#quickstart-docker)
- [Quickstart (local Python)](#quickstart-local-python)
- [First request](#first-request)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

You need **one of**:

- **Docker + Docker Compose** (recommended) — easiest, no Python needed
- **Python 3.12+** (for the local-Python route, useful for development)

Optional but recommended:

- **Git** — to clone the repo
- **curl** or any HTTP client — to test the API

> **Important**: Alicoins talks to the **official AliExpress Affiliate API**. Without credentials, the `/products/check` endpoint returns `502`. See [AFFILIATE-SETUP.md](AFFILIATE-SETUP.md) for how to get them (takes ~10 minutes).

---

## Quickstart (Docker)

### 1. Clone

```bash
git clone https://github.com/danimap27/alicoins.git
cd alicoins
```

### 2. Configure environment

```bash
cp .env.example .env
```

Open `.env` in your editor. **You must fill these three**:

```bash
ALIEXPRESS_APP_KEY=your_app_key_here
ALIEXPRESS_APP_SECRET=your_app_secret_here
ALIEXPRESS_TRACKING_ID=your_tracking_id_here
```

The rest of the defaults work for a local Docker install. See [CONFIGURATION.md](CONFIGURATION.md) for every variable.

### 3. Start the stack

```bash
docker compose up -d
```

This brings up 5 services:

| Service | Port | What it does |
|---|---|---|
| `postgres` | 5432 | Database |
| `redis` | 6379 | Cache + Celery broker |
| `backend` | 8000 | FastAPI app |
| `worker` | — | Celery worker (async tasks) |
| `beat` | — | Celery beat (scheduler) |

### 4. Apply migrations

```bash
docker compose exec backend alembic upgrade head
```

### 5. Verify

```bash
curl http://localhost:8000/api/v1/health
```

Expected response:
```json
{
  "status": "ok",
  "app": "alicoins",
  "version": "0.1.0",
  "env": "development",
  "has_ae_credentials": true
}
```

If `has_ae_credentials` is `false`, your env vars didn't load. Check the env file and restart: `docker compose restart backend`.

---

## Quickstart (local Python)

Useful for development and debugging. Doesn't need Docker, but does need Python 3.12+.

### 1. Clone

```bash
git clone https://github.com/danimap27/alicoins.git
cd alicoins/backend
```

### 2. Create virtual environment

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
playwright install chromium
```

### 3. Configure

```bash
cd ..  # back to repo root
cp .env.example .env
# Fill in the 3 ALIEXPRESS_* vars
```

For local Python, override `DATABASE_URL` to use SQLite:

```bash
export DATABASE_URL="sqlite:///./alicoins_dev.db"
export APP_ENV=development
```

### 4. Initialize DB

The app auto-creates tables on startup when DB is SQLite. Otherwise, run migrations:

```bash
cd backend
alembic upgrade head
```

### 5. Start the API

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

In a second terminal, start the Celery worker (optional, for Phase 3 features):

```bash
cd backend
celery -A app.workers.celery_app worker --loglevel=info
```

---

## First request

Once the API is up, try the main endpoint:

```bash
curl -X POST http://localhost:8000/api/v1/products/check \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.aliexpress.com/item/1005003091506814.html"}'
```

### What you should see

**With valid credentials** (HTTP 200):
```json
{
  "product": {
    "product_id": "1005003091506814",
    "title": "...",
    "affiliate_url": "https://s.click.aliexpress.com/e/_...",
    "base_price": "19.99",
    "coins": { "amount": "2.00", "percent": "10.00", "coins_required": 100, "fetched": true },
    "best_variant": { ... },
    "variants": [ ... ]
  },
  "cached": false,
  "fetch_duration_ms": 1820
}
```

**Without credentials** (HTTP 502):
```json
{ "detail": "AliExpress upstream error: ..." }
```

**With invalid URL** (HTTP 422):
```json
{ "detail": [{ "type": "url_parsing", "msg": "Input should be a valid URL, ..." }] }
```

---

## Open the API docs

FastAPI auto-generates interactive docs at:

- **Swagger UI**: <http://localhost:8000/docs>
- **ReDoc**: <http://localhost:8000/redoc>
- **OpenAPI JSON**: <http://localhost:8000/openapi.json>

You can try every endpoint from the browser.

---

## Open the frontend

The MVP frontend is in `frontend/web/`. To serve it:

```bash
cd frontend/web
python3 -m http.server 8080
```

Open <http://localhost:8080>. Paste an AliExpress URL and see the result.

> The frontend points to `http://localhost:8000/api/v1` by default. To point it at a different backend, set `window.API_BASE` before loading `app.js` (or just edit the constant at the top of `app.js`).

---

## Troubleshooting

### "Address already in use" on port 8000

Either kill the other process, or run on a different port:

```bash
uvicorn app.main:app --port 8001
```

### "Connection refused" to PostgreSQL

The DB container takes ~5 seconds to be ready. Wait a bit and retry. Check logs:

```bash
docker compose logs postgres
```

If it persists, delete the volume and recreate:

```bash
docker compose down -v
docker compose up -d
```

### "has_ae_credentials: false" in /health

Your env vars aren't being read. Common causes:

1. The `.env` file is in the wrong directory. It must be in the **repo root** (`alicoins/.env`), not `backend/.env`.
2. You didn't restart after editing. Run `docker compose restart backend`.
3. The env vars have leading/trailing spaces. Strip them.

### Coins scraper returns empty

The AliExpress HTML structure changes occasionally. Check the log for the actual response:

```bash
docker compose logs backend | grep -i "coinsscraper"
```

If it's broken, we need to update the regex. Open an issue with the URL and we'll patch.

### "no such table: products"

Run migrations:

```bash
docker compose exec backend alembic upgrade head
```

Or, if using SQLite locally, the app auto-creates tables on startup. Just restart.

---

## Next steps

- 📖 [Read the full API reference](API.md)
- 🏗️ [Understand the architecture](ARCHITECTURE.md)
- 🚀 [Deploy to production](DEPLOYMENT.md)
- 🗺️ [See the roadmap](ROADMAP.md)
