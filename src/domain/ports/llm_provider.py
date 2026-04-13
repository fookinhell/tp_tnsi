"""
Port: LLMProvider

This is a PORT — an abstract interface that lives in the domain layer.
It defines WHAT the domain needs (text generation) without specifying
HOW it will be provided. Any concrete LLM (Cohere, OpenAI, local model)
can implement this port as an adapter in the infrastructure layer.

Why an ABC? Decoupling. The domain never knows which LLM is used.
This makes the code testable (we can mock this) and flexible
(we can swap providers without touching business logic).
"""

from abc import ABC, abstractmethod
from src.domain.model.message import Message


class LLMProvider(ABC):
    """
    Abstract contract for any LLM text generation service.

    Adapters (e.g. CohereAdapter) implement this interface
    in the infrastructure layer.
    """

    @abstractmethod
    def generate_response(
        self,
        messages: list[Message],
        context: list[str] | None = None,
    ) -> str:
        """
        Generate a text response from a list of conversation messages.

        Args:
            messages: Conversation history as a list of Message objects.
            context: Optional additional context documents (e.g. from file upload).

        Returns:
            The generated text response as a string.
        """
