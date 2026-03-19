"""
Requirement D – Discount Rules Engine

Two built-in rules:
  1. BulkDiscount  – 10% off a line if quantity >= 10
  2. OrderDiscount – 5% off the subtotal if subtotal >= 1000

The engine is pluggable: pass any list of rule callables.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, List, TYPE_CHECKING

if TYPE_CHECKING:
    from src.cart import LineItem


@dataclass
class DiscountResult:
    original_total: float
    discounted_total: float
    applied_rules: list[str] = field(default_factory=list)

    @property
    def savings(self) -> float:
        return self.original_total - self.discounted_total


# ---------------------------------------------------------------------------
# Rule helper type
# ---------------------------------------------------------------------------
# A rule is a callable: (items: list[LineItem], subtotal: float) -> (new_subtotal, label | None)
RuleFunc = Callable[[list, float], tuple[float, str | None]]


# ---------------------------------------------------------------------------
# Built-in rule implementations
# ---------------------------------------------------------------------------

def bulk_discount_rule(items: list, subtotal: float) -> tuple[float, str | None]:
    """10% off each line item where quantity >= 10."""
    discount = 0.0
    applied = False
    for item in items:
        if item.quantity >= 10:
            discount += item.subtotal * 0.10
            applied = True
    new_subtotal = subtotal - discount
    return new_subtotal, "BulkDiscount(10% off lines with qty>=10)" if applied else None


def order_discount_rule(items: list, subtotal: float) -> tuple[float, str | None]:
    """5% off the whole order if subtotal >= 1000."""
    if subtotal >= 1000:
        return subtotal * 0.95, "OrderDiscount(5% off orders >= 1000)"
    return subtotal, None


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class DiscountEngine:
    def __init__(self, rules: list[RuleFunc] | None = None):
        # Default to both built-in rules if none supplied
        self._rules: list[RuleFunc] = rules if rules is not None else [
            bulk_discount_rule,
            order_discount_rule,
        ]

    def apply(self, items: list, subtotal: float) -> DiscountResult:
        current = subtotal
        applied: list[str] = []
        for rule in self._rules:
            new_total, label = rule(items, current)
            if label:
                applied.append(label)
            current = new_total
        return DiscountResult(original_total=subtotal, discounted_total=current, applied_rules=applied)
