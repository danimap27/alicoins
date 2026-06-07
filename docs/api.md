# Alicoins API Reference

Base URL (dev): `http://localhost:8000/api/v1`
Base URL (prod): `https://alicoins.quantum-homelab.win/api/v1`
OpenAPI: `/openapi.json` · Swagger UI: `/docs` · ReDoc: `/redoc`

---

## `GET /health`

Healthcheck.

```bash
curl http://localhost:8000/api/v1/health
```

**Response**
```json
{
  "status": "ok",
  "app": "alicoins",
  "version": "0.1.0",
  "env": "development",
  "has_ae_credentials": true
}
```

---

## `POST /products/check`

The main endpoint. AliExpress URL in → full result out.

**Request**
```json
{
  "url": "https://www.aliexpress.com/item/1005003091506814.html",
  "ship_to_country": "ES",
  "fetch_variants": true
}
```

**Response** (`200 OK`)
```json
{
  "product": {
    "id": 1,
    "product_id": "1005003091506814",
    "title": "Wireless Bluetooth Earbuds Pro Max",
    "image_url": "https://ae01.alicdn.com/xyz.jpg",
    "category_id": "1234",
    "original_url": "https://www.aliexpress.com/item/1005003091506814.html",
    "affiliate_url": "https://s.click.aliexpress.com/e/_abc123",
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
      "affiliate_url": "https://s.click.aliexpress.com/e/_def456",
      "in_stock": true
    },
    "variants": [ /* …more variants, sorted by total_price */ ],
    "last_checked_at": "2026-06-07T12:00:00+00:00",
    "created_at": "2026-06-07T10:00:00+00:00"
  },
  "cached": false,
  "fetch_duration_ms": 1820
}
```

**Error responses**
- `400`: URL inválida o no se pudo extraer product ID
- `422`: validación Pydantic (URL mal formada)
- `502`: AliExpress upstream error

---

## `POST /alerts`

Subscribe a price alert.

**Request**
```json
{
  "product_id": 1,
  "user_email": "dani@example.com",
  "target_price": 15.00
}
```

**Response** (`201 Created`)

---

## `GET /alerts/by-email/{email}`

List all alerts for a user.

---

## `DELETE /alerts/{id}`

Cancel an alert.

---

## `GET /r/{variant_id}`

Click-tracking 302 redirect to the variant's affiliate URL.
Use this URL in the frontend instead of `affiliate_url` directly:

```html
<a href="https://alicoins.quantum-homelab.win/api/v1/r/7">Buy now</a>
```

The server logs the click (with hashed IP) before redirecting.

---

## Rate limits

No limits yet. In Fase 4 we'll add per-IP throttling:
- 60 req/min for `/products/check`
- 5 alerts/hour per email
