"""
Requirement E – Tests: Checkout Validation & Payment
Requirement F – Tests: Order History & Persistence
"""
import pytest
from unittest.mock import MagicMock
from src.product import Product
from src.catalog import Catalog
from src.cart import Cart
from src.discount import DiscountEngine
from src.checkout import CheckoutService
from src.order_repository import InMemoryOrderRepository


# ── Shared fixtures ───────────────────────────────────────────────────────────

@pytest.fixture()
def catalog():
    c = Catalog()
    c.add_product(Product(sku="W1", name="Widget", price=200.0))
    c.add_product(Product(sku="G1", name="Gadget", price=500.0))
    return c


@pytest.fixture()
def repo():
    return InMemoryOrderRepository()


def make_gateway(success: bool = True):
    gw = MagicMock()
    gw.charge.return_value = success
    return gw


def make_service(gateway, repo, engine=None, inventory=None):
    return CheckoutService(
        payment_gateway=gateway,
        order_repository=repo,
        discount_engine=engine,
        inventory_service=inventory,
    )


# ── Req E: Checkout ───────────────────────────────────────────────────────────

class TestCheckoutSuccess:
    def test_successful_checkout_returns_success(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("W1", 2)          # 2 × 200 = 400
        gw = make_gateway(success=True)
        svc = make_service(gw, repo)
        result = svc.checkout(cart, "tok_valid")
        assert result.success is True
        assert result.order is not None
        assert result.error is None

    def test_payment_gateway_charged_with_correct_amount(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("W1", 1)
        gw = make_gateway(success=True)
        svc = make_service(gw, repo, engine=DiscountEngine(rules=[]))
        svc.checkout(cart, "tok_abc")
        gw.charge.assert_called_once_with(200.0, "tok_abc")

    def test_checkout_empty_cart_fails(self, catalog, repo):
        cart = Cart(catalog)
        gw = make_gateway(success=True)
        svc = make_service(gw, repo)
        result = svc.checkout(cart, "tok_x")
        assert result.success is False
        assert "empty" in result.error.lower()

    def test_payment_failure_returns_error(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("W1", 1)
        gw = make_gateway(success=False)
        svc = make_service(gw, repo)
        result = svc.checkout(cart, "tok_bad")
        assert result.success is False
        assert "declined" in result.error.lower()

    def test_payment_failure_does_not_create_order(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("W1", 1)
        gw = make_gateway(success=False)
        svc = make_service(gw, repo)
        svc.checkout(cart, "tok_bad")
        assert repo.all() == []

    def test_payment_gateway_exception_handled(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("W1", 1)
        gw = MagicMock()
        gw.charge.side_effect = RuntimeError("Network timeout")
        svc = make_service(gw, repo)
        result = svc.checkout(cart, "tok_timeout")
        assert result.success is False
        assert "timeout" in result.error.lower()

    def test_discounts_applied_before_charge(self, catalog, repo):
        """Bulk discount: 10 × 200 = 2000 − 10% = 1800; order: 1800 × 0.95 = 1710"""
        cart = Cart(catalog)
        cart.add_item("W1", 10)
        gw = make_gateway(success=True)
        svc = make_service(gw, repo)
        svc.checkout(cart, "tok_ok")
        gw.charge.assert_called_once_with(pytest.approx(1710.0), "tok_ok")


# ── Req F: Order History ──────────────────────────────────────────────────────

class TestOrderPersistence:
    def test_successful_checkout_saves_order_to_repo(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("G1", 1)
        svc = make_service(make_gateway(True), repo, engine=DiscountEngine(rules=[]))
        result = svc.checkout(cart, "tok_save")
        assert len(repo.all()) == 1
        assert repo.find_by_id(result.order.order_id) is result.order

    def test_order_has_correct_line_items(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("W1", 3)
        svc = make_service(make_gateway(True), repo, engine=DiscountEngine(rules=[]))
        result = svc.checkout(cart, "tok_lines")
        order = result.order
        assert len(order.lines) == 1
        assert order.lines[0].sku == "W1"
        assert order.lines[0].quantity == 3

    def test_order_total_reflects_discounts(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("G1", 1)   # 500.0 – no discount
        svc = make_service(make_gateway(True), repo, engine=DiscountEngine(rules=[]))
        result = svc.checkout(cart, "tok_total")
        assert result.order.total == pytest.approx(500.0)

    def test_order_has_timestamp(self, catalog, repo):
        cart = Cart(catalog)
        cart.add_item("W1", 1)
        svc = make_service(make_gateway(True), repo, engine=DiscountEngine(rules=[]))
        result = svc.checkout(cart, "tok_ts")
        assert result.order.created_at is not None

    def test_multiple_orders_are_stored_independently(self, catalog, repo):
        svc = make_service(make_gateway(True), repo, engine=DiscountEngine(rules=[]))
        for _ in range(3):
            cart = Cart(catalog)
            cart.add_item("W1", 1)
            svc.checkout(cart, "tok")
        assert len(repo.all()) == 3
