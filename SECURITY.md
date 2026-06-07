# Security policy

## Supported versions

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | ✅ Yes (current)   |
| < 0.1   | ❌ No              |

## Reporting a vulnerability

If you discover a security vulnerability, **please do NOT open a public issue**. Instead:

1. Email **danimap27@example.com** (or the email in the GitHub profile)
2. Include:
   - A clear description of the vulnerability
   - Steps to reproduce
   - The potential impact
   - Your name/handle (for credit, optional)

You can expect:
- **Acknowledgment** within 48 hours
- **Status update** within 7 days
- **Fix or mitigation** as soon as possible, depending on severity

## Disclosure policy

We follow **coordinated disclosure**:
1. You report privately
2. We confirm and develop a fix
3. We release a patched version
4. We publish a security advisory (CVE if applicable)
5. After 30 days (or by mutual agreement), full public disclosure

## Security best practices for users

When deploying Alicoins:

- ✅ **Use strong secrets** in `.env` (32+ char random)
- ✅ **Set `APP_ENV=production`** and **`APP_DEBUG=false`**
- ✅ **Use Cloudflare Tunnel** (or similar) — don't expose ports directly
- ✅ **Keep Docker images updated** (`docker compose pull`)
- ✅ **Enable Sentry** (or similar) for error monitoring
- ✅ **Back up your database** regularly
- ✅ **Review the [AFFILIATE-TOS.md](docs/AFFILIATE-TOS.md)** to stay compliant
- ❌ **Don't commit `.env`** to git
- ❌ **Don't use default secrets** in production
- ❌ **Don't run as root** in production (use a non-root user in the Dockerfile)

## Security features built-in

- **IP hashing**: clicks are logged with `SHA-256(ip + salt)`, not the raw IP
- **Parameterised queries**: SQLAlchemy ORM prevents SQL injection
- **Pydantic validation**: all request bodies are validated against schemas
- **CORS**: explicit allowlist (no wildcards)
- **No credentials in URLs**: API keys are passed via `Authorization` headers or env vars
- **No PII stored**: we only store what's needed for the service

## Known limitations

- The coins scraper fetches public AliExpress pages; if you use it in a way that violates AliExpress's TOS, that's on you, not us. Read [AFFILIATE-TOS.md](docs/AFFILIATE-TOS.md).
- We don't have authentication yet (Phase 4). The current API is anonymous; don't expose it to the public internet without rate limiting.
