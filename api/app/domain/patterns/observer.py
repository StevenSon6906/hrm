from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any


class IObserver(ABC):
    @abstractmethod
    def update(self, event: str, payload: dict[str, Any]) -> None:
        raise NotImplementedError


class NotificationSubject:
    def __init__(self) -> None:
        self._observers: list[IObserver] = []

    def attach(self, observer: IObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: IObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: str, payload: dict[str, Any]) -> None:
        for observer in self._observers:
            observer.update(event, payload)


class InMemoryNotificationObserver(IObserver):
    def __init__(self) -> None:
        self.logs: list[dict[str, Any]] = []

    def update(self, event: str, payload: dict[str, Any]) -> None:
        self.logs.append(
            {
                "event": event,
                "message": payload.get("message", event),
                "timestamp": datetime.utcnow(),
            }
        )


notification_observer = InMemoryNotificationObserver()
notification_subject = NotificationSubject()
notification_subject.attach(notification_observer)
