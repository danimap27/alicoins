"""Tests for the /products/check endpoint."""

from __future__ import annotations

from decimal import Decimal
from unittest.mock import AsyncMock, patch

import pytest


@pytest.mark.asyncio
async def test_check_rejects_invalid_url(client) -> None:
    r = await client.post("/api/v1/products/check", json={"url": "not a url"})
    assert r.status_code == 422  # pydantic validation


@pytest.mark.asyncio
async def test_check_with_valid_url_returns_product_info(client) -> None:
    # Mock the AliExpress client + scraper so we don't hit the network
    fake_details = [
        {
            "product_id": "1005003091506814",
            "product_title": "Wireless Bluetooth Earbuds Pro Max",
            "product_main_image_url": "https://ae01.alicdn.com/xyz.jpg",
            "target_sale_price": Decimal("19.99"),
            "target_original_price": Decimal("39.99"),
            "target_currency": "EUR",
            "category_id": "1234",
            "shop_id": "shop_abc",
            "shop_name": "AcmeStore",
            "product_detail_url": "https://www.aliexpress.com/item/1005003091506814.html",
        }
    ]

    with (
        patch(
            "app.services.aliexpress_client.get_aliexpress_client"
        ) as mock_ae_factory,
        patch(
            "app.scrapers.coins_extractor.get_coins_scraper"
        ) as mock_coins_factory,
    ):
        mock_ae = mock_ae_factory.return_value
        mock_ae.get_product_details = AsyncMock(return_value=fake_details)
        mock_ae.get_affiliate_link = AsyncMock(
            return_value="https://s.click.aliexpress.com/e/_abc123"
        )
        mock_ae.search_products = AsyncMock(return_value=[])

        from app.scrapers.coins_extractor import CoinsDiscount

        mock_coins = mock_coins_factory.return_value
        mock_coins.fetch = AsyncMock(
            return_value=CoinsDiscount(
                amount=Decimal("2.00"),
                percent=Decimal("10.00"),
                coins_required=100,
                fetched=True,
            )
        )

        r = await client.post(
            "/api/v1/products/check",
            json={"url": "https://www.aliexpress.com/item/1005003091506814.html"},
        )

    assert r.status_code == 200, r.text
    body = r.json()
    assert body["product"]["product_id"] == "1005003091506814"
    assert body["product"]["affiliate_url"] == "https://s.click.aliexpress.com/e/_abc123"
    assert body["product"]["coins"]["amount"] == "2.00"
    assert body["product"]["coins"]["coins_required"] == 100
    assert body["cached"] is False
