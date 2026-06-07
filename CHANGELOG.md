# Changelog

All notable changes to Alicoins are documented here. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Phase 2: better variant search (image similarity, shop matching)
- Phase 2: filters (free shipping, top-rated, in-stock)
- Phase 2: Flutter Web frontend
- Phase 2: Playwright fallback for coins scraper
- Phase 2: i18n (ES, EN, PT)
- Phase 2: rate limiting per IP
- Phase 3: Celery price tracking (every 6h)
- Phase 3: email alerts via SMTP
- Phase 3: price history chart in frontend
- Phase 4: production domain + Cloudflare
- Phase 4: Sentry error monitoring
- Phase 4: admin dashboard

## [0.1.0] — 2026-06-07

### Added

**Backend**
- FastAPI app with sync SQLAlchemy 2.0 stack
- 6 models: `Product`, `Seller`, `ProductVariant`, `PriceHistory`, `PriceAlert`, `ClickEvent`
- 5 REST endpoints:
  - `GET /api/v1/health` — liveness probe
  - `GET /api/v1/version` — app version
  - `POST /api/v1/products/check` — main endpoint (the heart of the app)
  - `POST /api/v1/alerts` — subscribe to a price alert
  - `GET /api/v1/alerts/by-email/{email}` — list a user's alerts
  - `DELETE /api/v1/alerts/{alert_id}` — cancel an alert
  - `GET /api/v1/r/{variant_id}` — click-tracking 302 redirect to affiliate URL
  - `GET /api/v1/r/{variant_id}/target` — get the redirect target URL (and log click)
- AliExpress client (wraps [`python-aliexpress-api`](https://github.com/sergioteula/python-aliexpress-api)) with retry/backoff via tenacity
- AliExpress Coins scraper (httpx + regex on `window.__INIT_DATA__`)
- In-DB cache (6h TTL) for product data
- Celery worker skeleton for price tracking
- Alembic migrations
- Tests (unit + integration smoke test)
- Pytest fixtures
- GitHub Actions CI (ruff lint + mypy type check + pytest)

**Frontend (MVP)**
- Single-page HTML+JS app
- Tailwind CSS via CDN
- Form to paste AliExpress URL
- Render of product details, coins info, variants table
- Affiliate disclosure in footer

**Infrastructure**
- Docker Compose: 5 services (backend, postgres, redis, worker, beat)
- Dockerfile for backend with Playwright + Chromium preinstalled
- `.env.example` template
- `.gitignore`

**Documentation**
- README with table of contents
- `docs/INSTALLATION.md` — clone, configure, run
- `docs/AFFILIATE-SETUP.md` — get AliExpress API credentials
- `docs/CONFIGURATION.md` — every env var explained
- `docs/ROADMAP.md` — full vision and phased plan
- `docs/ARCHITECTURE.md` — how the pieces fit, with Mermaid diagrams
- `docs/DEVELOPMENT.md` — how to contribute
- `docs/API.md` — endpoint reference
- `docs/DEPLOYMENT.md` — homelab + cloud options
- `docs/COINS-HOWTO.md` — what AliExpress Coins are and how we detect them
- `docs/AFFILIATE-TOS.md` — what you can and cannot do as an affiliate
- `LICENSE` (MIT)
- `CONTRIBUTING.md` — how to contribute
- `CHANGELOG.md` (this file)

### Known limitations
- Coins scraper may break if AliExpress changes its HTML structure (Playwright fallback planned for Phase 2)
- Variant search is keyword-based; doesn't find the *same* product with certainty
- No authentication; all endpoints are public
- No rate limiting
- Frontend is minimal HTML+JS; Flutter Web migration planned for Phase 2

[Unreleased]: https://github.com/danimap27/alicoins/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/danimap27/alicoins/releases/tag/v0.1.0
