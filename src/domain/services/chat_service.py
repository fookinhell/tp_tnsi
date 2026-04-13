"""
Domain service: ChatService

Orchestrates the core use case: "user sends a message, gets a response."

This service depends ONLY on domain abstractions (LLMProvider port),
never on concrete implementations. Dependencies are injected through
the constructor — this is the Dependency Inversion Principle in action.
"""

from src.domain.model.chat_history import ChatHistory
from src.domain.model.message import Message
from src.domain.model.role import Role
from src.domain.ports.llm_provider import LLMProvider
from src.domain.ports.conversation_repository import ConversationRepository


class ChatService:
    """
    Core use case: send a message and receive an AI response.

    Dependencies are injected — the service works with ANY LLMProvider
    implementation, making it testable and technology-agnostic.
    """

    def __init__(
        self,
        llm_provider: LLMProvider,
        storage: ConversationRepository | None = None,
        context_window_size: int = 10,
    ):
        self._llm_provider = llm_provider
        self._storage = storage
        self._context_window_size = context_window_size

    def send_message(
        self,
        content: str,
        history: ChatHistory,
        context: list[str] | None = None,
    ) -> Message:
        """
        Process a user message and return the assistant's response.

        1. Validate content
        2. Add user message to history
        3. Build context window
        4. Call LLM provider
        5. Add assistant response to history
        6. Return assistant message
        """
        # Validation — fail fast if content is empty
        if not content or not content.strip():
            raise ValueError("Message content cannot be empty")

        # Create and record the user message
        user_message = Message(role=Role.USER, content=content)
        history.add_message(user_message)

        # Build the context window: last N messages from history
        context_messages = history.get_context_window(self._context_window_size)

        # Delegate text generation to the LLM provider (port)
        response_text = self._llm_provider.generate_response(
            context_messages, context=context
        )

        # Create and record the assistant response
        assistant_message = Message(role=Role.ASSISTANT, content=response_text)
        history.add_message(assistant_message)

        return assistant_message
