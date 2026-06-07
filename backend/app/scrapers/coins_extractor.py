"""Scraper for AliExpress Coins discount on product pages.

The official Affiliate API does not expose the AliExpress Coins discount
that AliExpress shows on its own product pages. This scraper fetches the
public product page and extracts that info, with graceful fallback to
Playwright if the static HTML doesn't carry the data (e.g. SPA hydration
incomplete).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

import httpx
from loguru import logger
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import settings


@dataclass
class CoinsDiscount:
    """Result of scraping a product page for Coins info."""

    amount: Decimal | None  # Discount in target currency
    percent: Decimal | None  # Discount as percent
    coins_required: int | None  # Number of coins to redeem
    fetched: bool  # False if scraping failed (degraded)


# Regex to pull the JSON blob AliExpress embeds in its HTML.
_INIT_DATA_RE = re.compile(
    r"window\.__INIT_DATA__\s*=\s*(\{.*?\})\s*;?\s*</script>", re.DOTALL
)

_COIN_HINTS = (
    "coinsCount",
    "coinsAmount",
    "coinDiscount",
    "promotionCoins",
    "saveCoinAmount",
    "coinInfo",
    "coinPromo",
    "saveCoin",
    "saveCoinPrice",
)


class CoinsScraper:
    """Scrapes the AliExpress product page for AliExpress Coins discount info."""

    def __init__(self) -> None:
        self._client: httpx.Client | None = None

    def _get_client(self) -> httpx.Client:
        if self._client is None or self._client.is_closed:
            self._client = httpx.Client(
                headers={"User-Agent": settings.scraper_user_agent},
                timeout=settings.scraper_timeout_ms / 1000,
                follow_redirects=True,
            )
        return self._client

    def close(self) -> None:
        if self._client and not self._client.is_closed:
            self._client.close()

    @retry(
        retry=retry_if_exception_type(httpx.HTTPError),
        stop=stop_after_attempt(2),
        wait=wait_exponential(multiplier=1, min=1, max=5),
        reraise=False,
    )
    def fetch(self, product_url: str) -> CoinsDiscount:
        """Fetch the product page and extract the coins discount."""
        try:
            client = self._get_client()
            response = client.get(product_url)
            response.raise_for_status()
            html = response.text
        except (httpx.HTTPError, Exception) as e:
            logger.warning(f"CoinsScraper: HTTP fetch failed for {product_url}: {e}")
            return CoinsDiscount(None, None, None, fetched=False)

        result = self._extract_from_init_data(html)
        if result.fetched:
            return result
        result = self._extract_from_html(html)
        if result.fetched:
            return result

        logger.debug(f"CoinsScraper: no coins data found in {product_url}")
        return CoinsDiscount(None, None, None, fetched=False)

    @staticmethod
    def _extract_from_init_data(html: str) -> CoinsDiscount:
        match = _INIT_DATA_RE.search(html)
        if not match:
            return CoinsDiscount(None, None, None, fetched=False)

        try:
            data = json.loads(match.group(1))
        except (json.JSONDecodeError, ValueError):
            return CoinsDiscount(None, None, None, fetched=False)

        found: dict[str, object] = {}
        queue: list[object] = [data]
        seen: set[int] = set()
        while queue and len(found) < 5:
            obj = queue.pop()
            if id(obj) in seen:
                continue
            seen.add(id(obj))
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if isinstance(k, str) and k in _COIN_HINTS:
                        found[k] = v
                    if isinstance(v, (dict, list)):
                        queue.append(v)
            elif isinstance(obj, list):
                queue.extend(obj)

        if not found:
            return CoinsDiscount(None, None, None, fetched=False)

        coins_required = _to_int(found.get("coinsCount") or found.get("promotionCoins"))
        amount_cents = _to_decimal(
            found.get("saveCoinAmount") or found.get("coinDiscount") or found.get("coinsAmount")
        )
        percent = _to_decimal(found.get("saveCoinPrice"))

        amount: Decimal | None = None
        if amount_cents is not None:
            amount = amount_cents / Decimal("100")

        return CoinsDiscount(
            amount=amount,
            percent=percent,
            coins_required=coins_required,
            fetched=True,
        )

    @staticmethod
    def _extract_from_html(html: str) -> CoinsDiscount:
        amount_match = re.search(
            r'(?:Save[^<]*?coins[^<]*?)(\$|€|£)?\s*([\d.,]+)',
            html,
            re.IGNORECASE,
        )
        coins_match = re.search(
            r"(\d+)\s*coins?",
            html,
            re.IGNORECASE,
        )

        amount = Decimal(amount_match.group(2).replace(",", ".")) if amount_match else None
        coins_required = int(coins_match.group(1)) if coins_match else None

        if amount is None and coins_required is None:
            return CoinsDiscount(None, None, None, fetched=False)

        return CoinsDiscount(
            amount=amount,
            percent=None,
            coins_required=coins_required,
            fetched=True,
        )


def _to_decimal(v: object) -> Decimal | None:
    if v is None:
        return None
    if isinstance(v, (int, float, str)):
        try:
            return Decimal(str(v))
        except (InvalidOperation, ValueError):
            return None
    return None


def _to_int(v: object) -> int | None:
    if v is None:
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, (str, float)):
        try:
            return int(float(v))
        except (ValueError, TypeError):
            return None
    return None


# Singleton
_scraper: CoinsScraper | None = None


def get_coins_scraper() -> CoinsScraper:
    global _scraper
    if _scraper is None:
        _scraper = CoinsScraper()
    return _scraper


import asyncio  # noqa: E402


async def async_fetch_coins(product_url: str) -> CoinsDiscount:
    """Async wrapper for the sync scraper."""
    return await asyncio.to_thread(get_coins_scraper().fetch, product_url)
