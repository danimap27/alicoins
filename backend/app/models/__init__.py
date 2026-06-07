"""SQLAlchemy ORM models.

Order matters: import in dependency order to avoid forward references.
- Seller: no deps
- Product: depends on nothing (forward refs to Variant/Alert)
- ProductVariant: depends on Product/Seller (forward ref to PriceHistory)
- PriceHistory: depends on ProductVariant
- PriceAlert: depends on Product
- ClickEvent: no deps
"""

from app.models.alert import PriceAlert
from app.models.click import ClickEvent
from app.models.price_history import PriceHistory
from app.models.product import Product
from app.models.seller import Seller
from app.models.variant import ProductVariant

__all__ = [
    "ClickEvent",
    "PriceAlert",
    "PriceHistory",
    "Product",
    "ProductVariant",
    "Seller",
]
