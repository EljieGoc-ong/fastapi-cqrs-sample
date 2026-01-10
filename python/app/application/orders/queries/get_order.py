from dataclasses import dataclass
from typing import Optional

from app.domain.models.order import Order
from app.domain.repositories.order_repo import OrderRepository


@dataclass
class GetOrderQuery:
    order_id: str


class GetOrderHandler:
    def __init__(self, repo: OrderRepository):
        self.repo = repo

    async def __call__(self, query: GetOrderQuery) -> Optional[Order]:
        return await self.repo.get(query.order_id)


