"""Daily alert checker.

For every active price alert, check if the product's current price is at or
below the target. If so, send a notification email and mark `last_notified_at`.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from loguru import logger
from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.models.alert import PriceAlert
from app.workers.celery_app import celery_app


@celery_app.task(name="app.workers.tasks.alert_checker.check_alerts")
def check_alerts() -> dict:
    """Iterate all active alerts and notify on target hit."""
    return asyncio.run(_check_alerts_async())


async def _check_alerts_async() -> dict:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(PriceAlert).where(PriceAlert.active.is_(True))
        )
        alerts = result.scalars().all()
        logger.info(f"check_alerts: {len(alerts)} active alerts")

        sent = 0
        for alert in alerts:
            try:
                product = await db.get(type(alert).product.property.mapper.class_, alert.product_id)
                if not product or product.current_min_price is None:
                    continue
                if product.current_min_price <= alert.target_price:
                    if await _send_alert_email(alert, product):
                        alert.last_notified_at = datetime.now(timezone.utc)
                        sent += 1
            except Exception as e:
                logger.warning(f"alert {alert.id} check failed: {e}")
        await db.commit()
        return {"checked": len(alerts), "sent": sent}


async def _send_alert_email(alert: PriceAlert, product) -> bool:
    """Send the alert email via SMTP. Returns True on success."""
    if not settings.smtp_host or not settings.smtp_from:
        logger.debug("SMTP not configured, skipping email send")
        return False

    import emails  # type: ignore

    subject = f"🔔 Price drop: {product.title[:60]}"
    body = (
        f"Hi,\n\n"
        f"The product '{product.title}' just hit €{product.current_min_price:.2f}, "
        f"at or below your target of €{alert.target_price:.2f}.\n\n"
        f"👉 Grab it now: {product.affiliate_url or product.original_url}\n\n"
        f"Powered by Alicoins 🪙\n"
    )

    try:
        message = emails.html(
            html=f"<pre>{body}</pre>",
            subject=subject,
            mail_from=settings.smtp_from,
            mail_to=alert.user_email,
        )
        response = message.send(
            smtp={
                "host": settings.smtp_host,
                "port": settings.smtp_port,
                "user": settings.smtp_user,
                "password": settings.smtp_password,
                "tls": True,
            }
        )
        return bool(response)
    except Exception as e:
        logger.error(f"Failed to send alert email to {alert.user_email}: {e}")
        return False
