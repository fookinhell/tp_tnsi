"""
Port: ConversationRepository

Abstract interface for conversation persistence. The domain declares
that it NEEDS to save/load conversations, but does not care whether
the data goes to JSON files, SQLite, PostgreSQL, or the cloud.

This is the Repository pattern applied to hexagonal architecture:
the port lives in the domain, the adapter lives in infrastructure.
"""

from abc import ABC, abstractmethod
from src.domain.model.chat_history import ChatHistory


class ConversationRepository(ABC):
    """
    Abstract contract for conversation storage.

    Adapters (e.g. JSONStorageAdapter, SQLiteStorageAdapter) implement
    this interface in the infrastructure layer.
    """

    @abstractmethod
    def save_conversation(self, conversation_id: str, conversation: ChatHistory) -> None:
        """Persist a conversation history under the given ID."""

    @abstractmethod
    def load_conversation(self, conversation_id: str) -> ChatHistory | None:
        """Load a conversation by ID, or return None if not found."""

    @abstractmethod
    def delete_conversation(self, conversation_id: str) -> None:
        """Delete a conversation by ID. No error if it does not exist."""

    @abstractmethod
    def list_conversations(self) -> list[str]:
        """Return the list of all stored conversation IDs."""
