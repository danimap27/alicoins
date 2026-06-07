"""Product-related Pydantic schemas."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ProductCheckRequest(BaseModel):
    """Body of POST /products/check."""

    url: HttpUrl = Field(..., description="AliExpress product URL")
    ship_to_country: str | None = Field(
        default=None, description="Override default ship-to country (e.g. ES, US, FR)"
    )
    fetch_variants: bool = Field(
        default=True, description="Whether to search for same product in other sellers"
    )


class CoinsInfo(BaseModel):
    """AliExpress Coins discount applied to this product."""

    amount: Decimal | None = Field(default=None, description="Discount amount in target currency")
    percent: Decimal | None = Field(default=None, description="Discount as percentage")
    coins_required: int | None = Field(default=None, description="AliExpress coins needed to redeem")
    fetched: bool = Field(default=True, description="False if scraper failed (degraded)")


class SellerInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    seller_id: str
    name: str | None
    rating: Decimal | None
    store_url: str | None


class VariantInfo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    seller: SellerInfo
    variant_url: str
    price: Decimal
    shipping_price: Decimal
    total_price: Decimal
    coins_discount_amount: Decimal | None
    affiliate_url: str | None
    in_stock: bool


class ProductInfo(BaseModel):
    """Result returned to the frontend."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: str
    title: str
    image_url: str | None
    category_id: str | None
    original_url: str
    affiliate_url: str | None

    base_price: Decimal | None
    current_min_price: Decimal | None
    current_min_seller_id: int | None

    coins: CoinsInfo

    best_variant: VariantInfo | None = Field(
        default=None,
        description="The cheapest available variant (other-seller or original).",
    )
    variants: list[VariantInfo] = Field(
        default_factory=list,
        description="All known variants, ordered by total_price ascending.",
    )

    last_checked_at: datetime | None
    created_at: datetime


class ProductCheckResponse(BaseModel):
    """Response of POST /products/check."""

    product: ProductInfo
    cached: bool = Field(
        default=False,
        description="True if served from cache, False if freshly fetched from AliExpress.",
    )
    fetch_duration_ms: int | None = None
