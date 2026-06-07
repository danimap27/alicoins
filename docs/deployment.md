# Deploy

## Dev (local Docker)

```bash
cp .env.example .env
# Rellenar credenciales de AliExpress
docker compose up -d
docker compose exec backend alembic upgrade head
```

URLs:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- DB: localhost:5433 (user/pass del .env)
- Redis: localhost:6380

---

## Producción (homelab Dani)

### 1. Crear directorio prod
```bash
mkdir -p ~/proyectos/active/alicoins-prod && cd ~/proyectos/active/alicoins-prod
cp -r ../alicoins/{docker-compose.yml,.env.example,backend} .
cp .env.example .env
# Rellenar con valores prod
```

### 2. Cloudflare Tunnel
En el dashboard de Cloudflare Zero Trust:
- Tunnel: `alicoins`
- Public hostname: `alicoins.quantum-homelab.win` → `http://alicoins_backend:8000`

### 3. Levantar
```bash
docker compose -f docker-compose.yml up -d
docker compose exec backend alembic upgrade head
```

### 4. Smoke test
```bash
curl https://alicoins.quantum-homelab.win/api/v1/health
```

---

## Variables críticas en producción

| Variable | Valor recomendado |
|----------|-------------------|
| `APP_ENV` | `production` |
| `APP_DEBUG` | `false` |
| `POSTGRES_PASSWORD` | 32+ chars aleatorio (en vault) |
| `CLICK_ID_SALT` | 32+ chars aleatorio |
| `ALIEXPRESS_*` | los del portal de afiliado |

---

## Backups

PostgreSQL:
```bash
docker exec alicoins_db pg_dump -U alicoins alicoins | \
  gzip > ~/backups/alicoins_$(date +%F).sql.gz
```

Recomiendo añadir a cron (ver skill `automated-backups`).
