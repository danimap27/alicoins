"""Price-alert schemas."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class AlertCreate(BaseModel):
    product_id: int
    user_email: EmailStr
    target_price: Decimal = Field(..., gt=0)


class AlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    user_email: str
    target_price: Decimal
    active: bool
    last_notified_at: datetime | None
    created_at: datetime
