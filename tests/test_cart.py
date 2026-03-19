"""
Requirement B – Tests: Shopping Cart (Add / Remove / Total)
"""
import pytest
from unittest.mock import MagicMock
from src.product import Product
from src.catalog import Catalog
from src.cart import Cart


@pytest.fixture()
def catalog():
    c = Catalog()
    c.add_product(Product(sku="A1", name="Apple", price=1.50))
    c.add_product(Product(sku="B2", name="Banana",price=0.75))
    return c


@pytest.fixture()
def cart(catalog):
    return Cart(catalog)


class TestCartAddItem:
    def test_add_item_successfully(self, cart):
        cart.add_item("A1", 3)
        item = cart.get_item("A1")
        assert item is not None
        assert item.quantity == 3

    def test_add_unknown_sku_raises(self, cart):
        with pytest.raises(ValueError, match="not found"):
            cart.add_item("UNKNOWN", 1)

    def test_add_zero_quantity_raises(self, cart):
        with pytest.raises(ValueError, match="positive integer"):
            cart.add_item("A1", 0)

    def test_add_negative_quantity_raises(self, cart):
        with pytest.raises(ValueError, match="positive integer"):
            cart.add_item("A1", -2)

    def test_add_float_quantity_raises(self, cart):
        with pytest.raises(ValueError, match="positive integer"):
            cart.add_item("A1", 1.5)  # type: ignore[arg-type]

    def test_add_same_sku_twice_accumulates_quantity(self, cart):
        cart.add_item("A1", 2)
        cart.add_item("A1", 3)
        assert cart.get_item("A1").quantity == 5


class TestCartRemoveItem:
    def test_remove_existing_item(self, cart):
        cart.add_item("A1", 1)
        cart.remove_item("A1")
        assert cart.get_item("A1") is None

    def test_remove_nonexistent_item_raises(self, cart):
        with pytest.raises(ValueError, match="not in the cart"):
            cart.remove_item("A1")


class TestCartTotal:
    def test_total_empty_cart_is_zero(self, cart):
        assert cart.total == 0.0

    def test_total_single_item(self, cart):
        cart.add_item("A1", 4)          # 4 × 1.50 = 6.00
        assert cart.total == pytest.approx(6.00)

    def test_total_multiple_items(self, cart):
        cart.add_item("A1", 2)          # 2 × 1.50 = 3.00
        cart.add_item("B2", 4)          # 4 × 0.75 = 3.00
        assert cart.total == pytest.approx(6.00)

    def test_total_updates_after_remove(self, cart):
        cart.add_item("A1", 2)
        cart.add_item("B2", 4)
        cart.remove_item("B2")
        assert cart.total == pytest.approx(3.00)
