# Development guide

> How to set up your dev environment, run tests, and contribute.

## Quick setup

```bash
git clone https://github.com/danimap27/alicoins.git
cd alicoins
python3.12 -m venv .venv
source .venv/bin/activate
cd backend
pip install -r requirements.txt
playwright install chromium
```

See [INSTALLATION.md](INSTALLATION.md) for the full Docker / local setup.

---

## Project layout

```
backend/
├── app/
│   ├── api/v1/endpoints/   # HTTP routes (one file per resource)
│   ├── core/               # config, db, logging
│   ├── models/             # SQLAlchemy models (one per file)
│   ├── schemas/            # Pydantic schemas (request/response)
│   ├── services/           # business logic (orchestrators)
│   ├── scrapers/           # data extraction (httpx, etc.)
│   └── workers/            # Celery tasks
├── alembic/                # database migrations
└── tests/                  # pytest
frontend/web/               # HTML+JS frontend
docs/                       # documentation (you are here)
.github/workflows/          # CI
```

### Architectural rules

- **Endpoints** (`api/v1/endpoints/`) are thin. They parse the request, call a service, return the response. No business logic.
- **Services** (`services/`) contain business logic. They take a DB session and a request schema, return a response schema.
- **Models** (`models/`) are pure data definitions. No logic.
- **Schemas** (`schemas/`) define the API contract. Pydantic.
- **Scrapers** (`scrapers/`) and **clients** (in `services/`) talk to external systems.

---

## Development workflow

### 1. Branching

We use a simple `main` + feature branches model:

```bash
git checkout main
git pull
git checkout -b feature/your-feature-name
```

Branch names:
- `feature/...` — new functionality
- `fix/...` — bug fix
- `docs/...` — documentation only
- `refactor/...` — no behavior change

### 2. Make your changes

Keep commits small and focused. A good commit:

```
fix: handle missing coins data gracefully

Previously the endpoint returned 500 when the coins scraper
failed. Now we log a warning and return the product with
coins.fetched=False.

Closes #42
```

Commit message format: `<type>: <subject>`. Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`.

### 3. Run the checks

Before pushing, run the same checks CI runs:

```bash
# From repo root
cd backend

# Format + lint
ruff check .
ruff format .   # optional

# Type-check
mypy app

# Tests
pytest
```

CI must pass before your PR can be merged.

### 4. Open a PR

```bash
git push -u origin feature/your-feature-name
gh pr create --fill
```

A reviewer will look at it within 1-2 days. Be ready to iterate.

---

## Testing

We use **pytest**. The test suite has 3 layers:

### Unit tests

Test a single function or class in isolation.

```python
# app/tests/test_extract_product_id.py
def test_extract_product_id_valid():
    assert extract_product_id("https://www.aliexpress.com/item/1005003091506814.html") == "1005003091506814"
```

### Service tests

Test the business logic with mocked external dependencies (AliExpress API, scraper).

```python
# app/tests/test_products.py
def test_check_with_valid_url_returns_product_info(client):
    with patch("app.services.product_service.get_aliexpress_client") as mock_ae:
        mock_ae.return_value.get_product_details = MagicMock(return_value=fake_details)
        r = client.post("/api/v1/products/check", json={"url": "..."})
        assert r.status_code == 200
```

### Smoke test (manual, against a real DB)

A standalone script that verifies the full happy path:

```bash
cd backend
. .venv/bin/activate
python3 scripts/_smoke_test_local.py
```

This is useful for verifying a fresh setup works end-to-end.

### What to test

- ✅ Every endpoint has at least one test for the happy path
- ✅ Every endpoint has at least one test for the error case
- ✅ Every service function has tests with mocked externals
- ✅ New models have at least one persistence test
- 🚫 Don't test SQLAlchemy itself
- 🚫 Don't test the AliExpress API itself (it's a black box to us)

---

## Debugging

### Logs

The app uses `loguru`. Logs go to stdout. In Docker:

```bash
docker compose logs -f backend
```

To add a debug log:

```python
from loguru import logger
logger.debug(f"variant {variant.id} price changed from {old} to {new}")
```

### Interactive debugging

Use `ipdb`:

```bash
pip install ipdb
```

```python
# In your code
import ipdb; ipdb.set_trace()
```

For Docker:

```bash
docker compose exec backend python -c "
from app.main import app
import ipdb; ipdb.set_trace()
app.run(debug=True)
"
```

### Common issues

**"aiosqlite + greenlet"** — we use **sync** SQLAlchemy by design. If you see this error, you accidentally introduced an `await` in a sync path.

**"MissingGreenlet"** — same root cause as above. Don't `await` inside a sync function.

**"AttributeError: 'NoneType' object has no attribute 'foo'"** — usually a missing relationship. Check that the relationship is loaded (use `selectinload` or `joinedload`).

**Tests pass locally but fail in CI** — usually a Python version mismatch. CI uses 3.12. If you have 3.11 or 3.13 locally, install 3.12 to match.

---

## Adding a new feature

Here's the canonical flow:

1. **Define the schema** (`app/schemas/...`).
2. **Add a service method** (`app/services/...`).
3. **Add an endpoint** (`app/api/v1/endpoints/...`).
4. **Add a model** if needed (`app/models/...`).
5. **Create a migration** (`alembic revision --autogenerate -m "..."`).
6. **Write tests** (unit + integration).
7. **Update docs** (the relevant `.md` file).
8. **Open a PR**.

---

## Code style

We use **ruff** for linting and formatting. The config is in `backend/pyproject.toml`.

Rules we care about:
- Line length: 100
- Imports sorted with isort
- No unused imports / variables
- Type hints on public functions
- Docstrings on public functions and classes

Run before committing:

```bash
ruff check . --fix
ruff format .
```

---

## Releasing

(For project maintainers.)

1. Update version in `backend/app/__init__.py`, `backend/app/core/config.py`, `docker-compose.yml`, and the README badges.
2. Update `CHANGELOG.md` with the new version's changes.
3. Commit: `chore: release v0.2.0`.
4. Tag: `git tag v0.2.0 && git push --tags`.
5. Create a GitHub release: `gh release create v0.2.0 --generate-notes`.

The CI will run on the tag and produce artifacts.
