using System.Collections.Concurrent;
using Orders.Api.Domain;

namespace Orders.Api.Infrastructure;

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

