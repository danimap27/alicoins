"""Tests for product-ID extraction."""

from __future__ import annotations

import pytest

from app.services.aliexpress_client import extract_product_id


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("1005003091506814", "1005003091506814"),
        (
            "https://www.aliexpress.com/item/1005003091506814.html",
            "1005003091506814",
        ),
        ("https://aliexpress.com/item/1005003091506814.html", "1005003091506814"),
        ("https://m.aliexpress.com/item/1234567890.html", "1234567890"),
        ("aliexpress.com/item/12345.html", "12345"),
        # short link → return the URL itself (the API endpoint accepts full URLs)
        ("https://a.aliexpress.com/_mP0vBQ0", "https://a.aliexpress.com/_mP0vBQ0"),
    ],
)
def test_extract_product_id_valid(raw: str, expected: str) -> None:
    assert extract_product_id(raw) == expected


@pytest.mark.parametrize("raw", ["", "not a url", "https://example.com/foo", "abc"])
def test_extract_product_id_invalid(raw: str) -> None:
    with pytest.raises(ValueError):
        extract_product_id(raw)
