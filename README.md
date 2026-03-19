# tdd-ecom

> **SE3112 Lab 06 — Test Driven Development**  
> E-commerce platform built slice-by-slice using the **Red → Green → Refactor** cycle.

## Project Structure

```
tdd-ecom/
├── src/
│   ├── product.py          # Req A – Product model
│   ├── catalog.py          # Req A – Catalog (add / search by SKU)
│   ├── cart.py             # Req B & C – Cart (add / remove / total + inventory checks)
│   ├── discount.py         # Req D – Discount engine (bulk & order rules)
│   ├── checkout.py         # Req E – Checkout service (validate → discount → pay)
│   ├── order.py            # Req F – Order domain model
│   └── order_repository.py # Req F – Repository interface + in-memory fake
├── tests/
│   ├── test_product_catalog.py  # Req A
│   ├── test_cart.py             # Req B
│   ├── test_inventory.py        # Req C
│   ├── test_discount.py         # Req D
│   └── test_checkout_order.py   # Req E & F
├── pytest.ini
├── requirements.txt
└── README.md
```

## Requirements Coverage

| Req | Feature | Source | Tests |
|-----|---------|--------|-------|
| A | Product Model & Catalog | `product.py`, `catalog.py` | `test_product_catalog.py` |
| B | Shopping Cart | `cart.py` | `test_cart.py` |
| C | Inventory Reservation | `cart.py` (injected service) | `test_inventory.py` |
| D | Discount Rules | `discount.py` | `test_discount.py` |
| E | Checkout & Payment | `checkout.py` | `test_checkout_order.py` |
| F | Order History | `order.py`, `order_repository.py` | `test_checkout_order.py` |

## Getting Started

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest

# Run with coverage (optional)
pip install pytest-cov
pytest --cov=src --cov-report=term-missing
```

## TDD Approach

Each requirement follows the Red → Green → Refactor cycle:

1. **RED** — Write a failing test that describes the desired behaviour.
2. **GREEN** — Write the minimal implementation to make the test pass.
3. **REFACTOR** — Clean up code while keeping tests green.

External dependencies (payment gateway, inventory service) are always injected, making them easy to fake/mock in tests.
