"""Quick smoke test against the live AliExpress API.

Run with:
    python -m scripts.smoke_test
"""

from __future__ import annotations

import asyncio
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.aliexpress_client import (  # noqa: E402
    extract_product_id,
    get_aliexpress_client,
)


async def main() -> None:
    if not os.environ.get("ALIEXPRESS_APP_KEY"):
        print("⚠ Set ALIEXPRESS_APP_KEY/SECRET/TRACKING_ID before running this.")
        sys.exit(1)

    url = "https://www.aliexpress.com/item/1005003091506814.html"
    product_id = extract_product_id(url)
    print(f"Product ID: {product_id}")

    client = get_aliexpress_client()
    print("→ Fetching product details…")
    details = await client.get_product_details(product_id)
    for d in details:
        print(f"  {d['product_title']!r} → €{d['target_sale_price']}")

    print("→ Generating affiliate link…")
    link = await client.get_affiliate_link(url)
    print(f"  Affiliate: {link}")


if __name__ == "__main__":
    asyncio.run(main())
