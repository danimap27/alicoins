# API reference

> Every endpoint, request, and response in the Alicoins API.

**Base URL (dev)**: `http://localhost:8000/api/v1`
**Base URL (prod)**: `https://alicoins.yourdomain.com/api/v1`

**Auto-generated docs**:
- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI JSON: `/openapi.json`

---

## Table of contents

- [`GET /health`](#get-health)
- [`GET /version`](#get-version)
- [`POST /products/check`](#post-productscheck) — **the main endpoint**
- [`POST /alerts`](#post-alerts)
- [`GET /alerts/by-email/{email}`](#get-alertsby-emailemail)
- [`DELETE /alerts/{alert_id}`](#delete-alertsalert_id)
- [`GET /r/{variant_id}`](#get-rvariant_id) — click-tracking redirect
- [`GET /r/{variant_id}/target`](#get-rvariant_idtarget) — get redirect URL

---

## `GET /health`

Liveness probe. Returns 200 if the app is up.

**Request**: no body.

**Response** (200 OK):
```json
{
  "status": "ok",
  "app": "alicoins",
  "version": "0.1.0",
  "env": "development",
  "has_ae_credentials": true
}
```

**Use cases**:
- Docker `HEALTHCHECK`
- Load balancer health check
- Uptime monitor

---

## `GET /version`

App version info.

**Response** (200 OK):
```json
{
  "version": "0.1.0",
  "name": "alicoins"
}
```

---

## `POST /products/check`

**The main endpoint.** Given an AliExpress product URL, return:
- Full product details (title, image, price, category)
- Your affiliate link (tracking_id baked in)
- The maximum AliExpress Coins discount applicable
- Other sellers offering the same product, sorted by total price

**Request**:
```json
{
  "url": "https://www.aliexpress.com/item/1005003091506814.html",
  "ship_to_country": "ES",
  "fetch_variants": true
}
```

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `url` | string (URL) | ✅ | — | AliExpress product URL or numeric product ID |
| `ship_to_country` | string | ❌ | `ES` (from env) | Filter products that ship to this country |
| `fetch_variants` | bool | ❌ | `true` | Whether to search for the same product from other sellers |

**Response** (200 OK):
```json
{
  "product": {
    "id": 1,
    "product_id": "1005003091506814",
    "title": "Wireless Bluetooth Earbuds Pro Max",
    "image_url": "https://ae01.alicdn.com/xyz.jpg",
    "category_id": "1234",
    "original_url": "https://www.aliexpress.com/item/1005003091506814.html",
    "affiliate_url": "https://s.click.aliexpress.com/e/_YOUR_TRACKING_ID",
    "base_price": "19.99",
    "current_min_price": "17.50",
    "current_min_seller_id": 5,
    "coins": {
      "amount": "2.00",
      "percent": "10.00",
      "coins_required": 100,
      "fetched": true
    },
    "best_variant": {
      "id": 7,
      "seller": {
        "id": 5,
        "seller_id": "shop_xyz",
        "name": "CheapStore",
        "rating": "4.75",
        "store_url": "https://www.aliexpress.com/store/shop_xyz"
      },
      "variant_url": "https://www.aliexpress.com/item/99999.html",
      "price": "17.50",
      "shipping_price": "0.00",
      "total_price": "17.50",
      "coins_discount_amount": null,
      "affiliate_url": "https://s.click.aliexpress.com/e/_VARIANT_TRACKING",
      "in_stock": true
    },
    "variants": [
      "..."
    ],
    "last_checked_at": "2026-06-07T12:00:00+00:00",
    "created_at": "2026-06-07T10:00:00+00:00"
  },
  "cached": false,
  "fetch_duration_ms": 1820
}
```

**Response fields**:

| Field | Type | Description |
|---|---|---|
| `product.id` | int | Internal DB ID |
| `product.product_id` | string | AliExpress product ID |
| `product.title` | string | Product title (in configured language) |
| `product.image_url` | string\|null | Main product image |
| `product.category_id` | string\|null | AliExpress category ID |
| `product.original_url` | string | The URL you passed in |
| `product.affiliate_url` | string\|null | Your affiliate link for the original URL |
| `product.base_price` | decimal | Latest seen price (in configured currency) |
| `product.current_min_price` | decimal\|null | Lowest price across all variants |
| `product.current_min_seller_id` | int\|null | Seller ID of the cheapest variant |
| `product.coins` | object | Coins discount info (see below) |
| `product.best_variant` | object\|null | The cheapest variant |
| `product.variants` | array | All variants, sorted by total price ascending |
| `product.last_checked_at` | datetime\|null | When we last fetched this product |
| `product.created_at` | datetime | When this product was first seen |
| `cached` | bool | `true` if served from cache, `false` if freshly fetched |
| `fetch_duration_ms` | int\|null | Time spent in this request (millis) |

**`coins` object**:

| Field | Type | Description |
|---|---|---|
| `amount` | decimal\|null | Discount in your currency (e.g. `"2.00"`) |
| `percent` | decimal\|null | Discount as % (e.g. `"10.00"`) |
| `coins_required` | int\|null | Number of AliExpress coins to redeem |
| `fetched` | bool | `false` if the scraper failed (degraded). Other fields will be `null`. |

**Error responses**:

| Status | Meaning | When |
|---|---|---|
| `400` | Bad Request | URL is not a valid AliExpress URL |
| `422` | Unprocessable Entity | URL is malformed (Pydantic validation) |
| `502` | Bad Gateway | AliExpress API is down, or no credentials configured |
| `500` | Internal Server Error | Unexpected error (check logs) |

**Error body**:
```json
{ "detail": "AliExpress upstream error: No product details returned for 1005003091506814" }
```

**Caching**: 6h TTL. Subsequent requests for the same product_id within 6h return the cached result with `cached: true` and a faster `fetch_duration_ms`.

**Rate limit** (planned for Phase 2): 60 req/min per IP.

---

## `POST /alerts`

Subscribe to a price alert. We'll email you when the product's price drops to or below your target.

**Request**:
```json
{
  "product_id": 1,
  "user_email": "you@example.com",
  "target_price": 15.00
}
```

| Field | Type | Required | Description |
|---|---|---|---|
| `product_id` | int | ✅ | The internal `Product.id` (from `/products/check` response) |
| `user_email` | string (email) | ✅ | Where to send the alert |
| `target_price` | decimal | ✅ | The price threshold (alert fires when `current_min_price <= target_price`) |

**Response** (201 Created):
```json
{
  "id": 1,
  "product_id": 1,
  "user_email": "you@example.com",
  "target_price": "15.00",
  "active": true,
  "last_notified_at": null,
  "created_at": "2026-06-07T10:00:00+00:00"
}
```

**Errors**:
- `404` — `product_id` doesn't exist

**Note**: alerts are checked daily at 09:00 UTC. Need SMTP configured (see [CONFIGURATION.md](CONFIGURATION.md)).

---

## `GET /alerts/by-email/{email}`

List all alerts for a given email.

**URL params**:
- `email` (string) — the user's email

**Response** (200 OK):
```json
[
  {
    "id": 1,
    "product_id": 1,
    "user_email": "you@example.com",
    "target_price": "15.00",
    "active": true,
    "last_notified_at": null,
    "created_at": "2026-06-07T10:00:00+00:00"
  }
]
```

Returns an empty array if the user has no alerts.

---

## `DELETE /alerts/{alert_id}`

Cancel an alert.

**URL params**:
- `alert_id` (int)

**Response**: `204 No Content`

**Errors**:
- `404` — `alert_id` doesn't exist

---

## `GET /r/{variant_id}`

**Click-tracking redirect.** This is the URL you should put in the frontend (not the raw `affiliate_url`).

When the user clicks this URL:
1. We log a `ClickEvent` (hashed IP, user agent, referer)
2. We 302-redirect to the actual affiliate URL

**Response**: `302 Found`
- **Location**: the variant's `affiliate_url`
- **On failure** (variant not found or no affiliate URL): redirects to `FRONTEND_BASE_URL`

**Example**:
```html
<a href="https://alicoins.yourdomain.com/api/v1/r/7">Buy now</a>
```

---

## `GET /r/{variant_id}/target`

Get the redirect target URL (and log a click). Useful for clients that want to show the user a "you'll be redirected to..." message.

**Response** (200 OK):
```json
{
  "redirect_url": "https://s.click.aliexpress.com/e/_VARIANT_TRACKING",
  "click_id": 42
}
```

**Errors**:
- Returns `frontend_base_url` and `click_id: 0` if the variant doesn't exist.

---

## Caching

The `/products/check` endpoint caches in the database for **6 hours** per product. The cache key is `product_id` (the numeric AE ID, not the URL).

To force a re-fetch (bypass cache), there's currently no flag. The cache will refresh automatically after 6h.

In Phase 4 we'll add a `?refresh=true` query param.

---

## Rate limits

Not implemented in v0.1.0. Planned for Phase 2:
- `/products/check`: 60 req/min per IP
- `/alerts`: 5 creates/hour per email

---

## Versioning

The API is currently v1 (`/api/v1/`). Backward-incompatible changes will be released as v2.

The OpenAPI schema is at `/openapi.json` and is regenerated on every deploy.

---

## Examples

### Bash

```bash
# Health
curl http://localhost:8000/api/v1/health

# Check a product
curl -X POST http://localhost:8000/api/v1/products/check \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.aliexpress.com/item/1005003091506814.html"}'

# Subscribe to an alert
curl -X POST http://localhost:8000/api/v1/alerts \
  -H "Content-Type: application/json" \
  -d '{"product_id": 1, "user_email": "you@example.com", "target_price": 15.00}'

# List my alerts
curl http://localhost:8000/api/v1/alerts/by-email/you@example.com
```

### JavaScript (fetch)

```javascript
const r = await fetch("http://localhost:8000/api/v1/products/check", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ url: "https://..." }),
});
const data = await r.json();
console.log(data.product.affiliate_url);
```

### Python (httpx)

```python
import httpx

r = httpx.post(
    "http://localhost:8000/api/v1/products/check",
    json={"url": "https://www.aliexpress.com/item/1005003091506814.html"},
)
r.raise_for_status()
product = r.json()["product"]
print(product["affiliate_url"])
```

---

## Changelog

- **v0.1.0** (2026-06-07) — initial release
