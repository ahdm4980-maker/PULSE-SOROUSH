from app.core.dispatcher import Dispatcher
from app.core.events import Event


def test_dispatcher_routes_event() -> None:
    seen: list[str] = []
    dispatcher = Dispatcher()
    dispatcher.register("message", lambda event: seen.append(event.group_id))
    dispatcher.dispatch(Event("message", "group-1", {}))
    assert seen == ["group-1"]
