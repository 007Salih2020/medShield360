from abc import ABC, abstractmethod
from pydantic import BaseModel


class ToolCall(BaseModel):
    action: str
    patient_id: str


class Provider(ABC):
    @abstractmethod
    def plan(self, request) -> ToolCall:
        raise NotImplementedError

    @abstractmethod
    def summarize(self, context: list[str]) -> str:
        raise NotImplementedError
