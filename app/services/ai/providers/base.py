from abc import ABC, abstractmethod
from typing import Iterator


class AIProvider(ABC):
    name: str = 'base'

    @abstractmethod
    def complete(self, system_prompt: str, messages: list[dict], max_tokens: int = 800) -> str:
        pass

    def stream(self, system_prompt: str, messages: list[dict], max_tokens: int = 800) -> Iterator[str]:
        """Default: yield full response as one chunk."""
        yield self.complete(system_prompt, messages, max_tokens)
