# Arquitectura

## Visión general

```
                            ┌─────────────────────┐
                            │   Usuario (web)     │
                            └──────────┬──────────┘
                                       │ pega URL AE
                                       ▼
                ┌──────────────────────────────────────────┐
                │         Frontend (Flutter Web)          │
                │      Form → resultado con coins +        │
                │        tabla comparativa                 │
                └──────────────────┬───────────────────────┘
                                   │ HTTPS
                                   ▼
        ┌──────────────────────────────────────────────────┐
        │             Backend FastAPI                      │
        │  ┌────────────────────────────────────────────┐  │
        │  │  POST /products/check                      │  │
        │  │   1. extrae product_id de URL              │  │
        │  │   2. llama a AffiliateService              │  │
        │  │   3. llama a CoinsService (scraper)        │  │
        │  │   4. llama a SearchService (variantes)     │  │
        │  │   5. persiste en DB + devuelve             │  │
        │  └────────┬─────────────────────────────────┘   │
        │           │                                      │
        │  ┌────────▼─────────┐  ┌──────────────────────┐ │
        │  │ AffiliateService │  │  CoinsService        │ │
        │  │ (API oficial)    │  │  (Playwright scraper)│ │
        │  └────────┬─────────┘  └──────────┬───────────┘ │
        │           │                       │             │
        │  ┌────────▼─────────┐  ┌──────────▼───────────┐ │
        │  │ SearchService    │  │ PriceService         │ │
        │  │ (búsqueda por    │  │ (tracking histórico) │ │
        │  │  keywords)       │  │                      │ │
        │  └────────┬─────────┘  └──────────┬───────────┘ │
        │           │                       │             │
        │           └───────┬───────────────┘             │
        │                   ▼                             │
        │           ┌──────────────┐                       │
        │           │  PostgreSQL  │  ◀── Alembic          │
        │           └──────┬───────┘                       │
        │                  │                               │
        │           ┌──────▼───────┐                       │
        │           │   Redis      │                       │
        │           └──────┬───────┘                       │
        │                  │                               │
        │           ┌──────▼───────┐                       │
        │           │   Celery     │ (worker async)        │
        │           │   • price    │                       │
        │           │     tracker  │                       │
        │           │   • alert    │                       │
        │           │     checker  │                       │
        │           └──────────────┘                       │
        └──────────────────────────────────────────────────┘
                       │
                       │ HTTPS
                       ▼
       ┌─────────────────────────────────────┐
       │ AliExpress Open Platform (oficial)  │
       │ • aliexpress_affiliate_link_generate│
       │ • aliexpress_affiliate_productdetail│
       │ • aliexpress_affiliate_product_query│
       └─────────────────────────────────────┘
```

## Decisiones técnicas

### ¿Por qué FastAPI?
- Ya es el stack del usuario (CrossWorks).
- Async nativo: scraping I/O bound no bloquea.
- Pydantic v2 con type hints para validación automática.
- OpenAPI generado gratis → ahorra docs.

### ¿Por qué separar cliente API y scraper?
- La **API oficial** es estable, devuelve JSON, pero **no expone el dato de "AliExpress Coins"** directamente.
- El **scraper** (Playwright) entra a la página de producto y extrae el `coins_discount` que AliExpress muestra en el frontend. Es lo único que muestra el descuento al usuario.
- Separarlos permite que un fallo del scraper no tumbe el flujo principal (degradación elegante: si falla el scraper, devolvemos producto sin `coins`).

### ¿Por qué PostgreSQL y no SQLite?
- Necesitamos queries de comparación de precios (JOINs, agregaciones).
- Queremos migrar a un VPS luego → el `pg_dump` es trivial.
- CrossWorks ya usa PG → experiencia transferible.

### ¿Por qué Celery?
- El tracking de precios debe correr cada N horas para N productos → necesita background.
- Redis como broker es ligero y ya lo montaríamos para cache.
- Si crece, mismo código escala a RabbitMQ/Kafka.

### ¿Por qué Flutter Web y no React/Next?
- **Consistencia con CrossWorks** (mismo repo mental, mismo router, mismo state mgmt).
- Build único, mismo código para iOS/Android si en el futuro se quiere app nativa.
- Menos JS fatigue.

