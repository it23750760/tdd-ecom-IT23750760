"""
Requirement B – Shopping Cart
Requirement C – Inventory Reservation (via injected inventory_service)
"""
from dataclasses import dataclass, field
from typing import Optional
from src.catalog import Catalog


@dataclass
class LineItem:
    sku: str
    name: str
    unit_price: float
    quantity: int

    @property
    def subtotal(self) -> float:
        return self.unit_price * self.quantity


class Cart:
    """Shopping cart that validates against a Catalog and an optional inventory service."""

    def __init__(self, catalog: Catalog, inventory_service=None):
        self._catalog = catalog
        self._inventory = inventory_service  # duck-typed: must have get_available(sku)
        self._items: dict[str, LineItem] = {}

    # ------------------------------------------------------------------
    # Mutations
    # ------------------------------------------------------------------

    def add_item(self, sku: str, quantity: int) -> None:
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive integer")

        product = self._catalog.find_by_sku(sku)
        if product is None:
            raise ValueError(f"Product with SKU '{sku}' not found in catalog")

        if self._inventory is not None:
            available = self._inventory.get_available(sku)
            current_qty = self._items[sku].quantity if sku in self._items else 0
            if current_qty + quantity > available:
                raise ValueError(
                    f"Insufficient inventory for SKU '{sku}': "
                    f"requested {quantity}, available {available - current_qty}"
                )

        if sku in self._items:
            self._items[sku].quantity += quantity
        else:
            self._items[sku] = LineItem(
                sku=sku,
                name=product.name,
                unit_price=product.price,
                quantity=quantity,
            )

    def remove_item(self, sku: str) -> None:
        if sku not in self._items:
            raise ValueError(f"SKU '{sku}' is not in the cart")
        del self._items[sku]

    # ------------------------------------------------------------------
    # Reads
    # ------------------------------------------------------------------

    def get_item(self, sku: str) -> Optional[LineItem]:
        return self._items.get(sku)

    @property
    def items(self) -> list[LineItem]:
        return list(self._items.values())

    @property
    def total(self) -> float:
        return sum(item.subtotal for item in self._items.values())

    def is_empty(self) -> bool:
        return len(self._items) == 0
