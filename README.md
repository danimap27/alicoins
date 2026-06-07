# 🪙 Alicoins

> **Maximiza el descuento de AliExpress Coins en cualquier producto + encuentra el vendedor más barato. Todo con tu link de afiliado.**

Alicoins es un SaaS que ayuda a usuarios de AliExpress a ahorrar dinero resolviendo dos problemas a la vez:

1. **🔗 Link de afiliado + descuento máximo de AliExpress Coins** — Pasa una URL de producto, te devolvemos la URL con tu código de afiliado y el máximo descuento de monedas aplicable.
2. **💰 Comparativa de precios entre vendedores** — Buscamos el mismo producto en otros vendedores y mostramos el más barato (con tu link de afiliado, claro).

El modelo de negocio: cada link de salida es un link de afiliado del dueño. La comisión típica es 3-9% del valor del producto (varía por categoría). Con sólo 30€/mes en ventas derivadas, el hosting queda pagado.

---

## ✨ Features

| Feature | Estado | Notas |
|---------|--------|-------|
| Link de afiliado a partir de URL de AliExpress | ✅ MVP | API oficial de AliExpress Affiliate |
| Detección de descuento AliExpress Coins | ✅ MVP | Scraping complementario |
| Búsqueda de mismo producto en otros vendedores | 🚧 Fase 2 | Filtros: envío gratis, mejor rating, más vendido |
| Histórico de precios (gráfica) | 🚧 Fase 3 | Celery + scraper periódico |
| Alertas por email cuando baja el precio | 🚧 Fase 3 | SMTP + Mailgun/SES |
| Dashboard de clicks/conversiones | 🚧 Fase 4 | Tracking interno |

---

## 🛠 Stack

- **Backend**: FastAPI + SQLAlchemy 2.0 + Alembic
- **DB**: PostgreSQL 16
- **Cache + Queue**: Redis + Celery
- **Frontend**: Flutter Web (consistencia con CrossWorks)
- **API externa**: [`python-aliexpress-api`](https://github.com/sergioteula/python-aliexpress-api) (oficial, 125★)
- **Scraping**: Playwright (headless Chromium) para datos que la API oficial no da (AliExpress Coins, variantes de otros vendedores)
- **Deploy**: Docker Compose + Cloudflare Tunnel

---

## 📁 Estructura

```
alicoins/
├── backend/                    # FastAPI app
│   ├── app/
│   │   ├── api/v1/endpoints/   # rutas REST
│   │   ├── core/               # config, db, logging
│   │   ├── models/             # SQLAlchemy
│   │   ├── schemas/            # Pydantic
│   │   ├── services/           # lógica de negocio
│   │   ├── scrapers/           # Playwright para coins/variantes
│   │   └── workers/            # Celery tasks
│   ├── alembic/                # migraciones
│   ├── tests/                  # pytest
│   └── Dockerfile
├── frontend/                   # Flutter Web
├── docker-compose.yml
├── docs/                       # arquitectura, API, deploy
└── .env.example
```

Ver [ARCHITECTURE.md](ARCHITECTURE.md) y [ROADMAP.md](ROADMAP.md) para más detalle.

---

## 🚀 Quick Start (desarrollo)

```bash
# 1. Clonar y configurar
cd ~/proyectos/active/alicoins
cp .env.example .env
# Rellenar ALIEXPRESS_APP_KEY, ALIEXPRESS_APP_SECRET, ALIEXPRESS_TRACKING_ID
# (ver docs/affiliate-tos.md para registrarse)

# 2. Levantar stack dev
docker compose up -d

# 3. Aplicar migraciones
docker compose exec backend alembic upgrade head

# 4. Probar
curl -X POST http://localhost:8000/api/v1/products/check \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.aliexpress.com/item/1005003091506814.html"}'
```

---

## 🔐 Obtener credenciales de AliExpress Affiliate

1. Ve a https://portals.aliexpress.com/
2. Regístrate como afiliado (necesitas una web o canal — puede ser un blog aunque esté vacío, o el propio alicoins)
3. Crea una app: My Account → App Management → Create App
4. Apunta: `App Key`, `App Secret`, `Tracking ID`
5. Pégalos en `.env`

Comisión típica: **3% – 9%** según categoría, **cookie de 30 días**.

---

## 📜 Disclaimer

Alicoins es un intermediario independiente. No estamos afiliados a AliExpress Corp. Todos los precios y descuentos se obtienen en tiempo real de la API oficial y/o scraping de la web pública. El uso de links de afiliado se hace conforme a los términos del [AliExpress Affiliate Program](https://portals.aliexpress.com/terms).
