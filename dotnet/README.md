# .NET 8 Minimal API + MediatR (CQRS, Onion, Vertical Slice)

Minimal Orders slice using MediatR to dispatch CQRS handlers in a vertical-slice layout.

## Requirements
- .NET 8 SDK

## Layout (within `dotnet/src/Orders.Api`)
```
dotnet/
  src/Orders.Api/
    Program.cs
    Orders.Api.csproj
    Domain/
      Order.cs
      LineItem.cs
      OrderStatus.cs
      IOrderRepository.cs
    Infrastructure/
      InMemoryOrderRepository.cs
    Features/Orders/
      CreateOrder.cs
      GetOrder.cs
      Endpoints.cs
```

## Running
```bash
cd dotnet/src/Orders.Api
dotnet restore
dotnet run
```
- Swagger UI: http://localhost:5000/swagger

## Try it
- Create: `POST /orders` with body:
  ```json
  { "customerId": "c1", "items": [ { "sku": "sku-1", "quantity": 2 } ] }
  ```
- Fetch: `GET /orders/{id}`

## Architecture cheat sheet
- Mediator (MediatR): sender calls mediator; mediator dispatches to handlers.
- CQRS: commands mutate state; queries read state; separate handlers and DTOs.
- Onion: domain core (entities/contracts) inward, infra outward; dependencies point in.
- Vertical Slice: feature-first folders; handlers, DTOs, and endpoints live together.

## Examples in this slice
- Composition root wires MediatR and repository:

```1:22:dotnet/src/Orders.Api/Program.cs
using MediatR;
using Orders.Api.Features.Orders;
using Orders.Api.Infrastructure;
using Orders.Api.Domain;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddSingleton<IOrderRepository, InMemoryOrderRepository>();
builder.Services.AddMediatR(cfg => cfg.RegisterServicesFromAssembly(typeof(Program).Assembly));
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

var app = builder.Build();

if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.MapOrdersEndpoints();
```

- Command handler (write path):

```6:21:dotnet/src/Orders.Api/Features/Orders/CreateOrder.cs
public record CreateOrderCommand(string CustomerId, List<LineItem> Items) : IRequest<Order>;

public class CreateOrderHandler : IRequestHandler<CreateOrderCommand, Order>
{
    private readonly IOrderRepository _repo;

    public CreateOrderHandler(IOrderRepository repo)
    {
        _repo = repo;
    }

    public async Task<Order> Handle(CreateOrderCommand request, CancellationToken cancellationToken)
    {
        var order = new Order(request.CustomerId, request.Items);
        return await _repo.Save(order, cancellationToken);
    }
}
```

- Query handler (read path):

```6:20:dotnet/src/Orders.Api/Features/Orders/GetOrder.cs
public record GetOrderQuery(string Id) : IRequest<Order?>;

public class GetOrderHandler : IRequestHandler<GetOrderQuery, Order?>
{
    private readonly IOrderRepository _repo;

    public GetOrderHandler(IOrderRepository repo)
    {
        _repo = repo;
    }

    public Task<Order?> Handle(GetOrderQuery request, CancellationToken cancellationToken)
    {
        return _repo.Get(request.Id, cancellationToken);
    }
}
```

- Domain and repo contract:

```3:17:dotnet/src/Orders.Api/Domain/Order.cs
public class Order
{
    public Order(string customerId, List<LineItem> items)
    {
        Id = Guid.NewGuid().ToString();
        CustomerId = customerId;
        Items = items;
        Status = OrderStatus.Pending;
    }

    public string Id { get; }
    public string CustomerId { get; }
    public List<LineItem> Items { get; }
    public OrderStatus Status { get; private set; }
}
```

```3:8:dotnet/src/Orders.Api/Domain/IOrderRepository.cs
public interface IOrderRepository
{
    Task<Order> Save(Order order, CancellationToken cancellationToken = default);
    Task<Order?> Get(string id, CancellationToken cancellationToken = default);
    Task<IReadOnlyCollection<Order>> List(CancellationToken cancellationToken = default);
}
```

```6:25:dotnet/src/Orders.Api/Infrastructure/InMemoryOrderRepository.cs
public class InMemoryOrderRepository : IOrderRepository
{
    private readonly ConcurrentDictionary<string, Order> _store = new();

    public Task<Order> Save(Order order, CancellationToken cancellationToken = default)
    {
        _store[order.Id] = order;
        return Task.FromResult(order);
    }

    public Task<Order?> Get(string id, CancellationToken cancellationToken = default)
    {
        _store.TryGetValue(id, out var order);
        return Task.FromResult(order);
    }

    public Task<IReadOnlyCollection<Order>> List(CancellationToken cancellationToken = default)
    {
        return Task.FromResult((IReadOnlyCollection<Order>)_store.Values.ToList());
    }
}
```

- Vertical slice endpoints wire commands/queries to HTTP routes:

```12:37:dotnet/src/Orders.Api/Features/Orders/Endpoints.cs
group.MapPost(
    "/",
    async (CreateOrderRequest request, IMediator mediator) =>
    {
        var order = await mediator.Send(
            new CreateOrderCommand(
                request.CustomerId,
                request.Items.Select(i => new LineItem(i.Sku, i.Quantity)).ToList()
            )
        );

        return Results.Created($"/orders/{order.Id}", OrderResponse.From(order));
    })
    .WithName("CreateOrder")
    .Produces<OrderResponse>(StatusCodes.Status201Created);

group.MapGet(
    "/{id}",
    async (string id, IMediator mediator) =>
    {
        var order = await mediator.Send(new GetOrderQuery(id));
        return order is null ? Results.NotFound() : Results.Ok(OrderResponse.From(order));
    })
    .WithName("GetOrder")
    .Produces<OrderResponse>()
    .Produces(StatusCodes.Status404NotFound);
```

