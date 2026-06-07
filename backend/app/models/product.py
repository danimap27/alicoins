"""Product model: a product we've seen on AliExpress."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, BigIntPK


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(BigIntPK, primary_key=True, autoincrement=True)

    # AliExpress identifiers
    product_id: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    image_url: Mapped[str | None] = mapped_column(Text)
    category_id: Mapped[str | None] = mapped_column(String(16), index=True)
    original_url: Mapped[str] = mapped_column(Text, nullable=False)

    # Pricing (latest seen)
    base_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    current_min_price: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), index=True)
    current_min_seller_id: Mapped[int | None] = mapped_column(BigInteger, index=True)

    # AliExpress Coins
    coins_discount_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    coins_discount_pct: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    coins_required: Mapped[int | None] = mapped_column(BigInteger)

    # Affiliate
    affiliate_url: Mapped[str | None] = mapped_column(Text)

    # Metadata
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relationships (string-based to avoid circular imports)
    variants: Mapped[list["ProductVariant"]] = relationship(
        "ProductVariant", back_populates="product", cascade="all, delete-orphan"
    )
    alerts: Mapped[list["PriceAlert"]] = relationship(
        "PriceAlert", back_populates="product", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Product {self.product_id} {self.title[:30]!r} €{self.current_min_price}>"
