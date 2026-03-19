"""
Requirement C – Tests: Inventory Reservation via mocks/stubs
"""
import pytest
from unittest.mock import MagicMock
from src.product import Product
from src.catalog import Catalog
from src.cart import Cart


@pytest.fixture()
def catalog():
    c = Catalog()
    c.add_product(Product(sku="P1", name="Pencil", price=0.50))
    return c


def make_inventory_stub(available: int):
    """Returns a stub inventory service with a fixed available quantity."""
    stub = MagicMock()
    stub.get_available.return_value = available
    return stub


class TestInventoryReservation:
    def test_add_within_available_quantity_succeeds(self, catalog):
        inventory = make_inventory_stub(available=10)
        cart = Cart(catalog, inventory_service=inventory)
        cart.add_item("P1", 5)
        assert cart.get_item("P1").quantity == 5

    def test_add_exact_available_quantity_succeeds(self, catalog):
        inventory = make_inventory_stub(available=3)
        cart = Cart(catalog, inventory_service=inventory)
        cart.add_item("P1", 3)
        assert cart.get_item("P1").quantity == 3

    def test_add_exceeds_available_raises(self, catalog):
        inventory = make_inventory_stub(available=2)
        cart = Cart(catalog, inventory_service=inventory)
        with pytest.raises(ValueError, match="Insufficient inventory"):
            cart.add_item("P1", 5)

    def test_cumulative_quantity_checked_against_inventory(self, catalog):
        """Adding items in two calls should respect total reserved quantity."""
        inventory = make_inventory_stub(available=4)
        cart = Cart(catalog, inventory_service=inventory)
        cart.add_item("P1", 3)
        with pytest.raises(ValueError, match="Insufficient inventory"):
            cart.add_item("P1", 2)   # 3 + 2 = 5 > 4

    def test_inventory_get_available_is_called_with_correct_sku(self, catalog):
        inventory = make_inventory_stub(available=10)
        cart = Cart(catalog, inventory_service=inventory)
        cart.add_item("P1", 1)
        inventory.get_available.assert_called_with("P1")

    def test_no_inventory_service_skips_check(self, catalog):
        """Cart without an inventory service should not raise."""
        cart = Cart(catalog)
        cart.add_item("P1", 9999)   # unrestricted
        assert cart.get_item("P1").quantity == 9999
