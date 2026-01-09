# FastAPI Mediator + CQRS (Onion, Vertical Slice)

Minimal sample showing Mediator dispatch, CQRS segregation, Onion layering, and vertical-slice-by-feature layout.

## Stack
- FastAPI (API)
- Uvicorn (ASGI server)
- Pydantic (DTOs)

## Project layout
```
fastapi-cqrs-sample/
  app/
    core/mediator.py                # Lightweight mediator
    domain/models/order.py          # Entities/value objects
    domain/repositories/order_repo.py
    infrastructure/repositories/order_inmemory.py
    application/orders/commands/create_order.py
    application/orders/queries/get_order.py
    api/orders/routes.py            # Feature slice endpoints
    main.py                         # Composition root (wiring)
  requirements.txt
```

## Running
```bash
cd fastapi-cqrs-sample
python -m venv .venv && source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Try it
- Create: `POST /orders` with body:
  ```json
  { "customer_id": "c1", "items": [ { "sku": "sku-1", "quantity": 2 } ] }
  ```
- Fetch: `GET /orders/{id}`

## Extending
- New slice: add `application/<feature>/commands|queries`, handlers, and `api/<feature>/routes.py`; register handlers in `main.py`.
- Swap infra: implement `OrderRepository` (e.g., Postgres) and wire it in `main.py`.
- Cross-cutting: wrap `Mediator.send` (logging, validation, metrics) or decorate handlers.

## Architecture cheat sheet
- Mediator (MediatR style): sender calls a mediator, mediator dispatches to a handler, no direct coupling to implementations.
- CQRS: commands mutate state; queries read state; handlers and DTOs are separated per path.
- Onion: domain core in the center (entities/contracts), application use cases around it, infrastructure on the outside, presentation at the edge; dependencies point inward.
- Vertical Slice: code grouped by feature (orders) instead of by technical layer; each slice keeps its own handlers, DTOs, and routes.

## Examples in this repo

### Mediator (MediatR-style)
- Minimal mediator with registration + async dispatch:

```4:17:app/core/mediator.py
class Mediator:
    """Lightweight in-process mediator."""

    def __init__(self) -> None:
        self._handlers: Dict[Type[Any], Callable[[Any], Awaitable[Any]]] = {}

    def register(self, message_type: Type[Any], handler: Callable[[Any], Awaitable[Any]]) -> None:
        self._handlers[message_type] = handler

    async def send(self, message: Any) -> Any:
        handler = self._handlers.get(type(message))
        if handler is None:
            raise KeyError(f"No handler registered for {type(message).__name__}")
        return await handler(message)
```

- Composition root wires handlers to the mediator:

```11:15:app/main.py
# Wire dependencies.
repo = InMemoryOrderRepository()
mediator = Mediator()
mediator.register(CreateOrderCommand, CreateOrderHandler(repo))
mediator.register(GetOrderQuery, GetOrderHandler(repo))
```

### CQRS: commands vs queries
- Write path (command) creates an order:

```8:20:app/application/orders/commands/create_order.py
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
```

- Read path (query) fetches an order without mutating state:

```8:18:app/application/orders/queries/get_order.py
@dataclass
class GetOrderQuery:
    order_id: str


class GetOrderHandler:
    def __init__(self, repo: OrderRepository):
        self.repo = repo

    async def __call__(self, query: GetOrderQuery) -> Optional[Order]:
        return await self.repo.get(query.order_id)
```

### Onion layering
- Domain core holds business types and is free of frameworks:

```12:24:app/domain/models/order.py
@dataclass
class Order:
    customer_id: str
    items: List[LineItem]
    status: OrderStatus = OrderStatus.PENDING
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
```

- Application depends on abstractions; infrastructure implements them:

```7:15:app/domain/repositories/order_repo.py
class OrderRepository(ABC):
    @abstractmethod
    async def save(self, order: Order) -> Order: ...

    @abstractmethod
    async def get(self, order_id: str) -> Optional[Order]: ...

    @abstractmethod
    async def list(self) -> Iterable[Order]: ...
```

```7:19:app/infrastructure/repositories/order_inmemory.py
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
```

### Vertical Slice (feature-first)
- Orders slice keeps DTOs, routes, and handlers together; endpoints dispatch to commands/queries through the mediator:

```39:54:app/api/orders/routes.py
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
```

