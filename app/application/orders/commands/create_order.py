from dataclasses import dataclass
from typing import List

from app.domain.models.order import LineItem, Order
from app.domain.repositories.order_repo import OrderRepository


@dataclass
class CreateOrderCommand:
    customer_id: str
    items: List[LineItem]


class CreateOrderHandler:
    def __init__(self, repo: OrderRepository):
        self.repo = repo

    async def __call__(self, cmd: CreateOrderCommand) -> Order:
        order = Order(customer_id=cmd.customer_id, items=cmd.items)
        return await self.repo.save(order)


