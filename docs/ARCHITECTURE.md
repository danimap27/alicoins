# Architecture

> How the pieces fit together. Read this if you want to modify or extend the code.

## High-level diagram

```mermaid
graph TB
    User[👤 User] -->|pastes URL| Web[🌐 Frontend<br/>HTML+JS+Tailwind]
    Web -->|POST /products/check| API[⚡ FastAPI Backend]

    subgraph Backend
        API --> Service[🎯 ProductService]
        Service --> AEC[📡 AliExpressClient<br/>sync wrapper]
        Service --> Coins[🔍 CoinsScraper<br/>httpx + regex]
        AEC --> API_AE[(AliExpress Open<br/>Platform API)]
        Coins --> AE_Web[AliExpress<br/>product page]
        Service --> DB[(🐘 PostgreSQL)]
        Service --> Redis[(🔴 Redis)]
    end

    Worker[⚙️ Celery Worker] --> DB
    Worker -->|track_prices| AEC
    Beat[⏰ Celery Beat] -->|schedule| Worker

    API -->|302 redirect| AE_Aff[AliExpress<br/>affiliate link]
    AE_Aff -->|user buys| Commission[💰 Commission<br/>3-9%]
    Commission -->|30-day cookie| Dashboard[📊 Affiliate<br/>Dashboard]

    style API fill:#009688,color:#fff
    style Web fill:#ffb800
    style DB fill:#336791,color:#fff
    style Redis fill:#dc382d,color:#fff
    style Commission fill:#ff4747,color:#fff
```

## Request flow: `POST /products/check`

```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant API as FastAPI
    participant DB as PostgreSQL
    participant SVC as ProductService
    participant AE as AliExpressClient
    participant API_AE as AE Open Platform
    participant SCR as CoinsScraper
    participant AE_WEB as AE product page

    U->>FE: Paste URL
    FE->>API: POST /api/v1/products/check {url}
    API->>API: Pydantic validation
    API->>SVC: check(db, request)
    SVC->>SVC: extract product_id from URL

    alt Cache hit (< 6h old)
        SVC->>DB: SELECT product WHERE product_id = ?
        DB-->>SVC: cached product
        SVC-->>API: response (cached: true)
    else Cache miss
        SVC->>AE: get_product_details(product_id)
        AE->>API_AE: aliexpress_affiliate_productdetail_get
        API_AE-->>AE: product details (price, title, image)
        AE-->>SVC: parsed details

        SVC->>AE: get_affiliate_link(url)
        AE->>API_AE: aliexpress_affiliate_link_generate
        API_AE-->>AE: https://s.click.aliexpress.com/e/_TRACKING_ID
        AE-->>SVC: affiliate URL

        SVC->>SCR: fetch(url)
        SCR->>AE_WEB: GET product page
        AE_WEB-->>SCR: HTML
        SCR->>SCR: regex on window.__INIT_DATA__
        SCR-->>SVC: coins data (or fetched=False)

        opt fetch_variants=true
            SVC->>SVC: extract keywords from title
            SVC->>AE: search_products(keywords)
            AE->>API_AE: aliexpress_affiliate_product_query
            API_AE-->>AE: similar products
            AE-->>SVC: candidates
            SVC->>SVC: filter & dedupe by seller
        end

        SVC->>DB: INSERT/UPDATE product
        SVC->>DB: INSERT/UPDATE variants
        SVC->>DB: COMMIT
    end

    SVC-->>API: ProductCheckResponse
    API-->>FE: 200 OK
    FE-->>U: render result
```

## Components

### FastAPI app (`app/main.py`)

Thin layer that:
- Loads config (`.env` → `Settings`)
- Configures CORS, gzip
- Includes the v1 router
- Has a `lifespan` hook for startup (Sentry, DB init) and shutdown

### Endpoints (`app/api/v1/endpoints/`)

- **`health.py`** — liveness probe. Used by Docker healthcheck, load balancers, uptime monitors.
- **`products.py`** — the main endpoint. Calls `ProductService.check()`.
- **`alerts.py`** — CRUD for price alerts.
- **`clicks.py`** — the click-tracking redirect. 302s to the affiliate URL after logging the click.

### Services (`app/services/`)

- **`aliexpress_client.py`** — wraps `python-aliexpress-api`. Provides:
  - `get_product_details(product_ids)` — fetch product info
  - `get_affiliate_link(url)` — convert a regular AE URL to an affiliate one
  - `search_products(keywords)` — search the catalog
  - All sync, with tenacity retry on transient errors.
- **`product_service.py`** — the orchestrator. Caches in DB, calls AE client, calls scraper, persists. Returns a `ProductCheckResponse`.

### Scrapers (`app/scrapers/`)

- **`coins_extractor.py`** — fetches the public product page and extracts the `saveCoinAmount` and `coinsCount` from the embedded JSON. Uses `httpx` (sync) for speed; Playwright is installed as a future fallback.

### Models (`app/models/`)

SQLAlchemy 2.0 declarative models. One file per table. Relationships are string-based to avoid circular imports.

| Model | Purpose |
|---|---|
| `Product` | A unique AliExpress product we've seen |
| `Seller` | An AliExpress seller |
| `ProductVariant` | The same product offered by a different seller |
| `PriceHistory` | A single price point for a variant at a time |
| `PriceAlert` | A user wants to be notified when a product hits a target price |
| `ClickEvent` | A logged outbound click (for conversion estimation) |

