from dataclasses import dataclass, field
from enum import Enum
from typing import List
import uuid


class OrderStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"


@dataclass
class LineItem:
    sku: str
    quantity: int


@dataclass
class Order:
    customer_id: str
    items: List[LineItem]
    status: OrderStatus = OrderStatus.PENDING
    id: str = field(default_factory=lambda: str(uuid.uuid4()))


