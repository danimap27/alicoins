"""Orchestrates the product lookup flow: API + scraper + DB (sync)."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from decimal import Decimal

from loguru import logger
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.product import Product
from app.models.seller import Seller
from app.models.variant import ProductVariant
from app.schemas.product import (
    CoinsInfo,
    ProductCheckRequest,
    ProductCheckResponse,
    ProductInfo,
    SellerInfo,
    VariantInfo,
)
from app.scrapers.coins_extractor import get_coins_scraper
from app.services.aliexpress_client import (
    AliExpressClientError,
    extract_product_id,
    get_aliexpress_client,
)


# Cache freshness: 6 hours
CACHE_TTL = 6 * 3600


class ProductService:
    """Business logic for the POST /products/check endpoint."""

    def __init__(self) -> None:
        self.ae = get_aliexpress_client()
        self.coins = get_coins_scraper()

    def check(self, db: Session, req: ProductCheckRequest) -> ProductCheckResponse:
        """Resolve an AliExpress product URL to a fully-enriched result."""
        t0 = datetime.now(timezone.utc)
        try:
            product_id = extract_product_id(str(req.url))
        except ValueError as e:
            raise ValueError(str(e)) from e

        # 1. Try cache
        product = self._get_cached(db, product_id)
        if product and product.last_checked_at:
            last_checked = product.last_checked_at
            if last_checked.tzinfo is None:
                last_checked = last_checked.replace(tzinfo=timezone.utc)
            age = (datetime.now(timezone.utc) - last_checked).total_seconds()
            if age < CACHE_TTL:
                logger.info(f"Cache hit for {product_id} (age={age:.0f}s)")
                response = self._build_response(db, product, cached=True)
                response.fetch_duration_ms = int(
                    (datetime.now(timezone.utc) - t0).total_seconds() * 1000
                )
                return response

        # 2. Fetch fresh
        product = self._fetch_and_persist(db, product_id, str(req.url), req)
        response = self._build_response(db, product, cached=False)
        response.fetch_duration_ms = int(
            (datetime.now(timezone.utc) - t0).total_seconds() * 1000
        )
        return response

    # ─── Internal ──────────────────────────────────────────────────
    def _get_cached(self, db: Session, product_id: str) -> Product | None:
        return (
            db.query(Product)
            .options(selectinload(Product.variants).selectinload(ProductVariant.seller))
            .filter(Product.product_id == product_id)
            .one_or_none()
        )

    def _fetch_and_persist(
        self, db: Session, product_id: str, original_url: str, req: ProductCheckRequest
    ) -> Product:
        """Hit AliExpress API + scraper, persist to DB, return updated Product."""
        # 1) Affiliate API → product details
        try:
            details = self.ae.get_product_details(
                product_ids=product_id,
                country=req.ship_to_country,
            )
        except AliExpressClientError as e:
            logger.error(f"AliExpress API failed for {product_id}: {e}")
            details = []

        if not details:
            raise AliExpressClientError(f"No product details returned for {product_id}")

        primary = details[0]

        # 2) Affiliate link for the original URL
        try:
            affiliate_url = self.ae.get_affiliate_link(original_url)
        except AliExpressClientError as e:
            logger.warning(f"Could not get affiliate link for {original_url}: {e}")
            affiliate_url = None

        # 3) Coins discount via scraper
        coins = self.coins.fetch(original_url)
        coins_info = CoinsInfo(
            amount=coins.amount,
            percent=coins.percent,
            coins_required=coins.coins_required,
            fetched=coins.fetched,
        )

        # 4) Variants (other sellers) via keyword search
        variants_data: list[dict] = []
        if req.fetch_variants and primary.get("product_title"):
            try:
                keywords = _extract_keywords(primary["product_title"])
                if keywords:
                    max_price_cents = int(
                        (primary.get("target_sale_price") or Decimal("9999")) * 100 * 2
                    )
                    candidates = self.ae.search_products(
                        keywords=keywords,
                        max_sale_price=max_price_cents,
                        page_size=20,
                    )
                    variants_data = [
                        c
                        for c in candidates
                        if c.get("product_id") != product_id
                        and c.get("product_detail_url")
                    ]
            except AliExpressClientError as e:
                logger.warning(f"Variant search failed: {e}")

        # 5) Persist
        product = self._get_cached(db, product_id)
        if product is None:
            product = Product(
                product_id=product_id,
                title=primary.get("product_title", ""),
                image_url=primary.get("product_main_image_url"),
                category_id=str(primary.get("category_id") or ""),
                original_url=original_url,
            )
            db.add(product)
            db.flush()

        product.title = primary.get("product_title", product.title)
        product.image_url = primary.get("product_main_image_url") or product.image_url
        product.category_id = str(primary.get("category_id") or product.category_id or "")
        product.base_price = primary.get("target_sale_price")
        product.affiliate_url = affiliate_url or product.affiliate_url
        product.coins_discount_amount = coins.amount
        product.coins_discount_pct = coins.percent
        product.coins_required = coins.coins_required
        product.last_checked_at = datetime.now(timezone.utc)

        # 6) Update variants
        if variants_data:
            product.current_min_price = product.base_price
            product.current_min_seller_id = None

            for v in variants_data:
                seller = self._get_or_create_seller(
                    db, seller_id=str(v.get("shop_id") or "unknown"), name=v.get("shop_name")
                )
                price = v["target_sale_price"] or Decimal("0")
                total_price = price  # shipping_price defaults to 0

                # Try to get affiliate link for this variant
                affiliate = None
                try:
                    affiliate = self.ae.get_affiliate_link(v["product_detail_url"])
                except AliExpressClientError:
                    pass

                # Upsert
                existing = (
                    db.query(ProductVariant)
                    .filter(
                        ProductVariant.product_id == product.id,
                        ProductVariant.seller_id == seller.id,
                        ProductVariant.variant_url == v["product_detail_url"],
                    )
                    .one_or_none()
                )
                if existing:
                    existing.price = v["target_sale_price"] or existing.price
                    existing.total_price = existing.price + existing.shipping_price
                    existing.affiliate_url = affiliate or existing.affiliate_url
                    existing.in_stock = True
                    existing.last_seen_at = datetime.now(timezone.utc)
                else:
                    new_variant = ProductVariant(
                        product_id=product.id,
                        seller_id=seller.id,
                        variant_url=v["product_detail_url"],
                        price=price,
                        shipping_price=Decimal("0.00"),
                        total_price=total_price,
                        affiliate_url=affiliate,
                        in_stock=True,
                    )
                    db.add(new_variant)

                if v["target_sale_price"] and (
                    product.current_min_price is None
                    or v["target_sale_price"] < product.current_min_price
                ):
                    product.current_min_price = v["target_sale_price"]
                    product.current_min_seller_id = seller.id

        db.commit()
        db.refresh(product)
        return product

    def _get_or_create_seller(
        self, db: Session, seller_id: str, name: str | None
    ) -> Seller:
        seller = (
            db.query(Seller).filter(Seller.seller_id == seller_id).one_or_none()
        )
        if seller is None:
            seller = Seller(
                seller_id=seller_id,
                name=name,
                store_url=f"https://www.aliexpress.com/store/{seller_id}",
            )
            db.add(seller)
            db.flush()
        elif name and not seller.name:
            seller.name = name
        return seller

    def _build_response(
        self, db: Session, product: Product, cached: bool
    ) -> ProductCheckResponse:
        if not product.variants:
            db.refresh(product, attribute_names=["variants"])

        variants_sorted = sorted(
            product.variants,
            key=lambda v: v.total_price if v.total_price else Decimal("9999"),
        )

        best = variants_sorted[0] if variants_sorted else None

        best_variant_info: VariantInfo | None = None
        if best:
            best_variant_info = VariantInfo(
                id=best.id,
                seller=SellerInfo.model_validate(best.seller),
                variant_url=best.variant_url,
                price=best.price,
                shipping_price=best.shipping_price,
                total_price=best.total_price,
                coins_discount_amount=best.coins_discount_amount,
                affiliate_url=best.affiliate_url,
                in_stock=best.in_stock,
            )

        product_info = ProductInfo(
            id=product.id,
            product_id=product.product_id,
            title=product.title,
            image_url=product.image_url,
            category_id=product.category_id,
            original_url=product.original_url,
            affiliate_url=product.affiliate_url,
            base_price=product.base_price,
            current_min_price=product.current_min_price,
            current_min_seller_id=product.current_min_seller_id,
            coins=CoinsInfo(
                amount=product.coins_discount_amount,
                percent=product.coins_discount_pct,
                coins_required=product.coins_required,
                fetched=product.coins_discount_amount is not None,
            ),
            best_variant=best_variant_info,
            variants=[
                VariantInfo(
                    id=v.id,
                    seller=SellerInfo.model_validate(v.seller),
                    variant_url=v.variant_url,
                    price=v.price,
                    shipping_price=v.shipping_price,
                    total_price=v.total_price,
                    coins_discount_amount=v.coins_discount_amount,
                    affiliate_url=v.affiliate_url,
                    in_stock=v.in_stock,
                )
                for v in variants_sorted
            ],
            last_checked_at=product.last_checked_at,
            created_at=product.created_at,
        )

        return ProductCheckResponse(product=product_info, cached=cached)


def _extract_keywords(title: str, max_words: int = 6) -> str:
    """Pick the most discriminative words from a product title for search."""
    stop = {
        "the", "a", "an", "and", "or", "of", "for", "with", "to", "in", "on",
        "new", "free", "shipping", "hot", "sale", "2024", "2025", "2026",
    }
    words = re.findall(r"[A-Za-z0-9]+", title.lower())
    meaningful = [w for w in words if w not in stop and len(w) >= 3]
    return " ".join(meaningful[:max_words])


def get_product_service() -> ProductService:
    return ProductService()
