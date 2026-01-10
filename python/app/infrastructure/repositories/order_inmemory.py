from typing import Dict, Iterable, Optional

from app.domain.models.order import Order
from app.domain.repositories.order_repo import OrderRepository


class InMemoryOrderRepository(OrderRepository):
    def __init__(self) -> None:
        self._store: Dict[str, Order] = {}

    async def save(self, order: Order) -> Order:
        self._store[order.id] = order
        return order

    async def get(self, order_id: str) -> Optional[Order]:
        return self._store.get(order_id)

    async def list(self) -> Iterable[Order]:
        return list(self._store.values())


