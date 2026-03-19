"""
Requirement A – Product Model
"""


class Product:
    def __init__(self, sku: str, name: str, price: float):
        if not sku:
            raise ValueError("SKU is required")
        if not name:
            raise ValueError("Name is required")
        if price is None:
            raise ValueError("Price is required")
        if price < 0:
            raise ValueError("Price must be non-negative")

        self.sku = sku
        self.name = name
        self.price = float(price)

    def __repr__(self):
        return f"Product(sku={self.sku!r}, name={self.name!r}, price={self.price})"
