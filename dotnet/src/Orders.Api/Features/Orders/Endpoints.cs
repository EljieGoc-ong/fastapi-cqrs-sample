using MediatR;
using Orders.Api.Domain;

namespace Orders.Api.Features.Orders;

public static class OrdersEndpoints
{
    public static IEndpointRouteBuilder MapOrdersEndpoints(this IEndpointRouteBuilder routes)
    {
        var group = routes.MapGroup("/orders").WithTags("orders");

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

        return routes;
    }

    public record LineItemDto(string Sku, int Quantity);

    public record CreateOrderRequest(string CustomerId, List<LineItemDto> Items);

    public record OrderResponse(string Id, string CustomerId, List<LineItemDto> Items, string Status)
    {
        public static OrderResponse From(Order order) =>
            new(
                order.Id,
                order.CustomerId,
                order.Items.Select(i => new LineItemDto(i.Sku, i.Quantity)).ToList(),
                order.Status.ToString()
            );
    }
}

