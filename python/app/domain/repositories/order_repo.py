from abc import ABC, abstractmethod
from typing import Iterable, Optional

from app.domain.models.order import Order


class OrderRepository(ABC):
    @abstractmethod
    async def save(self, order: Order) -> Order: ...

    @abstractmethod
    async def get(self, order_id: str) -> Optional[Order]: ...

    @abstractmethod
    async def list(self) -> Iterable[Order]: ...


