"""
Requirement D – Tests: Discount Rules Engine
"""
import pytest
from src.discount import (
    DiscountEngine,
    bulk_discount_rule,
    order_discount_rule,
    DiscountResult,
)
from src.cart import LineItem


def make_line(sku="X1", name="Item", price=100.0, qty=1) -> LineItem:
    return LineItem(sku=sku, name=name, unit_price=price, quantity=qty)


class TestBulkDiscountRule:
    def test_no_discount_below_threshold(self):
        items = [make_line(qty=9, price=10.0)]
        subtotal = 90.0
        new_total, label = bulk_discount_rule(items, subtotal)
        assert new_total == pytest.approx(90.0)
        assert label is None

    def test_discount_applied_at_exactly_10(self):
        items = [make_line(qty=10, price=10.0)]
        subtotal = 100.0
        new_total, label = bulk_discount_rule(items, subtotal)
        # 10% off 100 = 90
        assert new_total == pytest.approx(90.0)
        assert label is not None

    def test_discount_applied_above_10(self):
        items = [make_line(qty=15, price=20.0)]
        subtotal = 300.0
        new_total, label = bulk_discount_rule(items, subtotal)
        # 10% off 300 = 270
        assert new_total == pytest.approx(270.0)

    def test_discount_only_on_qualifying_lines(self):
        items = [
            make_line(sku="A", qty=10, price=10.0),   # 100 → discount
            make_line(sku="B", qty=5,  price=10.0),   # 50  → no discount
        ]
        subtotal = 150.0
        new_total, label = bulk_discount_rule(items, subtotal)
        # 10% off 100 = 10 savings → new total 140
        assert new_total == pytest.approx(140.0)


class TestOrderDiscountRule:
    def test_no_discount_below_1000(self):
        items = [make_line(qty=1, price=999.0)]
        new_total, label = order_discount_rule(items, 999.0)
        assert new_total == pytest.approx(999.0)
        assert label is None

    def test_discount_applied_at_exactly_1000(self):
        items = [make_line(qty=1, price=1000.0)]
        new_total, label = order_discount_rule(items, 1000.0)
        assert new_total == pytest.approx(950.0)
        assert label is not None

    def test_5_percent_off_above_1000(self):
        items = [make_line(qty=1, price=2000.0)]
        new_total, label = order_discount_rule(items, 2000.0)
        assert new_total == pytest.approx(1900.0)


class TestDiscountEngine:
    def test_engine_applies_no_rules_correctly(self):
        engine = DiscountEngine(rules=[])
        items = [make_line(qty=1, price=500.0)]
        result = engine.apply(items, 500.0)
        assert result.discounted_total == pytest.approx(500.0)
        assert result.applied_rules == []

    def test_engine_applies_bulk_only(self):
        engine = DiscountEngine(rules=[bulk_discount_rule])
        items = [make_line(qty=10, price=10.0)]
        result = engine.apply(items, 100.0)
        assert result.discounted_total == pytest.approx(90.0)

    def test_engine_applies_both_rules_sequentially(self):
        """Bulk discount reduces subtotal first, then order discount applies if >= 1000."""
        engine = DiscountEngine()   # default: bulk then order
        # 10 items × 120 = 1200 subtotal; bulk: 1200 - 120 = 1080; order: 1080 × 0.95 = 1026
        items = [make_line(qty=10, price=120.0)]
        result = engine.apply(items, 1200.0)
        assert result.discounted_total == pytest.approx(1026.0)
        assert len(result.applied_rules) == 2

    def test_savings_property(self):
        engine = DiscountEngine(rules=[order_discount_rule])
        items = [make_line(qty=1, price=1000.0)]
        result = engine.apply(items, 1000.0)
        assert result.savings == pytest.approx(50.0)
