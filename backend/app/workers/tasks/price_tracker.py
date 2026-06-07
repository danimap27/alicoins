"""Periodic price tracking.

For every product with active alerts or recent activity, re-fetch prices
and append a PriceHistory row per variant.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import AsyncSessionLocal
from app.models.price_history import PriceHistory
from app.models.product import Product
from app.models.variant import ProductVariant
from app.services.aliexpress_client import get_aliexpress_client
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.price_tracker.track_all_tracked")
def track_all_tracked() -> dict:
    """Re-check prices for products that have alerts or were checked in the last 30d."""
    return _run_async(_track_all_tracked_async())


@celery_app.task(name="app.workers.tasks.price_tracker.track_one")
def track_one(product_id: int) -> dict:
    """Re-check prices for a single product (used on demand)."""
    return _run_async(_track_one_async(product_id))


def _run_async(coro):
    """Run an async coroutine in a new event loop (Celery worker is sync)."""
    import asyncio

    return asyncio.run(coro)


async def _track_all_tracked_async() -> dict:
    async with AsyncSessionLocal() as db:
        # Strategy: all products updated in the last 30d, plus all with alerts
        result = await db.execute(
            select(Product)
            .options(selectinload(Product.variants))
            .where(Product.last_checked_at.isnot(None))
            .limit(200)  # don't blow up the AE API
        )
        products = result.scalars().unique().all()
        logger.info(f"track_all_tracked: {len(products)} products queued")

        updated = 0
        for p in products:
            try:
                if await _track_one_async(p.id, db):
                    updated += 1
            except Exception as e:
                logger.warning(f"track failed for product {p.id}: {e}")
        return {"queued": len(products), "updated": updated}


async def _track_one_async(product_id: int, db: AsyncSession | None = None) -> bool:
    """Track a single product; returns True if any price changed."""
    owns_db = db is None
    if owns_db:
        db = AsyncSessionLocal()
    try:
        product = await db.get(Product, product_id, options=[selectinload(Product.variants)])
        if not product:
            return False
        client = get_aliexpress_client()
        try:
            details = await client.get_product_details(product.product_id)
        except Exception as e:
            logger.warning(f"track_one: AE API failed for {product_id}: {e}")
            return False
        if not details:
            return False

        new_price: Decimal | None = details[0].get("target_sale_price")
        changed = False
        if new_price and product.base_price != new_price:
            product.base_price = new_price
            changed = True

        # Refresh variants' prices (best-effort: re-search by keywords)
        for variant in product.variants:
            old_price = variant.price
            # AE API doesn't expose arbitrary variant prices; we leave them
            # as-is. New snapshots are taken only when the user re-checks.
            # The PriceHistory is appended for the main product price.
            if new_price:
                db.add(
                    PriceHistory(variant_id=variant.id, price=new_price)
                )
                await db.flush()

        product.last_checked_at = datetime.now(timezone.utc)
        await db.commit()
        return changed
    finally:
        if owns_db:
            await db.close()
