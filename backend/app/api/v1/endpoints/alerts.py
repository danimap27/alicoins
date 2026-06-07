"""Price alert endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.alert import PriceAlert
from app.models.product import Product
from app.schemas.alert import AlertCreate, AlertOut

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.post(
    "",
    response_model=AlertOut,
    status_code=status.HTTP_201_CREATED,
    summary="Subscribe to a price alert",
)
def create_alert(
    payload: AlertCreate,
    db: Session = Depends(get_db),
) -> AlertOut:
    product = db.get(Product, payload.product_id)
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Product not found")

    alert = PriceAlert(
        product_id=payload.product_id,
        user_email=payload.user_email,
        target_price=payload.target_price,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)
    return AlertOut.model_validate(alert)


@router.get(
    "/by-email/{email}",
    response_model=list[AlertOut],
    summary="List a user's alerts",
)
def list_user_alerts(
    email: str,
    db: Session = Depends(get_db),
) -> list[AlertOut]:
    result = db.execute(
        select(PriceAlert).where(PriceAlert.user_email == email).order_by(PriceAlert.created_at.desc())
    )
    alerts = result.scalars().all()
    return [AlertOut.model_validate(a) for a in alerts]


@router.delete(
    "/{alert_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Cancel an alert",
)
def delete_alert(
    alert_id: int,
    db: Session = Depends(get_db),
) -> Response:
    alert = db.get(PriceAlert, alert_id)
    if alert is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Alert not found")
    db.delete(alert)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
