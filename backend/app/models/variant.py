"""ProductVariant: same product from a different seller."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    Computed,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, BigIntPK


class ProductVariant(Base):
    __tablename__ = "product_variants"
    __table_args__ = (
        UniqueConstraint(
            "product_id", "seller_id", "variant_url", name="uq_variant_product_seller_url"
        ),
        Index("ix_variant_product_total", "product_id", "total_price"),
    )

    id: Mapped[int] = mapped_column(BigIntPK, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    seller_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("sellers.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    variant_url: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    shipping_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"))
    # total_price = price + shipping_price.
    # PG: native GENERATED column. SQLite: simulated with a regular column +
    # a Python-side default. (SQLite <3.31 has no GENERATED; 3.31+ has it but
    # aiosqlite compatibility is shaky. The Python default is bulletproof.)
    total_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    coins_discount_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    affiliate_url: Mapped[str | None] = mapped_column(Text)
    in_stock: Mapped[bool] = mapped_column(Boolean, default=True)

    last_seen_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    # Relationships (string-based to avoid circular imports)
    product: Mapped["Product"] = relationship("Product", back_populates="variants")
    seller: Mapped["Seller"] = relationship("Seller")
    price_history: Mapped[list["PriceHistory"]] = relationship(
        "PriceHistory", back_populates="variant", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Variant product_id={self.product_id} seller={self.seller_id} €{self.total_price}>"
