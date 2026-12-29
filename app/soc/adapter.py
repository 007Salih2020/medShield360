from typing import Protocol


class SecuritySink(Protocol):
    def send(self, event: dict) -> dict:
        """Return an explicit delivery status; must not imply successful remote delivery."""


class LocalSimulatedSink:
    def send(self, event: dict) -> dict:
        return {"event_id": event["id"], "delivery": "LOCAL_SIMULATED", "remote_delivery": False}


class UnconfiguredEnterpriseSink:
    def __init__(self, name: str):
        self.name = name

    def send(self, event: dict) -> dict:
        return {"event_id": event["id"], "delivery": "NOT_CONFIGURED", "integration": self.name,
                "remote_delivery": False, "reason": "Approved endpoint, credentials and real schema contract required"}
