using MediatR;
using Orders.Api.Domain;

namespace Orders.Api.Features.Orders;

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

