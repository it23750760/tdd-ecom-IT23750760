# tdd-ecom

**SE3112 Lab 06 — Test Driven Development (TDD)**  
Minimal e-commerce domain built slice-by-slice using the **Red → Green → Refactor** cycle, following `2026-SE3112-Labsheet-06-TestDrivenDevelopment.html`.

## Project structure

```
.
├── 2026-SE3112-Labsheet-06-TestDrivenDevelopment.html
├── pytest.ini
├── requirements.txt
├── README.md
├── src/
│   ├── __init__.py
│   ├── product.py            # Req A – Product model
│   ├── catalog.py            # Req A – Catalog (add / search by SKU)
│   ├── cart.py               # Req B & C – Cart (add/remove/total + inventory checks)
│   ├── discount.py           # Req D – Discount engine (bulk & order rules)
│   ├── checkout.py           # Req E – Checkout service (discount → pay → persist order)
│   ├── order.py              # Req F – Order domain model
│   └── order_repository.py   # Req F – Repository interface + in-memory repo
└── tests/
    ├── __init__.py
    ├── test_product_catalog.py  # Req A
    ├── test_cart.py             # Req B
    ├── test_inventory.py        # Req C
    ├── test_discount.py         # Req D
    └── test_checkout_order.py   # Req E & F
```

## Requirements coverage

| Req | Feature | Implementation | Tests |
|-----|---------|----------------|-------|
| A | Product Model & Catalog | `src/product.py`, `src/catalog.py` | `tests/test_product_catalog.py` |
| B | Shopping Cart | `src/cart.py` | `tests/test_cart.py` |
| C | Inventory Reservation | `src/cart.py` (inventory service injected) | `tests/test_inventory.py` |
| D | Discount Rules | `src/discount.py` | `tests/test_discount.py` |
| E | Checkout & Payment | `src/checkout.py` | `tests/test_checkout_order.py` |
| F | Order History & Persistence | `src/order.py`, `src/order_repository.py` | `tests/test_checkout_order.py` |

## Setup (recommended: virtual environment)

### macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest
```

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
pip install -r requirements.txt
pytest
```

## Running tests

```bash
# run everything
pytest

# verbose output is enabled by default via pytest.ini

# run a single test file
pytest tests/test_cart.py

# run tests matching a name
pytest -k inventory
```

## Optional: coverage

```bash
pip install pytest-cov
pytest --cov=src --cov-report=term-missing
```

## TDD approach (how to work through the lab)

- **RED**: write a failing test that describes the required behavior
- **GREEN**: implement the smallest change to make the test pass
- **REFACTOR**: improve structure/readability while keeping tests green

External dependencies (e.g., inventory service, payment gateway) are injected so they can be mocked/faked in unit tests.
