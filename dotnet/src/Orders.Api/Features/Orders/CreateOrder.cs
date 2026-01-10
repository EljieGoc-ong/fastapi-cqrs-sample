using MediatR;
using Orders.Api.Domain;

namespace Orders.Api.Features.Orders;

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

