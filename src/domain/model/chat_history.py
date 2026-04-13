"""
Domain entity: ChatHistory

Wraps a list of Messages and provides convenient access patterns.
This is a pure domain object — no external dependencies.
"""

from src.domain.model.message import Message
from src.domain.model.role import Role


class ChatHistory:
    """
    Ordered collection of messages forming a conversation.

    Encapsulates a private list and exposes only the operations
    that make sense for a conversation history. Supports len(),
    iteration, and indexing so it feels like a native collection.
    """

    def __init__(self):
        self._messages: list[Message] = []

    def add_message(self, message: Message) -> None:
        """Append a message to the end of the history."""
        self._messages.append(message)

    def get_last_message(self) -> Message | None:
        """Return the most recent message, or None if empty."""
        return self._messages[-1] if self._messages else None

    def get_messages_by_role(self, role: Role) -> list[Message]:
        """Filter messages by role (USER, ASSISTANT, or SYSTEM)."""
        return [msg for msg in self._messages if msg.role == role]

    def get_context_window(self, n: int) -> list[Message]:
        """Return the last n messages — used to limit LLM context size."""
        return self._messages[-n:]

    def clear(self) -> None:
        """Remove all messages from the history."""
        self._messages.clear()

    # --- Collection protocol methods ---

    def __len__(self) -> int:
        return len(self._messages)

    def __iter__(self):
        return iter(self._messages)

    def __getitem__(self, index):
        return self._messages[index]
