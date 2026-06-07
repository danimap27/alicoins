"""Click-tracking redirect endpoint (Fase 4).

This is the URL we expose to the user. We log the click, then 302-redirect
to the actual affiliate URL. This is what allows us to estimate conversion
rates even before the AliExpress affiliate dashboard updates.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import settings
from app.models.click import ClickEvent
from app.models.variant import ProductVariant
from app.schemas.click import ClickRedirectResponse

router = APIRouter(prefix="/r", tags=["redirect"])


@router.get(
    "/{variant_id}",
    summary="Click-tracking redirect to AliExpress affiliate URL",
    response_class=RedirectResponse,
    status_code=status.HTTP_302_FOUND,
)
def redirect_to_aliexpress(
    variant_id: int,
    request: Request,
    db: Session = Depends(get_db),
) -> RedirectResponse:
    variant = db.get(ProductVariant, variant_id)
    if variant is None or not variant.affiliate_url:
        return RedirectResponse(url=settings.frontend_base_url, status_code=302)

    # Log the click
    ip = (request.headers.get("x-forwarded-for") or request.client.host or "").split(",")[0].strip()
    ip_hash = (
        hashlib.sha256(f"{ip}{settings.click_id_salt}".encode()).hexdigest()[:32]
        if ip
        else None
    )
    click = ClickEvent(
        product_id=variant.product_id,
        variant_id=variant.id,
        ip_hash=ip_hash,
        user_agent=request.headers.get("user-agent", "")[:500],
        referer=request.headers.get("referer", "")[:500],
        country=request.headers.get("cf-ipcountry") or request.headers.get("x-vercel-ip-country"),
        clicked_at=datetime.now(timezone.utc),
    )
    db.add(click)
    db.commit()

    return RedirectResponse(url=variant.affiliate_url, status_code=302)


@router.get(
    "/{variant_id}/target",
    response_model=ClickRedirectResponse,
    summary="Get the redirect target URL (and log a click)",
)
def get_redirect_target(
    variant_id: int,
    db: Session = Depends(get_db),
) -> ClickRedirectResponse:
    variant = db.get(ProductVariant, variant_id)
    if variant is None or not variant.affiliate_url:
        return ClickRedirectResponse(redirect_url=settings.frontend_base_url, click_id=0)

    click = ClickEvent(
        product_id=variant.product_id,
        variant_id=variant.id,
        clicked_at=datetime.now(timezone.utc),
    )
    db.add(click)
    db.commit()
    db.refresh(click)
    return ClickRedirectResponse(redirect_url=variant.affiliate_url, click_id=click.id)
