"""Initial schema: products, sellers, variants, price_history, alerts, clicks.

Revision ID: 0001
Revises:
Create Date: 2026-06-07

"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "sellers",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("seller_id", sa.String(64), unique=True, nullable=False, index=True),
        sa.Column("name", sa.String(255)),
        sa.Column("rating", sa.Numeric(3, 2)),
        sa.Column("store_url", sa.Text),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.create_table(
        "products",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("product_id", sa.String(32), unique=True, nullable=False, index=True),
        sa.Column("title", sa.Text, nullable=False),
        sa.Column("image_url", sa.Text),
        sa.Column("category_id", sa.String(16), index=True),
        sa.Column("original_url", sa.Text, nullable=False),
        sa.Column("base_price", sa.Numeric(10, 2)),
        sa.Column("current_min_price", sa.Numeric(10, 2), index=True),
        sa.Column("current_min_seller_id", sa.BigInteger, index=True),
        sa.Column("coins_discount_amount", sa.Numeric(10, 2)),
        sa.Column("coins_discount_pct", sa.Numeric(5, 2)),
        sa.Column("coins_required", sa.BigInteger),
        sa.Column("affiliate_url", sa.Text),
        sa.Column("last_checked_at", sa.DateTime(timezone=True)),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )

    op.create_table(
        "product_variants",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("product_id", sa.BigInteger, sa.ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("seller_id", sa.BigInteger, sa.ForeignKey("sellers.id", ondelete="RESTRICT"), nullable=False, index=True),
        sa.Column("variant_url", sa.Text, nullable=False),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("shipping_price", sa.Numeric(10, 2), server_default="0.00"),
        sa.Column(
            "total_price",
            sa.Numeric(10, 2),
            sa.Computed("price + shipping_price"),
            nullable=False,
        ),
        sa.Column("coins_discount_amount", sa.Numeric(10, 2)),
        sa.Column("affiliate_url", sa.Text),
        sa.Column("in_stock", sa.Boolean, server_default=sa.text("true")),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.UniqueConstraint("product_id", "seller_id", "variant_url", name="uq_variant_product_seller_url"),
    )
    op.create_index("ix_variant_product_total", "product_variants", ["product_id", "total_price"])

    op.create_table(
        "price_history",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("variant_id", sa.BigInteger, sa.ForeignKey("product_variants.id", ondelete="CASCADE"), nullable=False),
        sa.Column("price", sa.Numeric(10, 2), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_price_history_variant_time", "price_history", ["variant_id", "recorded_at"])

    op.create_table(
        "price_alerts",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("user_email", sa.String(255), nullable=False, index=True),
        sa.Column("product_id", sa.BigInteger, sa.ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("target_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("active", sa.Boolean, server_default=sa.text("true"), nullable=False),
        sa.Column("last_notified_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )

    op.create_table(
        "click_events",
        sa.Column("id", sa.BigInteger, primary_key=True, autoincrement=True),
        sa.Column("product_id", sa.BigInteger, index=True),
        sa.Column("variant_id", sa.BigInteger, index=True),
        sa.Column("ip_hash", sa.String(64)),
        sa.Column("user_agent", sa.Text),
        sa.Column("referer", sa.Text),
        sa.Column("country", sa.String(8)),
        sa.Column("clicked_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("ix_click_time", "click_events", ["clicked_at"])
    op.create_index("ix_click_product", "click_events", ["product_id", "clicked_at"])


def downgrade() -> None:
    op.drop_index("ix_click_product", table_name="click_events")
    op.drop_index("ix_click_time", table_name="click_events")
    op.drop_table("click_events")

    op.drop_table("price_alerts")
    op.drop_index("ix_price_history_variant_time", table_name="price_history")
    op.drop_table("price_history")
    op.drop_index("ix_variant_product_total", table_name="product_variants")
    op.drop_table("product_variants")
    op.drop_table("products")
    op.drop_table("sellers")