### Schemas (`app/schemas/`)

Pydantic models for request/response. They define the public API contract and provide validation.

### Workers (`app/workers/`)

Celery tasks. Two tasks defined:
- `price_tracker.track_all_tracked` — every 6h, refresh prices
- `alert_checker.check_alerts` — every day at 9am UTC, send alerts

### Database (`app/core/database.py`)

- **PostgreSQL** in production (via Docker)
- **SQLite** in dev/test
- We use **sync** SQLAlchemy (not async) because:
  1. The aiosqlite + greenlet stack is unstable
  2. FastAPI handles sync DB calls in a thread pool transparently
  3. Simpler mental model

## Key technical decisions

### Why sync SQLAlchemy instead of async?

We started with async SQLAlchemy + aiosqlite. After a few hours of debugging `MissingGreenlet` errors (a known issue with aiosqlite's threading model), we switched to sync. The performance difference is negligible for our load (a couple of requests per second), and the stability gain is huge.

### Why httpx for the coins scraper (not Playwright)?

AliExpress embeds the product data as JSON inside `window.__INIT_DATA__ = {...}` in the HTML. A simple regex + `json.loads` is **~10x faster** than spinning up a headless browser. Playwright is installed as a fallback for the 1% of products where the static HTML doesn't include the data.

### Why are models string-based?

```python
class Product(Base):
    variants: Mapped[list["ProductVariant"]] = relationship(
        "ProductVariant", back_populates="product", ...
    )
```

The `Product` model needs to reference `ProductVariant`, but `ProductVariant` also references `Product`. To avoid circular imports, we use string-based relationships. SQLAlchemy resolves them at mapper-configure time. The trick is to make sure **all models are imported** before any query runs — we do this in `app/models/__init__.py`.

### Why BigIntPK?

```python
BigIntPK = BigInteger().with_variant(Integer(), "sqlite")
```

PostgreSQL happily autoincrements `BigInteger`. SQLite doesn't — it needs `Integer` for autoincrement to work. The `.with_variant()` lets us use the right type per dialect.

### Why not `GENERATED ALWAYS AS ...` for `total_price`?

SQLite 3.31+ supports `GENERATED` columns, but aiosqlite has compatibility issues. We compute `total_price = price + shipping_price` in Python before insert/update. Slight overhead, much simpler.

---

## Cross-cutting concerns

### Error handling

Three layers:
1. **Validation** — Pydantic catches malformed input → `422 Unprocessable Entity`.
2. **Business errors** — `ValueError` for "couldn't parse product ID" → `400 Bad Request`.
3. **Upstream errors** — `AliExpressClientError` for API failures → `502 Bad Gateway`.

Unhandled exceptions are caught by FastAPI and returned as `500`. In production, Sentry catches them.

### Logging

`loguru` with a colored format. Set via `configure_logging()` in the lifespan. Levels:
- `DEBUG` — only when `APP_DEBUG=true`
- `INFO` — request lifecycle, cache hits
- `WARNING` — degraded scraper results, missing data
- `ERROR` — upstream failures, unhandled exceptions

### Caching

**Two layers**:
1. **In-DB**: `Product.last_checked_at` is checked; if < 6h old, return cached.
2. **In-Redis**: not yet implemented. Planned for Phase 4.

### Rate limiting

Not implemented yet. Will use `slowapi` (FastAPI-friendly) in Phase 2. Default: 60 req/min per IP for `/products/check`.

### GDPR / privacy

- `ClickEvent.ip_hash` is **SHA-256(ip + CLICK_ID_SALT)**, not the raw IP. The salt never leaves the server.
- User agents are truncated to 500 chars.
- We do not collect emails unless the user explicitly subscribes to alerts.
- The privacy policy (TBD) will be linked in the footer of the frontend.

---

## Failure modes

| Failure | What happens | Mitigation |
|---|---|---|
| AliExpress API down | `/products/check` returns 502 | Retry with backoff (tenacity, 3 attempts) |
| Coins scraper blocked | `coins.fetched = false` in response | Product still served without coins info |
| DB unavailable | Endpoint returns 500 | Healthcheck fails, container restarts |
| Cache stale (prices changed) | User sees old price for up to 6h | Acceptable; refresh on next request |
| Affiliate link 404 | User clicks broken link | Click tracking logs the 404; user retries |
| AliExpress TOS change | Scraping might break | Tests + Playwright fallback ready |

---

## What's NOT in the architecture

- ❌ **No authentication layer** — the public API is anonymous. (Adding in Phase 4 if we need it for rate limiting.)
- ❌ **No webhook system** — the affiliate network notifies us of conversions via their dashboard, not webhooks.
- ❌ **No mobile-specific API** — the frontend is responsive; native apps would call the same endpoints.

---

## Extending the system

Adding a new feature typically means:
1. New model → new file in `app/models/`, register in `__init__.py`, generate migration
2. New schema → new file in `app/schemas/`
3. New service method → extend `app/services/product_service.py` or new service file
4. New endpoint → new file in `app/api/v1/endpoints/`, register in `router.py`
5. Tests → new file in `app/tests/`
6. Docs → update the relevant `.md`

See [DEVELOPMENT.md](DEVELOPMENT.md) for the full workflow.
