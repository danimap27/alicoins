"""POST /products/check — main endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.logging import logger
from app.schemas.product import ProductCheckRequest, ProductCheckResponse
from app.services.aliexpress_client import AliExpressClientError
from app.services.product_service import get_product_service

router = APIRouter(prefix="/products", tags=["products"])


@router.post(
    "/check",
    response_model=ProductCheckResponse,
    summary="Process an AliExpress product URL",
    description=(
        "Given an AliExpress product URL, return:\n"
        "- Full product details\n"
        "- The maximum AliExpress Coins discount applicable\n"
        "- Affiliate link (your tracking ID baked in)\n"
        "- Other sellers offering the same product, sorted by total price"
    ),
    status_code=status.HTTP_200_OK,
)
def check_product(
    payload: ProductCheckRequest,
    db: Session = Depends(get_db),
) -> ProductCheckResponse:
    service = get_product_service()
    try:
        return service.check(db, payload)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))
    except AliExpressClientError as e:
        logger.error(f"AliExpress API error: {e}")
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY,
            f"AliExpress upstream error: {e}",
        )
