# Roadmap

## 🎯 Fase 1 — MVP (semanas 1-2)

**Objetivo**: URL in → URL con afiliado + descuento coins out. Funcional y desplegado.

- [x] Estructura del proyecto + docker-compose
- [ ] Backend FastAPI con:
  - [ ] `GET /api/v1/health` — healthcheck
  - [ ] `POST /api/v1/products/check` — endpoint principal
  - [ ] `GET /api/v1/products/{product_id}` — detalles
- [ ] Cliente AliExpress Affiliate (wrapper sobre `python-aliexpress-api`)
- [ ] Scraper de AliExpress Coins (Playwright)
- [ ] Modelos DB: `Product`, `Seller`, `ProductVariant`
- [ ] Migraciones Alembic
- [ ] Frontend Flutter Web: form + resultado
- [ ] Deploy dev: `alicoins.quantum-homelab.win`

**Métrica de éxito**: el endpoint devuelve producto, link de afiliado y descuento de coins en < 5s.

---

## 🔍 Fase 2 — Comparativa de precios (semanas 3-4)

**Objetivo**: mostrar el mismo producto en otros vendedores ordenado por precio total.

- [ ] Búsqueda de variantes por keywords extraídas del producto original
- [ ] Tabla comparativa: precio base, envío, total, rating, descuento coins
- [ ] Filtros: envío gratis, mejor rating, mismo país
- [ ] Endpoint `GET /api/v1/products/{id}/variants`

**Métrica de éxito**: encontrar ≥3 vendedores alternativos en el 80% de productos probados.

---

## 📈 Fase 3 — Tracking histórico + alertas (semanas 5-7)

**Objetivo**: histórico de precios en gráfica + email cuando baja.

- [ ] Worker Celery: `track_prices` cada 6h para productos "trending"
- [ ] Modelo `PriceHistory` con agregaciones
- [ ] Gráfica en frontend (fl_chart en Flutter Web)
- [ ] Sistema de alertas: `POST /api/v1/alerts` con email
- [ ] Worker `check_alerts` diario → SMTP/Mailgun

**Métrica de éxito**: 10 usuarios suscritos a alertas en el primer mes.

---

## 💼 Fase 4 — Producción + analytics (semanas 8+)

- [ ] Deploy prod con dominio propio (alicoins.es o similar)
- [ ] Cloudflare CDN + cache
- [ ] Dashboard de admin: clicks, conversiones estimadas, revenue
- [ ] A/B testing: CTA, copy
- [ ] Programa de referidos: usuarios traen usuarios
- [ ] API pública (opcional): otros pueden integrar
- [ ] iOS/Android nativo (Flutter)

---

## 🚦 Criterios de "go/no-go" entre fases

| Gate | Criterio |
|------|----------|
| 1 → 2 | 50+ productos procesados, 0 errores fatales, TPS > 2 |
| 2 → 3 | Comparativa funciona en 5 categorías top de AliExpress |
| 3 → 4 | ≥100€/mes en comisiones estimadas vía tracking |
| 4 → ∞ | Dominio + SSL + legal (TOS, RGPD, política de cookies) |
