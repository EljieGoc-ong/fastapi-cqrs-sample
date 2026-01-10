namespace Orders.Api.Domain;

public interface IOrderRepository
{
    Task<Order> Save(Order order, CancellationToken cancellationToken = default);
    Task<Order?> Get(string id, CancellationToken cancellationToken = default);
    Task<IReadOnlyCollection<Order>> List(CancellationToken cancellationToken = default);
}