## Modelo de datos

```sql
products (
  id BIGSERIAL PRIMARY KEY,
  product_id VARCHAR UNIQUE NOT NULL,        -- AE product id (e.g. 1005003091506814)
  title TEXT NOT NULL,
  image_url TEXT,
  category_id VARCHAR,
  original_url TEXT NOT NULL,
  base_price NUMERIC(10, 2),                 -- precio base
  current_min_price NUMERIC(10, 2),          -- precio mínimo actual entre variantes
  current_min_seller_id BIGINT,
  coins_discount_amount NUMERIC(10, 2),      -- descuento de coins en €
  coins_discount_pct NUMERIC(5, 2),          -- descuento de coins en %
  coins_required INT,                        -- nº de coins necesarias
  affiliate_url TEXT,                        -- link de afiliado
  last_checked_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT now()
);

sellers (
  id BIGSERIAL PRIMARY KEY,
  seller_id VARCHAR UNIQUE NOT NULL,
  name TEXT,
  rating NUMERIC(3, 2),
  store_url TEXT,
  created_at TIMESTAMP DEFAULT now()
);

product_variants (                          -- mismo producto de otros vendedores
  id BIGSERIAL PRIMARY KEY,
  product_id BIGINT REFERENCES products,
  seller_id BIGINT REFERENCES sellers,
  variant_url TEXT NOT NULL,
  price NUMERIC(10, 2),
  shipping_price NUMERIC(10, 2) DEFAULT 0,
  total_price NUMERIC(10, 2) GENERATED ALWAYS AS (price + shipping_price) STORED,
  coins_discount_amount NUMERIC(10, 2),
  affiliate_url TEXT,
  in_stock BOOLEAN DEFAULT true,
  last_seen_at TIMESTAMP,
  UNIQUE(product_id, seller_id, variant_url)
);

price_history (
  id BIGSERIAL PRIMARY KEY,
  variant_id BIGINT REFERENCES product_variants,
  price NUMERIC(10, 2),
  recorded_at TIMESTAMP DEFAULT now()
);
CREATE INDEX idx_price_history_variant_time ON price_history(variant_id, recorded_at DESC);

price_alerts (
  id BIGSERIAL PRIMARY KEY,
  user_email VARCHAR NOT NULL,
  product_id BIGINT REFERENCES products,
  target_price NUMERIC(10, 2),
  active BOOLEAN DEFAULT true,
  last_notified_at TIMESTAMP,
  created_at TIMESTAMP DEFAULT now()
);

click_events (                              -- para tracking de conversiones
  id BIGSERIAL PRIMARY KEY,
  product_id BIGINT,
  variant_id BIGINT,
  ip_hash VARCHAR,                          -- SHA-256(ip + salt), GDPR-friendly
  user_agent TEXT,
  referer TEXT,
  clicked_at TIMESTAMP DEFAULT now()
);
```

## Riesgos identificados

1. **TOS de AliExpress Affiliate**: la API oficial NO permite scraping paralelo ni mostrar datos de competidores directos. Hay que validar el uso antes de lanzar a producción. Ver `docs/affiliate-tos.md`.
2. **Scraping de coins**: AliExpress cambia su HTML a menudo. Hay que:
   - Tests de regresión contra snapshots HTML.
   - Degradación elegante: si falla, el endpoint devuelve producto sin `coins`.
3. **Rate limits**: la API oficial tiene rate limits no documentados explícitamente. Implementar retry con backoff exponencial.
4. **Geolocalización**: precios y disponibilidad cambian por país. La API acepta `ship_to_country` para ajustar precios.
5. **Cookie de afiliado**: 30 días. Pasado ese tiempo, si el usuario compra directo, Dani no cobra. Es por eso que la experiencia debe ser "inmediata" (mínimo click entre el link generado y AliExpress).

## Decisiones diferidas

- **Auth de usuarios**: ¿email, OAuth, magic link? Para MVP, sin auth. En Fase 4 si hay dashboard de alertas.
- **i18n**: ES/EN/PT. Flutter i18n estándar.
- **Pagos premium**: ¿freemium? ¿afiliado sin coste? Empezamos 100% gratis mientras valida el modelo.
