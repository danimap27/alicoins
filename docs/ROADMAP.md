# Roadmap

> The complete plan for Alicoins. **Phases are not strict deadlines** — they are sequenced by complexity, not by date.

## 🎯 Vision

A user pastes any AliExpress URL → within 2 seconds they get:
- The product with its AliExpress Coins discount
- The cheapest variant (with affiliate link)
- A price-tracking subscription option

The user clicks the affiliate link → if they buy within 30 days, we earn 3-9% commission. The cost of the user's time is essentially zero.

---

## ✅ Phase 1 — MVP (current)

**Goal**: prove the core flow end-to-end with mockable pieces.

**Status**: ✅ Built, ✅ tested locally. Pending: real-world test with Dani's AliExpress credentials.

### What works

- [x] Backend skeleton: FastAPI + SQLAlchemy 2.0 (sync) + Alembic
- [x] Models: `Product`, `Seller`, `ProductVariant`, `PriceHistory`, `PriceAlert`, `ClickEvent`
- [x] Endpoints:
  - `GET /api/v1/health`
  - `POST /api/v1/products/check` — the main endpoint
  - `POST /api/v1/alerts`, `GET /api/v1/alerts/by-email/{email}`, `DELETE /api/v1/alerts/{id}`
  - `GET /api/v1/r/{variant_id}` — click-tracking redirect
- [x] AliExpress client (wraps `python-aliexpress-api`) with retry + backoff
- [x] AliExpress Coins scraper (httpx + regex on `window.__INIT_DATA__`)
- [x] Cache layer (6h TTL, in-DB via `last_checked_at`)
- [x] Celery worker skeleton (for Phase 3)
- [x] Frontend MVP (HTML+JS+Tailwind)
- [x] Docker Compose (5 services: backend, postgres, redis, worker, beat)
- [x] Tests (unit + integration smoke test)
- [x] GitHub Actions CI (ruff + mypy + pytest)
- [x] Docs (README + INSTALLATION + API + ARCHITECTURE + this ROADMAP + more)

### What's pending in Phase 1

- [ ] **Dani registers on portals.aliexpress.com** and fills in `.env`
- [ ] **End-to-end test with a real product** (verify the affiliate link, the coin discount, the variants)
- [ ] **Tune the keyword extraction** for variant search (current logic is heuristic, may miss obvious matches)
- [ ] **Tune the coin scraper** against 5-10 real products to confirm extraction works
- [ ] **Add the affiliate disclosure** to the frontend (TOS requirement)

### Phase 1 → 2 gate

Move to Phase 2 when **all** of:
- 50+ products processed end-to-end without 500s
- Cache hit rate > 30% in normal usage
- Real-world affiliate link clicks are being recorded

---

## 🔍 Phase 2 — Better variant search + UX

**Goal**: when a user pastes a URL, the "cheapest variant" feature actually finds cheaper alternatives most of the time.

**Estimated effort**: 2-3 weeks

### Features

- [ ] **Better variant search**:
  - Try matching by product image (visual similarity via pHash)
  - Use AliExpress category to constrain searches
  - Use shop names to find the same seller across listings
- [ ] **Filters in the response**:
  - "Free shipping only"
  - "Same country"
  - "Top-rated seller (≥4.5★)"
  - "In stock"
- [ ] **Sort variants by**: total price, savings %, rating, shipping speed
- [ ] **Frontend improvements**:
  - Card-based layout with images
  - Click to expand variant details
  - "Copy affiliate link" button
- [ ] **Migrate frontend to Flutter Web** (consistency with CrossWorks)
- [ ] **Internationalization (i18n)**: ES, EN, PT
- [ ] **Playwright fallback for coins scraper** (when the static-HTML regex fails)
- [ ] **Rate limiting per IP** (60 req/min for `/products/check`)

### Phase 2 → 3 gate

Move to Phase 3 when **all** of:
- Variants found in ≥80% of products tested
- 10+ beta users have used the tool and given feedback
- Frontend is mobile-responsive and looks good

---

## 📈 Phase 3 — Tracking + alerts

**Goal**: historical price data + email alerts when prices drop.

**Estimated effort**: 3-4 weeks

### Features

