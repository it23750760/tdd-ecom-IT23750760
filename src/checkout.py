"""
Requirement E – Checkout Service

Orchestrates:
  1. Validate cart is not empty and items are still in stock
  2. Apply discounts
  3. Charge payment gateway
  4. Persist order (Requirement F)
"""
from __future__ import annotations
import uuid
from dataclasses import dataclass
from src.cart import Cart
from src.discount import DiscountEngine
from src.order import Order, OrderLine
from src.order_repository import OrderRepository


@dataclass
class CheckoutResult:
    success: bool
    order: Order | None = None
    error: str | None = None


class CheckoutService:
    def __init__(
        self,
        payment_gateway,           # duck-typed: must have charge(amount, token) -> bool
        order_repository: OrderRepository,
        discount_engine: DiscountEngine | None = None,
        inventory_service=None,    # optional re-validation at checkout
    ):
        self._gateway = payment_gateway
        self._repo = order_repository
        self._discount_engine = discount_engine or DiscountEngine()
        self._inventory = inventory_service

    def checkout(self, cart: Cart, payment_token: str) -> CheckoutResult:
        # 1 — Validate cart is not empty
        if cart.is_empty():
            return CheckoutResult(success=False, error="Cart is empty")

        # 2 — Re-validate inventory (optional, uses injected service)
        if self._inventory is not None:
            for item in cart.items:
                available = self._inventory.get_available(item.sku)
                if item.quantity > available:
                    return CheckoutResult(
                        success=False,
                        error=f"Insufficient inventory for SKU '{item.sku}'",
                    )

        # 3 — Apply discounts
        discount_result = self._discount_engine.apply(cart.items, cart.total)
        final_total = discount_result.discounted_total

        # 4 — Charge payment gateway
        try:
            charged = self._gateway.charge(final_total, payment_token)
        except Exception as exc:
            return CheckoutResult(success=False, error=str(exc))

        if not charged:
            return CheckoutResult(success=False, error="Payment gateway declined the charge")

        # 5 — Create and persist order
        order = Order(
            order_id=str(uuid.uuid4()),
            lines=[
                OrderLine(
                    sku=item.sku,
                    name=item.name,
                    unit_price=item.unit_price,
                    quantity=item.quantity,
                )
                for item in cart.items
            ],
            total=final_total,
        )
        self._repo.save(order)

        return CheckoutResult(success=True, order=order)
