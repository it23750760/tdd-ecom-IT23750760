"""
Requirement A – Tests: Product Model & Catalog
RED → GREEN → REFACTOR
"""
import pytest
from src.product import Product
from src.catalog import Catalog


# ── Product creation ──────────────────────────────────────────────────────────

class TestProductCreation:
    def test_create_product_with_valid_fields(self):
        p = Product(sku="ABC-001", name="Widget", price=9.99)
        assert p.sku == "ABC-001"
        assert p.name == "Widget"
        assert p.price == 9.99

    def test_create_product_fails_when_price_missing(self):
        with pytest.raises((TypeError, ValueError)):
            Product(sku="ABC-002", name="Widget")  # type: ignore[call-arg]

    def test_create_product_fails_when_price_negative(self):
        with pytest.raises(ValueError, match="non-negative"):
            Product(sku="ABC-003", name="Widget", price=-1)

    def test_create_product_fails_when_sku_empty(self):
        with pytest.raises(ValueError, match="SKU"):
            Product(sku="", name="Widget", price=5.0)

    def test_create_product_fails_when_name_empty(self):
        with pytest.raises(ValueError, match="Name"):
            Product(sku="ABC-004", name="", price=5.0)

    def test_price_zero_is_allowed(self):
        p = Product(sku="FREE-01", name="Freebie", price=0)
        assert p.price == 0.0


# ── Catalog ───────────────────────────────────────────────────────────────────

class TestCatalog:
    def setup_method(self):
        self.catalog = Catalog()
        self.product = Product(sku="SKU-1", name="Gadget", price=19.99)

    def test_add_and_find_product_by_sku(self):
        self.catalog.add_product(self.product)
        found = self.catalog.find_by_sku("SKU-1")
        assert found is self.product

    def test_find_missing_sku_returns_none(self):
        result = self.catalog.find_by_sku("DOES-NOT-EXIST")
        assert result is None

    def test_adding_two_products_does_not_mix_them(self):
        p2 = Product(sku="SKU-2", name="Doohickey", price=4.50)
        self.catalog.add_product(self.product)
        self.catalog.add_product(p2)
        assert self.catalog.find_by_sku("SKU-1") is self.product
        assert self.catalog.find_by_sku("SKU-2") is p2
