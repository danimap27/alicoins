#!/usr/bin/env bash
# Apply all pending migrations.
# Usage: ./scripts/init_db.sh

set -euo pipefail

cd "$(dirname "$0")/.."

echo "▶ Running alembic upgrade head..."
alembic upgrade head
echo "✓ Migrations applied"
