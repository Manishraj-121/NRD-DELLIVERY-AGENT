from abc import ABC, abstractmethod
from typing import Any

class LLMProvider(ABC):
    @abstractmethod
    def complete(self, system: str, messages: list[dict], schema: dict) -> dict:
        ...