from fastapi import Depends, FastAPI

from app.api.orders.routes import router as orders_router
from app.application.orders.commands.create_order import CreateOrderCommand, CreateOrderHandler
from app.application.orders.queries.get_order import GetOrderQuery, GetOrderHandler
from app.core.mediator import Mediator
from app.infrastructure.repositories.order_inmemory import InMemoryOrderRepository

app = FastAPI(title="FastAPI CQRS/Mediator/Onion/VSA Sample")

# Wire dependencies.
repo = InMemoryOrderRepository()
mediator = Mediator()
mediator.register(CreateOrderCommand, CreateOrderHandler(repo))
mediator.register(GetOrderQuery, GetOrderHandler(repo))


def get_mediator() -> Mediator:
    return mediator


app.dependency_overrides[Mediator] = get_mediator

# Inject mediator into all order routes.
app.include_router(orders_router, dependencies=[Depends(get_mediator)])


