from typing import Any, Awaitable, Callable, Dict, Type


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


