from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import List

from app.core.mediator import Mediator
from app.application.orders.commands.create_order import CreateOrderCommand
from app.application.orders.queries.get_order import GetOrderQuery
from app.domain.models.order import LineItem as DomainLine, Order

router = APIRouter(prefix="/orders", tags=["orders"])


class LineItem(BaseModel):
    sku: str
    quantity: int


class CreateOrderRequest(BaseModel):
    customer_id: str
    items: List[LineItem]


class OrderResponse(BaseModel):
    id: str
    customer_id: str
    items: List[LineItem]
    status: str


def to_response(order: Order) -> OrderResponse:
    return OrderResponse(
        id=order.id,
        customer_id=order.customer_id,
        items=[LineItem(**li.__dict__) for li in order.items],
        status=order.status,
    )


@router.post("", status_code=status.HTTP_201_CREATED, response_model=OrderResponse)
async def create_order(body: CreateOrderRequest, mediator: Mediator = Depends()):
    cmd = CreateOrderCommand(
        customer_id=body.customer_id,
        items=[DomainLine(**li.model_dump()) for li in body.items],
    )
    order = await mediator.send(cmd)
    return to_response(order)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: str, mediator: Mediator = Depends()):
    order = await mediator.send(GetOrderQuery(order_id=order_id))
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return to_response(order)


