"""Smoke test: verify the full /products/check flow with mocked clients."""

import os
import sys
from decimal import Decimal
from unittest.mock import patch, MagicMock

os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/alicoins_smoke.db")
os.environ.setdefault("APP_ENV", "test")

# Clean previous test DB
try:
    os.remove("/tmp/alicoins_smoke.db")
except FileNotFoundError:
    pass

# Add backend/ to sys.path so `from app...` works
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging

logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


def main() -> None:
    from app.core.database import init_db, SessionLocal
    from app.services.product_service import get_product_service
    from app.schemas.product import ProductCheckRequest
    from app.scrapers.coins_extractor import CoinsDiscount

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
    fake_client = MagicMock()
    fake_client.get_product_details = MagicMock(return_value=fake_details)
    fake_client.get_affiliate_link = MagicMock(
        return_value="https://s.click.aliexpress.com/e/_abc"
    )
    fake_client.search_products = MagicMock(return_value=[])

    fake_coins = MagicMock()
    fake_coins.fetch = MagicMock(
        return_value=CoinsDiscount(
            amount=Decimal("2.00"),
            percent=Decimal("10.00"),
            coins_required=100,
            fetched=True,
        )
    )

    init_db()
    with (
        patch("app.services.product_service.get_aliexpress_client", return_value=fake_client),
        patch("app.services.product_service.get_coins_scraper", return_value=fake_coins),
    ):
        service = get_product_service()
        req = ProductCheckRequest(
            url="https://www.aliexpress.com/item/1005003091506814.html",
            fetch_variants=False,
        )
        with SessionLocal() as db:
            response = service.check(db, req)
        print(f"\n=== ProductCheckResponse ===")
        print(f"  product.product_id: {response.product.product_id}")
        print(f"  product.title: {response.product.title}")
        print(f"  product.base_price: {response.product.base_price}")
        print(f"  product.coins.amount: {response.product.coins.amount}")
        print(f"  product.coins.percent: {response.product.coins.percent}")
        print(f"  product.coins.coins_required: {response.product.coins.coins_required}")
        print(f"  product.coins.fetched: {response.product.coins.fetched}")
        print(f"  product.affiliate_url: {response.product.affiliate_url}")
        print(f"  product.current_min_price: {response.product.current_min_price}")
        print(f"  cached: {response.cached}")
        print(f"  fetch_duration_ms: {response.fetch_duration_ms}")

        # 2nd call: should hit cache
        print("\n=== 2nd call (cache hit) ===")
        with SessionLocal() as db:
            response2 = service.check(db, req)
        print(f"  cached: {response2.cached}")
        print(f"  product.id (same?): {response2.product.id == response.product.id}")

    # Extract product-id
    from app.services.aliexpress_client import extract_product_id
    print("\n=== extract_product_id unit tests ===")
    cases = [
        "1005003091506814",
        "https://www.aliexpress.com/item/1005003091506814.html",
        "https://m.aliexpress.com/item/12345.html",
    ]
    for c in cases:
        print(f"  {c!r:60} → {extract_product_id(c)}")

    print("\n✅ All smoke tests passed")


main()
