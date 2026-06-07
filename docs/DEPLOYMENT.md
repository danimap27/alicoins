# Deployment

> Production deployment options. Pick what fits your setup.

## Table of contents

- [Homelab (Docker + Cloudflare Tunnel)](#homelab-docker--cloudflare-tunnel) — **recommended for solo developers**
- [VPS (Hetzner, DigitalOcean)](#vps-hetzner-digitalocean)
- [PaaS (Railway, Render, Fly.io)](#paas-railway-render-flyio)
- [Domain setup](#domain-setup)
- [Backups](#backups)
- [Monitoring](#monitoring)
- [Security checklist](#security-checklist)

---

## Homelab (Docker + Cloudflare Tunnel)

Best option if you already have a homelab server (or a mini PC, Raspberry Pi, etc.).

### Prerequisites

- A server with Docker + Docker Compose
- A domain (e.g. `yourdomain.com`)
- A Cloudflare account (free tier is enough)

### 1. Get a server

Any Linux box will do. We use:
- Ubuntu 24.04 LTS (or newer)
- 1 vCPU, 1 GB RAM minimum (2 GB recommended for Celery)
- 10 GB disk

Popular options: Mini PC (N100/N150), Raspberry Pi 4/5, or a recycled desktop.

### 2. Install Docker

```bash
# On the server
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
sudo usermod -aG docker $USER
# Log out and back in
```

### 3. Clone the repo

```bash
git clone https://github.com/danimap27/alicoins.git
cd alicoins
cp .env.example .env
# Fill in production values (see CONFIGURATION.md)
```

### 4. Generate strong secrets

```bash
# Database password
openssl rand -hex 32
# Click ID salt
openssl rand -hex 32
```

Paste these into `.env`.

### 5. Build and start

```bash
docker compose up -d --build
docker compose exec backend alembic upgrade head
```

### 6. Verify

```bash
curl http://localhost:8000/api/v1/health
```

### 7. Set up Cloudflare Tunnel

This is the recommended way to expose the service without opening ports on your router.

#### Option A: Tunnel via `cloudflared` (CLI)

```bash
# Install cloudflared on the server
curl -fsSL https://pkg.cloudflare.com/cloudflare-main.gpg | sudo tee /usr/share/keyrings/cloudflare-main.gpg >/dev/null
echo "deb [signed-by=/usr/share/keyrings/cloudflare-main.gpg] https://pkg.cloudflare.com/cloudflared $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/cloudflared.list
sudo apt update && sudo apt install -y cloudflared

# Login
cloudflared tunnel login

# Create a tunnel
cloudflared tunnel create alicoins

# Configure
mkdir -p ~/.cloudflared
cat > ~/.cloudflared/config.yml <<EOF
tunnel: alicoins
credentials-file: /home/$USER/.cloudflared/<TUNNEL_ID>.json

ingress:
  - hostname: alicoins.yourdomain.com
    service: http://localhost:8000
  - service: http_status:404
EOF

# Route DNS
cloudflared tunnel route dns alicoins alicoins.yourdomain.com

# Run as a service
sudo cloudflared service install
sudo systemctl enable cloudflared
sudo systemctl start cloudflared
```

#### Option B: Tunnel via Cloudflare Dashboard (Zero Trust)

1. Go to https://one.dash.cloudflare.com/
2. **Networks → Tunnels → Create a tunnel**
3. Name: `alicoins`
4. Copy the install command, run it on your server
5. Add a public hostname: `alicoins.yourdomain.com` → `http://alicoins_backend:8000` (or `http://localhost:8000` if cloudflared runs on the same host)

### 8. Test from outside

```bash
curl https://alicoins.yourdomain.com/api/v1/health
```

You should see the same response as locally.

### 9. Enable HTTPS

Cloudflare Tunnel automatically provisions SSL. You don't need to do anything.

If you want "Full" SSL mode (recommended):
1. Cloudflare Dashboard → SSL/TLS → Overview
2. Set encryption mode to "Full"

---

## VPS (Hetzner, DigitalOcean)

Same as homelab, but on a rented server. Recommended providers:

| Provider | Cheapest option | Notes |
|---|---|---|
| Hetzner | CX22 (€4.5/month) | EU-based, great support |
| DigitalOcean | Basic Droplet ($6/month) | Easy UI, good docs |
| Vultr | Cloud Compute ($5/month) | Many locations |
| Linode | Nanode ($5/month) | Reliable |

Steps are identical to the homelab section, but you don't need Cloudflare Tunnel — you can open port 443 directly. (Though we still recommend the tunnel for the security benefits.)

---

## PaaS (Railway, Render, Fly.io)

Easiest for people who don't want to manage infrastructure. Trade-off: more expensive, less control.

### Railway

1. Go to https://railway.app/new
2. Click "Deploy from GitHub repo" → select `danimap27/alicoins`
3. Add a PostgreSQL service (Railway provides one)
4. Add a Redis service
5. Set the env vars (see CONFIGURATION.md)
6. Deploy

Note: Railway runs each service as a separate deployment. You might need to split `docker-compose.yml` into separate services for backend, worker, beat, postgres, redis.

### Render

Similar to Railway. Web Service + Background Worker + Postgres + Redis.

### Fly.io

Better Docker support out of the box. Use `fly launch` to scaffold the `fly.toml`.

---

## Domain setup

### Buy a domain

Popular registrars:
- Cloudflare Registrar (at-cost, no markup, easy DNS integration)
- Namecheap
- Porkbun
- OVH

For an MVP, a `.es` or `.io` domain is ~€10-15/year. Pick something memorable.

### DNS

If using Cloudflare Tunnel, just add a CNAME record pointing to the tunnel (or use the dashboard).

If using a VPS directly:
- A record: `alicoins.yourdomain.com` → your server's IP
- Or use Cloudflare as the DNS provider (free) and let it proxy

---

## Backups

### Database

PostgreSQL:

```bash
# Cron job (daily at 3am)
0 3 * * * cd /home/$USER/proyectos/alicoins && docker compose exec -T postgres pg_dump -U alicoins alicoins | gzip > /home/$USER/backups/alicoins-$(date +\%F).sql.gz

# Find and remove old backups (keep last 30 days)
0 4 * * * find /home/$USER/backups -name "alicoins-*.sql.gz" -mtime +30 -delete
```

See the [automated-backups](../.hermes/skills/devops/automated-backups/SKILL.md) skill for an opinionated backup script.

### Volumes

If you're running on a homelab, **rsync the Docker volumes** to a NAS or external drive.

---

## Monitoring

### Healthcheck

The `/api/v1/health` endpoint returns 200 if the app is alive. Use this with:

- **UptimeRobot** (free, 5-min checks) — email/SMS on downtime
- **BetterStack** (free tier) — same
- **Cloudflare** — if you set up a tunnel, you can add a Monitor

### Logs

```bash
# Live tail
docker compose logs -f backend worker beat

# Last 100 lines of errors
docker compose logs --tail=100 backend | grep -i error
```

### Sentry (recommended for production)

1. Sign up at https://sentry.io (free tier: 5K events/month)
2. Create a Python/FastAPI project
3. Copy the DSN
4. Add `SENTRY_DSN=<your-dsn>` to `.env`
5. Restart

The app will auto-init Sentry on startup.

### Metrics (optional)

For a small project, Sentry + healthcheck is enough. If you outgrow it, add Prometheus + Grafana. (Not in scope for Phase 1.)

---

## Security checklist

- [ ] **Change all default secrets** in `.env` (`POSTGRES_PASSWORD`, `CLICK_ID_SALT`, etc.)
- [ ] **Use strong ALIEXPRESS_APP_SECRET** (it's a 32+ char random)
- [ ] **Enable Cloudflare WAF** in the dashboard
- [ ] **Set `APP_DEBUG=false`**
- [ ] **Set `APP_ENV=production`**
- [ ] **Keep Docker images updated** (`docker compose pull` periodically)
- [ ] **Don't expose the DB port** to the internet (use Docker networking)
- [ ] **Use HTTPS everywhere** (Cloudflare Tunnel does this automatically)
- [ ] **Back up the database** daily
- [ ] **Monitor logs** for suspicious activity
- [ ] **Read and follow** [AFFILIATE-TOS.md](AFFILIATE-TOS.md)

---

## Troubleshooting

### "502 Bad Gateway" from Cloudflare

Tunnel isn't reaching the backend. Check:
1. Is the backend running? `docker compose ps`
2. Is the tunnel running? `systemctl status cloudflared`
3. Is the tunnel pointing to the right port? Check `~/.cloudflared/config.yml` (or the dashboard)

### High memory usage

PostgreSQL default config is conservative. Tune for your RAM. Or switch to SQLite for small workloads (not recommended for multi-user production).

### Slow responses

- Check if the AliExpress API is slow: `docker compose logs backend | grep "fetch_duration_ms"`
- Add Redis caching for hot products
- Increase the cache TTL in `product_service.py`

### Database connection errors

- Check `DATABASE_URL` is correct
- Check that the postgres container is healthy: `docker compose ps`
- Check disk space: `df -h`

---

## Rollback

If a deploy breaks things:

```bash
# Revert to the previous Docker image
docker compose down
git checkout HEAD~1
docker compose up -d --build
```

If you tagged releases:

```bash
git checkout v0.1.0
docker compose up -d --build
```

Database migrations are trickier to roll back. Test migrations in staging first, or use [`alembic downgrade -1`](https://alembic.sqlalchemy.org/en/latest/cookbook.html#cookbook-rollback).
