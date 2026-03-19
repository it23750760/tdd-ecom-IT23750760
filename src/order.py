"""
Requirement F – Order model (persistence-agnostic domain object)
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import List


@dataclass
class OrderLine:
    sku: str
    name: str
    unit_price: float
    quantity: int

    @property
    def subtotal(self) -> float:
        return self.unit_price * self.quantity


@dataclass
class Order:
    order_id: str
    lines: list[OrderLine]
    total: float
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return (
            f"Order(id={self.order_id!r}, lines={len(self.lines)}, "
            f"total={self.total:.2f})"
        )
