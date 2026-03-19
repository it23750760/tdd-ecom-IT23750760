"""
Requirement A – Catalog
"""
from typing import Optional
from src.product import Product


class Catalog:
    def __init__(self):
        self._products: dict[str, Product] = {}

    def add_product(self, product: Product) -> None:
        self._products[product.sku] = product

    def find_by_sku(self, sku: str) -> Optional[Product]:
        return self._products.get(sku, None)
