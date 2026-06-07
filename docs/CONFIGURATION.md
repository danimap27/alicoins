# Configuration reference

> Every environment variable in Alicoins, what it does, and what to set.

## How config works

Alicoins uses **pydantic-settings** to load configuration. The settings module (`app/core/config.py`) reads in this order:

1. **Environment variables** (highest priority)
2. **`.env` file** in the repo root
3. **Defaults** baked into the code

Variables are case-insensitive. `APP_PORT` and `app_port` are the same.

## Quick reference

| Group | Vars | Required? |
|---|---|---|
| [App](#app) | `APP_ENV`, `APP_NAME`, `APP_VERSION`, `APP_HOST`, `APP_PORT`, `APP_DEBUG`, `APP_BASE_URL`, `FRONTEND_BASE_URL` | No |
| [Database](#database) | `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `DATABASE_URL` | Yes (defaults to PG in Docker) |
| [Redis + Celery](#redis--celery) | `REDIS_URL`, `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND` | No |
| [AliExpress](#aliexpress-affiliate) | `ALIEXPRESS_APP_KEY`, `ALIEXPRESS_APP_SECRET`, `ALIEXPRESS_TRACKING_ID`, `ALIEXPRESS_LANGUAGE`, `ALIEXPRESS_CURRENCY`, `ALIEXPRESS_SHIP_TO_COUNTRY` | **Yes** |
| [Scraper](#scraper) | `SCRAPER_PROXY_URL`, `SCRAPER_USER_AGENT`, `SCRAPER_HEADLESS`, `SCRAPER_TIMEOUT_MS` | No |
| [Email (alerts)](#email-alerts) | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | Phase 3 only |
| [Monitoring](#monitoring) | `LOG_LEVEL`, `SENTRY_DSN` | No |
| [CORS](#cors) | `CORS_ORIGINS` | No |
| [Affiliate / tracking](#affiliate--tracking) | `REDIRECT_VIA_CLICK_ID`, `CLICK_ID_SALT` | No |

---

## App

```bash
APP_ENV=development             # development | staging | production | test
APP_NAME=alicoins
APP_VERSION=0.1.0
APP_HOST=0.0.0.0
APP_PORT=8000
APP_DEBUG=true                  # verbose SQL logs, /docs enabled
APP_BASE_URL=http://localhost:8000
FRONTEND_BASE_URL=http://localhost:8080
```

- `APP_ENV=production` disables dev features (e.g. auto-create tables).
- `APP_DEBUG=false` in production.
- `APP_BASE_URL` is used to build absolute URLs in API responses.
- `FRONTEND_BASE_URL` is the redirect target for `/r/{id}/target` fallback.

---

## Database

```bash
POSTGRES_USER=alicoins
POSTGRES_PASSWORD=changeme      # CHANGE IN PRODUCTION
POSTGRES_DB=alicoins
DATABASE_URL=postgresql+psycopg2://alicoins:changeme@postgres:5432/alicoins
```

- The `POSTGRES_*` vars are only used by the **postgres container** (via `docker-compose.yml`).
- `DATABASE_URL` is consumed by the **backend** (and by Alembic).
- For local dev with SQLite, override: `DATABASE_URL=sqlite:///./alicoins_dev.db`. The app will auto-create tables.
- We use **psycopg2 (sync)**, not asyncpg, because the sync stack is more stable with aiosqlite and FastAPI handles sync DB calls in a thread pool transparently.

---

## Redis + Celery

```bash
REDIS_URL=redis://redis:6379/0
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1
```

- `REDIS_URL` is used by the FastAPI cache layer (future).
- `CELERY_BROKER_URL` is where the worker subscribes.
- `CELERY_RESULT_BACKEND` stores task results (used by `/tasks/{id}` endpoints if any).
- Two different Redis DBs (0 and 1) for isolation.

---

## AliExpress Affiliate

```bash
ALIEXPRESS_APP_KEY=your_key
ALIEXPRESS_APP_SECRET=your_secret
ALIEXPRESS_TRACKING_ID=default
ALIEXPRESS_LANGUAGE=EN
ALIEXPRESS_CURRENCY=EUR
ALIEXPRESS_SHIP_TO_COUNTRY=ES
```

- **App Key + Secret** authenticate your API calls. Get them from [portals.aliexpress.com](https://portals.aliexpress.com/). See [AFFILIATE-SETUP.md](AFFILIATE-SETUP.md).
- **Tracking ID** is the public identifier baked into affiliate links. It's the "who gets credited" field.
- `ALIEXPRESS_LANGUAGE` is the language of returned product titles/descriptions. `EN`, `RU`, `ES`, `FR`, `PT`, etc.
- `ALIEXPRESS_CURRENCY` is the price currency. `EUR`, `USD`, `GBP`, etc.
- `ALIEXPRESS_SHIP_TO_COUNTRY` is used to compute shipping and to filter products that ship to that country.

> **Tip**: pick a currency + ship_to_country combo that matches your audience. Mismatch causes weird prices.

---

## Scraper

```bash
SCRAPER_PROXY_URL=
SCRAPER_USER_AGENT=Mozilla/5.0 (...)
SCRAPER_HEADLESS=true
SCRAPER_TIMEOUT_MS=30000
```

- `SCRAPER_PROXY_URL` — if set (e.g. `http://user:pass@proxy.example.com:8080`), all scraping goes through it. Use this in production to avoid IP bans.
- `SCRAPER_USER_AGENT` — default mimics a recent Chrome on Linux.
- `SCRAPER_HEADLESS` — only relevant for the Playwright fallback (Phase 2).
- `SCRAPER_TIMEOUT_MS` — HTTP timeout for the static-HTML scraper.

---

## Email (alerts)

```bash
SMTP_HOST=smtp.mailgun.org
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
SMTP_FROM=alicoins@yourdomain.com
```

Required only for Phase 3 (price drop email alerts). Recommended providers:
- **Mailgun** — 5,000 free emails/month
- **Amazon SES** — $0.10 per 1,000
- **Brevo (ex-Sendinblue)** — 300/day free

In dev, you can use a dummy SMTP catcher like [Mailpit](https://github.com/axllent/mailpit) to inspect emails locally without sending.

---

## Monitoring

```bash
LOG_LEVEL=INFO
SENTRY_DSN=
```

- `LOG_LEVEL` — `DEBUG`, `INFO`, `WARNING`, `ERROR`.
- `SENTRY_DSN` — if set, errors and traces are sent to Sentry. Recommended for production.

---

## CORS

```bash
CORS_ORIGINS=http://localhost:8080,http://localhost:3000
```

- **Comma-separated** list of allowed origins.
- In production, set to your real frontend URL: `CORS_ORIGINS=https://alicoins.yourdomain.com`
- Wildcards are not supported (browsers reject them with credentials).

---

## Affiliate / tracking

```bash
REDIRECT_VIA_CLICK_ID=true
CLICK_ID_SALT=change_me_to_a_random_string
```

- `REDIRECT_VIA_CLICK_ID` — if true (recommended), all affiliate links go through `/r/{variant_id}` so we can log clicks before redirecting. If false, the frontend gets the raw affiliate URL.
- `CLICK_ID_SALT` — used to hash the user's IP for GDPR-friendly click tracking. Use a long random string in production.

---

## Validation

To check your config is valid, run:

```bash
docker compose exec backend python -c "
from app.core.config import settings
print('App:', settings.app_name, settings.app_version)
print('Env:', settings.app_env)
print('Has AE creds:', settings.has_aliexpress_credentials)
print('DB:', settings.database_url.split('@')[-1])
"
```

If it loads, you're good. If not, the error tells you which variable is wrong.
