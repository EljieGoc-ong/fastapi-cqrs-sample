namespace Orders.Api.Domain;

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