- [ ] **Celery beat job**: `track_all_tracked` every 6h to refresh prices
- [ ] **Append `PriceHistory` rows** on every price check
- [ ] **Frontend chart**: line chart of price over time (use `fl_chart` for Flutter)
- [ ] **Email alerts**: `POST /api/v1/alerts` with email + target_price
- [ ] **Celery beat job**: `check_alerts` daily 9am UTC, sends email via SMTP
- [ ] **Unsubscribe link** in every alert email
- [ ] **User can see their alerts** via `/alerts/by-email/{email}`
- [ ] **Background job dashboard** (Flower for Celery, or simple `/admin/tasks`)

### Phase 3 → 4 gate

Move to Phase 4 when **all** of:
- 100+ users have signed up for alerts
- Email deliverability is healthy (bounce rate < 2%)
- Historical price data accumulates for 50+ products

---

## 💼 Phase 4 — Production + analytics

**Goal**: real production deployment, real users, real revenue.

**Estimated effort**: 4-6 weeks

### Features

- [ ] **Production domain**: `alicoins.es` or similar
- [ ] **Cloudflare CDN + WAF**
- [ ] **Sentry** for error monitoring
- [ ] **Admin dashboard**:
  - Total clicks, CTR
  - Estimated revenue (clicks × historical conversion × AOV)
  - Top products
  - Conversion funnel
- [ ] **A/B testing**: copy, CTA placement, button colors
- [ ] **Referral program**: users invite other users, get bonus features
- [ ] **SEO**:
  - Sitemap
  - Per-product landing pages (cached, with affiliate link)
  - Schema.org markup
- [ ] **Mobile apps** (Flutter):
  - iOS via App Store
  - Android via Play Store

### Phase 4 → 5 gate

Move to Phase 5 when **all** of:
- 1000+ monthly active users
- ≥€100/month in estimated revenue
- Domain is on a paid TLD

---

## 🌐 Phase 5 — Public API + ecosystem

**Goal**: let other developers build on Alicoins.

**Estimated effort**: 6-8 weeks

### Features

- [ ] **Public API** with API keys (separate from internal one)
- [ ] **Pricing tiers**:
  - Free: 50 requests/day
  - Pro: 1000 requests/day
  - Business: unlimited
- [ ] **Stripe integration** for subscriptions
- [ ] **Webhooks**: notify when a watched product drops
- [ ] **Browser extension** (paste URL on any AliExpress page, get the discount)
- [ ] **Telegram bot** integration
- [ ] **Open-source the frontend** (community contributions)

### Beyond Phase 5

Things we'd love to do but aren't in the formal plan:

- **ML-based deal scoring**: "this product is 30% below its 90-day average"
- **Multi-platform support**: Amazon, eBay, Temu (each with their own affiliate program)
- **Whitelabel**: let influencers deploy their own instance with their branding
- **Chrome extension** that works on AliExpress directly
- **Native Android widget** showing tracked products

---

## 🛑 Things we explicitly will NOT do

- ❌ Sell user data
- ❌ Spam users with email
- ❌ Display fake prices or discounts
- ❌ Buy fake clicks
- ❌ Use dark patterns to trick users into buying
- ❌ Compete directly with AliExpress (we're a tool, not a marketplace)

---

## 🤝 How to influence the roadmap

- 🐛 **Found a bug?** Open an issue.
- 💡 **Have a feature idea?** Open an issue with the `enhancement` label.
- ⭐ **Want something prioritized?** Star the repo, comment on issues, or open a discussion.
- 🛠️ **Want to build it yourself?** PRs are very welcome. See [CONTRIBUTING.md](../CONTRIBUTING.md).

---

## 📊 Success metrics

We track (informally):

- **Activation**: how many users actually click an affiliate link after using Alicoins
- **Conversion**: of clicks, how many result in purchases (visible in the AE dashboard)
- **Revenue**: monthly attributed commission
- **Retention**: % of users who come back in 30 days

A rough breakeven: **€30/month in commissions = hosting paid**. We'll know we're successful when we cross that threshold consistently.

---

## 📅 Versioning

- **Major version (X.0.0)**: complete phase milestone
- **Minor version (0.Y.0)**: new feature in current phase
- **Patch version (0.0.Z)**: bug fix, no new features

Current: **v0.1.0** (Phase 1 MVP)
