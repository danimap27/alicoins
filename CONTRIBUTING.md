# Contributing to Alicoins

First off, thank you for considering contributing! 🪙

Alicoins is an open-source project and we welcome contributions of all kinds: bug reports, feature requests, documentation improvements, code changes, and tests.

## Table of contents

- [Code of conduct](#code-of-conduct)
- [How can I contribute?](#how-can-i-contribute)
- [Reporting bugs](#reporting-bugs)
- [Suggesting features](#suggesting-features)
- [Your first code contribution](#your-first-code-contribution)
- [Pull request process](#pull-request-process)
- [Style guide](#style-guide)

---

## Code of conduct

This project and everyone participating in it is governed by our [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code. Please report unacceptable behavior to the maintainers.

(Coming soon — for now: be kind, assume good faith, focus on the work.)

---

## How can I contribute?

There are many ways to contribute, even without writing code:

- 🐛 **Report a bug** — open an issue with the `bug` label
- 💡 **Suggest a feature** — open an issue with the `enhancement` label
- 📖 **Improve docs** — even fixing typos is valuable
- 🧪 **Test the app** — try it with real AliExpress products and tell us what breaks
- 💬 **Help others** — answer questions in [Discussions](https://github.com/danimap27/alicoins/discussions)
- ⭐ **Star the repo** — helps others discover it
- 🐦 **Tweet about it** — `@danimap27` would love to see it

---

## Reporting bugs

Before opening a bug report, please:

1. **Search existing issues** — your bug might already be reported
2. **Try the latest version** — your bug might be fixed already
3. **Check the docs** — your "bug" might be expected behavior

When opening a bug report, include:

- **Clear title** (e.g. "Coins scraper returns empty for wireless earbuds")
- **Steps to reproduce** (the URL you tried, the request you made, etc.)
- **Expected behavior** (what you thought would happen)
- **Actual behavior** (what actually happened)
- **Environment** (Python version, OS, Docker version, etc.)
- **Logs** (the relevant `docker compose logs backend` output, redacted)
- **Screenshots** (if applicable)

Use the bug report template when opening the issue.

---

## Suggesting features

We love feature ideas! When suggesting:

1. **Check the [ROADMAP](docs/ROADMAP.md)** — your idea might already be planned
2. **Search existing issues** — might be already requested
3. **Describe the use case** — not just "I want X" but "I want X so I can do Y"
4. **Consider the scope** — would this be useful to 10 users or 1000?

Use the feature request template.

---

## Your first code contribution

New to the project? Look for issues labeled `good first issue` or `help wanted`. These are scoped, well-defined tasks that are good for newcomers.

If you've never contributed to an open-source project before, [this guide](https://opensource.guide/how-to-contribute/) is excellent.

---

## Pull request process

### 1. Set up your dev environment

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) for full setup. TL;DR:

```bash
git clone https://github.com/danimap27/alicoins.git
cd alicoins
python3.12 -m venv .venv
source .venv/bin/activate
cd backend && pip install -r requirements.txt
```

### 2. Create a branch

```bash
git checkout -b feature/my-cool-feature
```

### 3. Make your changes

Follow the [style guide](#style-guide). Write tests. Update docs.

### 4. Run the checks locally

```bash
cd backend
ruff check .
ruff format .
mypy app
pytest
```

All must pass. If you add a new dependency, add it to `requirements.txt` with a pinned version.

### 5. Commit with a clear message

```bash
git commit -m "feat: add variant search by image similarity"
```

Commit message format: `<type>: <subject>`. Types:
- `feat` — new feature
- `fix` — bug fix
- `docs` — documentation only
- `refactor` — no behavior change
- `test` — adding tests
- `chore` — maintenance (deps, build, etc.)

### 6. Push and open a PR

```bash
git push -u origin feature/my-cool-feature
gh pr create --fill
```

The PR template will guide you. A reviewer will be assigned within 1-2 days.

### 7. Iterate

The reviewer might request changes. Address them and push again. Once approved, your PR is merged. 🎉

---

## Style guide

### Python

- **PEP 8** (with line length 100)
- **Type hints** on public functions
- **Docstrings** on public functions and classes (Google style preferred)
- **No unused imports** (ruff will catch them)
- **Use f-strings**, not `%` or `.format()`
- **Use `pathlib.Path`** instead of `os.path` when possible
- **Prefer `Optional[X]` over `X | None`** in type hints if Python <3.10 compatibility is needed (we target 3.12, so either is fine)

Example:

```python
from typing import Optional
from decimal import Decimal


def calculate_discount(base_price: Decimal, percent: float) -> Optional[Decimal]:
    """Apply a percentage discount to a base price.

    Args:
        base_price: The original price.
        percent: Discount as a percentage (e.g. 10 for 10% off).

    Returns:
        The discounted price, or None if percent is negative.

    """
    if percent < 0:
        return None
    return base_price * (Decimal("1") - Decimal(percent) / Decimal("100"))
```

### JavaScript (frontend)

- **ES2020+** (no IE)
- **No frameworks** in the MVP; vanilla JS
- **Use `const` by default**, `let` only when reassignment is needed
- **Use template literals** instead of string concatenation
- **Comment the "why"**, not the "what"

### Markdown

- One sentence per line (makes diffs cleaner)
- Use ATX headings (`#` not `===`)
- Use fenced code blocks with language hints (```python not just ```)
- Use reference-style links for repeated URLs

### Git

- **One feature per PR** (don't mix refactoring with features)
- **Squash commits** if your PR has 5+ "WIP" commits
- **Rebase before pushing** to keep history clean
- **Don't commit secrets**, dependencies, or generated files (all in `.gitignore`)

---

## Project structure (for contributors)

```
alicoins/
├── backend/                # FastAPI + SQLAlchemy + Celery
│   ├── app/
│   │   ├── api/v1/         # HTTP routes
│   │   ├── core/           # config, db, logging
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # business logic
│   │   ├── scrapers/       # external data extraction
│   │   └── workers/        # Celery tasks
│   ├── alembic/            # migrations
│   └── tests/              # pytest
├── frontend/web/           # HTML+JS frontend
├── docs/                   # documentation
└── .github/workflows/      # CI
```

Each directory has a `__init__.py` (or its equivalent) with a docstring. Read them to understand the conventions.

---

## License

By contributing, you agree that your contributions will be licensed under the [MIT License](LICENSE).

---

## Questions?

- Open a [Discussion](https://github.com/danimap27/alicoins/discussions)
- Comment on a related issue
- Tag `@danimap27` in your PR

We're friendly. Don't hesitate to ask.
