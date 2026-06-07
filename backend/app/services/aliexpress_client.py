"""Wrapper around the official AliExpress Affiliate API.

Uses `python-aliexpress-api` (https://github.com/sergioteula/python-aliexpress-api)
which is synchronous. For better concurrency in a FastAPI context we wrap
calls with `asyncio.to_thread()` so they don't block the event loop.

Provides a thin interface with retry, logging, and graceful degradation when
credentials are missing.
"""

from __future__ import annotations

import asyncio
import re
from decimal import Decimal
from typing import Any

from loguru import logger
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import settings

try:
    from aliexpress_api import AliexpressApi, models as ae_models  # type: ignore
except ImportError:  # pragma: no cover
    AliexpressApi = None  # type: ignore
    ae_models = None  # type: ignore


# Matches AliExpress product IDs and full URLs.
_AE_PRODUCT_ID_RE = re.compile(r"/item/(\d+)\.html")
_AE_ITEM_ID_RE = re.compile(r"item/(\d+)")


def extract_product_id(url_or_id: str) -> str:
    """Extract a numeric AliExpress product ID from a URL or raw ID.

    Raises:
        ValueError: if no product ID can be extracted.

    """
    url_or_id = url_or_id.strip()

    if url_or_id.isdigit() and len(url_or_id) >= 10:
        return url_or_id

    m = _AE_PRODUCT_ID_RE.search(url_or_id)
    if m:
        return m.group(1)

    m = _AE_ITEM_ID_RE.search(url_or_id)
    if m:
        return m.group(1)

    # Short links (a.aliexpress.com/_XXXXX) — return the URL itself;
    # downstream API accepts full URLs.
    if "aliexpress.com" in url_or_id:
        return url_or_id  # type: ignore[return-value]

    raise ValueError(f"Could not extract AliExpress product ID from: {url_or_id!r}")


class AliExpressClientError(Exception):
    """Raised when the AliExpress API call fails."""


class AliExpressClient:
    """Thin wrapper over the synchronous `python-aliexpress-api`."""

    def __init__(self) -> None:
        self._api: Any = None

        if not settings.has_aliexpress_credentials:
            logger.warning(
                "AliExpress credentials missing — affiliate calls will fail. "
                "Set ALIEXPRESS_APP_KEY/SECRET/TRACKING_ID in .env."
            )
            return

        if AliexpressApi is None:
            logger.error("python-aliexpress-api not installed.")
            return

        language = self._resolve_enum(ae_models.Language, settings.aliexpress_language, "EN")
        currency = self._resolve_enum(ae_models.Currency, settings.aliexpress_currency, "EUR")

        self._api = AliexpressApi(
            key=settings.aliexpress_app_key,
            secret=settings.aliexpress_app_secret,
            language=language,
            currency=currency,
            tracking_id=settings.aliexpress_tracking_id,
        )
        logger.info(
            f"AliExpress client initialised "
            f"(tracking_id={settings.aliexpress_tracking_id[:6]}***, "
            f"lang={settings.aliexpress_language}, "
            f"currency={settings.aliexpress_currency})"
        )

    @staticmethod
    def _resolve_enum(enum_cls: Any, name: str, default: str) -> Any:
        try:
            return getattr(enum_cls, name.upper())
        except AttributeError:
            logger.warning(f"Unknown enum value {name!r} for {enum_cls}, using {default!r}")
            return getattr(enum_cls, default)

    def _require_api(self) -> Any:
        if self._api is None:
            raise AliExpressClientError(
                "AliExpress API client not available (missing credentials or package)."
            )
        return self._api

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def get_product_details(
        self, product_ids: str | list[str], country: str | None = None
    ) -> list[dict[str, Any]]:
        """Fetch product details via the official affiliate API (sync)."""
        api = self._require_api()
        ids = [product_ids] if isinstance(product_ids, str) else product_ids
        products = api.get_products_details(
            product_ids=ids,
            country=country or settings.aliexpress_ship_to_country,
        )
        return [self._product_to_dict(p) for p in products]

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def get_affiliate_link(self, url: str, link_type: str = "NORMAL") -> str:
        """Convert an AliExpress product URL into an affiliate link."""
        api = self._require_api()
        link_type_enum = self._resolve_enum(
            getattr(ae_models, "LinkType", object), link_type, "NORMAL"
        )
        result = api.get_affiliate_links(links=url, link_type=link_type_enum)
        if not result:
            raise AliExpressClientError(f"No affiliate link returned for {url!r}")
        return result[0].promotion_link

    @retry(
        retry=retry_if_exception_type(Exception),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def search_products(
        self,
        keywords: str,
        max_sale_price: int | None = None,
        page_size: int = 20,
        ship_to_country: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search the AliExpress catalog by keywords."""
        api = self._require_api()
        response = api.get_products(
            keywords=keywords,
            max_sale_price=max_sale_price,
            page_size=page_size,
            ship_to_country=ship_to_country or settings.aliexpress_ship_to_country,
        )
        return [self._product_to_dict(p) for p in response.products]

    @staticmethod
    def _product_to_dict(p: Any) -> dict[str, Any]:
        price_cents = getattr(p, "target_sale_price", None)
        original_cents = getattr(p, "target_original_price", None)
        return {
            "product_id": str(getattr(p, "product_id", "")),
            "product_title": getattr(p, "product_title", ""),
            "product_main_image_url": getattr(p, "product_main_image_url", None),
            "target_sale_price": (
                Decimal(price_cents) / Decimal("100") if price_cents is not None else None
            ),
            "target_original_price": (
                Decimal(original_cents) / Decimal("100")
                if original_cents is not None
                else None
            ),
            "target_currency": getattr(p, "target_currency", settings.aliexpress_currency),
            "category_id": getattr(p, "category_id", None),
            "shop_id": getattr(p, "shop_id", None),
            "shop_name": getattr(p, "shop_name", None),
            "evaluate_rate": getattr(p, "evaluate_rate", None),
            "product_detail_url": getattr(p, "product_detail_url", None),
        }


# Singleton
_client: AliExpressClient | None = None


def get_aliexpress_client() -> AliExpressClient:
    global _client
    if _client is None:
        _client = AliExpressClient()
    return _client


# ─── Async wrappers (use from async contexts) ──────────────────────
async def async_get_product_details(*args, **kwargs):
    return await asyncio.to_thread(get_aliexpress_client().get_product_details, *args, **kwargs)


async def async_get_affiliate_link(*args, **kwargs):
    return await asyncio.to_thread(get_aliexpress_client().get_affiliate_link, *args, **kwargs)


async def async_search_products(*args, **kwargs):
    return await asyncio.to_thread(get_aliexpress_client().search_products, *args, **kwargs)
