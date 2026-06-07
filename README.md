<div align="center">

# 🪙 Alicoins

**Maximize AliExpress Coins discount + find the cheapest seller. Every link is affiliate-tracked.**

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688.svg)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-pytest-blue.svg)](#testing)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

[Live demo (when deployed)](#) · [API docs](docs/API.md) · [Report bug](https://github.com/danimap27/alicoins/issues) · [Request feature](https://github.com/danimap27/alicoins/issues)

</div>

---

## What is this?

Alicoins is a SaaS that solves two pain points for AliExpress shoppers:

1. **🎯 Max AliExpress Coins discount** — paste any product URL, get back your affiliate link with the maximum `saveCoinAmount` and `coinsCount` applied.
2. **💰 Cheapest variant** — we search the same product across other sellers and show the cheapest total price (also affiliate-linked).

**The business model**: every outbound link is your affiliate link. AliExpress Affiliate pays **3-9% commission** (category-dependent) with a 30-day cookie. With ~€30/month in attributed sales, the hosting pays for itself.

---

## 📚 Table of contents

### Getting started
- [Installation](docs/INSTALLATION.md) — clone, configure, run in 5 minutes
- [AliExpress Affiliate setup](docs/AFFILIATE-SETUP.md) — how to get your `App Key`, `Secret` and `Tracking ID`
- [Configuration reference](docs/CONFIGURATION.md) — every `.env` variable explained
- [Quickstart](docs/INSTALLATION.md#quickstart) — first request

### Project info
- [Architecture](docs/ARCHITECTURE.md) — how the pieces fit together
- [Roadmap](docs/ROADMAP.md) — what's done, what's next, what to skip
- [Changelog](CHANGELOG.md) — version history
- [Contributing](CONTRIBUTING.md) — how to help

### Reference
- [API reference](docs/API.md) — every endpoint, request, response
- [Deployment](docs/DEPLOYMENT.md) — homelab + cloud options
- [AliExpress Coins explained](docs/COINS-HOWTO.md) — what they are and how we detect them
- [Affiliate program TOS](docs/AFFILIATE-TOS.md) — what you can and cannot do

### Development
- [Development guide](docs/DEVELOPMENT.md) — run tests, lint, debug
- [Testing strategy](docs/DEVELOPMENT.md#testing)

---

## ✨ Features

| Feature | Status | Where |
|---|---|---|
| Affiliate link generation from any AE URL | ✅ MVP | `POST /api/v1/products/check` |
| AliExpress Coins discount detection | ✅ MVP | embedded in `/products/check` |
| Product details (price, image, title, category) | ✅ MVP | same |
| Cheapest variant across sellers | ✅ MVP | same |
| Caching (6h TTL) | ✅ MVP | automatic |
| Price alerts (email) | ✅ Phase 3 | `POST /api/v1/alerts` |
| Historical price tracking | ✅ Phase 3 | Celery worker + `PriceHistory` |
| Click-tracking redirect | ✅ MVP | `GET /api/v1/r/{variant_id}` |
| Frontend (HTML+JS) | ✅ MVP | `frontend/web/` |
| Production domain + Cloudflare Tunnel | ⏳ | [deployment guide](docs/DEPLOYMENT.md) |

---

## 🛠 Tech stack

- **Backend** — FastAPI 0.115 + SQLAlchemy 2.0 (sync) + Alembic
- **Database** — PostgreSQL 16 (production) / SQLite (dev)
- **Cache + queue** — Redis + Celery
- **AliExpress** — [`python-aliexpress-api`](https://github.com/sergioteula/python-aliexpress-api) (official, 125★) + custom `httpx` scraper for Coins
- **Scraping fallback** — Playwright (installed but not used in MVP)
- **Frontend** — vanilla HTML+JS+Tailwind CDN (Flutter Web is the planned upgrade)
- **Deploy** — Docker Compose + Cloudflare Tunnel

---

## 🚀 Quickstart (TL;DR)

If you already have Docker and your AliExpress Affiliate credentials:

```bash
git clone https://github.com/danimap27/alicoins.git
cd alicoins
cp .env.example .env
# Edit .env and fill ALIEXPRESS_APP_KEY, ALIEXPRESS_APP_SECRET, ALIEXPRESS_TRACKING_ID
docker compose up -d
docker compose exec backend alembic upgrade head
curl http://localhost:8000/api/v1/health
```

For full step-by-step instructions, see [docs/INSTALLATION.md](docs/INSTALLATION.md).

---

## 🔌 Quick test

```bash
curl -X POST http://localhost:8000/api/v1/products/check \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.aliexpress.com/item/1005003091506814.html"}'
```

Sample response (with valid credentials):
```json
{
  "product": {
    "product_id": "1005003091506814",
    "title": "Wireless Bluetooth Earbuds Pro Max",
    "image_url": "https://ae01.alicdn.com/xyz.jpg",
    "affiliate_url": "https://s.click.aliexpress.com/e/_YOUR_TRACKING_ID",
    "base_price": "19.99",
    "current_min_price": "17.50",
    "coins": {
      "amount": "2.00",
      "percent": "10.00",
      "coins_required": 100,
      "fetched": true
    },
    "best_variant": { /* cheapest seller */ },
    "variants": [ /* all sellers, sorted by total price */ ]
  },
  "cached": false,
  "fetch_duration_ms": 1820
}
```

---

## 📈 Roadmap

See [docs/ROADMAP.md](docs/ROADMAP.md) for the full picture. Summary:

- ✅ **Phase 1 (MVP)** — backend, frontend, basic affiliate + coins + cheapest variant
- ⏳ **Phase 2** — better variant search, filters, Playwright fallback for coins
- ⏳ **Phase 3** — price tracking, email alerts
- ⏳ **Phase 4** — production domain, analytics dashboard, mobile apps
- ⏳ **Phase 5** — public API, referral program

---

## ⚖️ Legal

- **Affiliate disclosure**: all outbound links are tagged with our affiliate `tracking_id`. We may earn a commission on purchases made through them. No cost to you.
- **TOS compliance**: we follow the [AliExpress Affiliate Program terms](docs/AFFILIATE-TOS.md).
- **License**: [MIT](LICENSE)
- **Disclaimer**: Alicoins is an independent tool. Not affiliated with, endorsed by, or maintained by AliExpress.

---

## 🤝 Contributing

PRs welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and guidelines.

---

## 📞 Support

- 🐛 [Open an issue](https://github.com/danimap27/alicoins/issues)
- 📖 [Read the docs](docs/)
- 💬 [Discussions](https://github.com/danimap27/alicoins/discussions)

---

<div align="center">
Made with 🪙 in Sevilla
</div>
