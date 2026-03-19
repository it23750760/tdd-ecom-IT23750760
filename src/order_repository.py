"""
Requirement F – Order Repository interface + in-memory fake implementation
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from src.order import Order


class OrderRepository(ABC):
    """Interface – swap out for a real DB-backed implementation in production."""

    @abstractmethod
    def save(self, order: Order) -> None: ...

    @abstractmethod
    def find_by_id(self, order_id: str) -> Order | None: ...

    @abstractmethod
    def all(self) -> list[Order]: ...


class InMemoryOrderRepository(OrderRepository):
    """Fake implementation suitable for unit/integration tests."""

    def __init__(self):
        self._store: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._store[order.order_id] = order

    def find_by_id(self, order_id: str) -> Order | None:
        return self._store.get(order_id)

    def all(self) -> list[Order]:
        return list(self._store.values())
