"""Tests for the health endpoint."""

from __future__ import annotations

import pytest


@pytest.mark.asyncio
async def test_health_returns_ok(client) -> None:
    r = await client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "version" in data


@pytest.mark.asyncio
async def test_root_returns_metadata(client) -> None:
    r = await client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert "name" in data and "version" in data and "docs" in data
