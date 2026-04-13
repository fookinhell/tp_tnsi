"""
Infrastructure adapter: CohereAdapter

This is an ADAPTER — it implements the LLMProvider PORT using the
Cohere API as the concrete technology. The domain never imports
this module; it only knows about the LLMProvider interface.

This is where the "outside world" meets the domain:
- Cohere SDK is imported HERE, not in domain/
- API key management happens HERE
- Message format conversion happens HERE
"""

import os

import cohere

from src.domain.model.message import Message
from src.domain.ports.llm_provider import LLMProvider


class CohereAdapter(LLMProvider):
    """
    Implements LLMProvider using the Cohere API.

    Converts domain Message objects to Cohere's expected format
    and handles API communication details.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "command-a-03-2025",
        temperature: float = 0.3,
        max_tokens: int | None = None,
    ):
        self.api_key = api_key or os.environ.get("COHERE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "COHERE_API_KEY not provided. "
                "Pass it as a parameter or set the COHERE_API_KEY environment variable."
            )
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = cohere.ClientV2(api_key=self.api_key)

    @staticmethod
    def _convert_message(message: Message) -> dict:
        """Convert a domain Message to Cohere's message format."""
        return {
            "role": message.role.value,
            "content": message.content,
        }

    def generate_response(
        self,
        messages: list[Message],
        context: list[str] | None = None,
    ) -> str:
        """
        Generate a response using the Cohere API.

        Converts domain messages to Cohere format, optionally injects
        context documents, calls the API, and extracts the text response.
        """
        cohere_messages = [self._convert_message(msg) for msg in messages]

        # Inject context as an additional user message if provided
        if context:
            context_text = "Context:\n" + "\n---\n".join(context)
            cohere_messages.append({"role": "user", "content": context_text})

        # Build API call parameters
        chat_kwargs = {
            "model": self.model,
            "messages": cohere_messages,
            "temperature": self.temperature,
        }
        if self.max_tokens is not None:
            chat_kwargs["max_tokens"] = self.max_tokens

        response = self._client.chat(**chat_kwargs)

        # Extract text content — Cohere may return thinking + text blocks
        if not response.message or not response.message.content:
            raise ValueError("No text content in response from Cohere API")

        for block in response.message.content:
            if block.type == "text":
                return block.text

        raise ValueError("No text content in response from Cohere API")
