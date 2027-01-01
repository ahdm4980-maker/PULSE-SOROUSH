from collections.abc import Callable
from app.core.events import Event


Handler = Callable[[Event], None]


class Dispatcher:
    def __init__(self) -> None:
        self._handlers: dict[str, list[Handler]] = {}

    def register(self, event_name: str, handler: Handler) -> None:
        self._handlers.setdefault(event_name, []).append(handler)

    def dispatch(self, event: Event) -> None:
        for handler in self._handlers.get(event.name, []):
            handler(event)
