"""
Domain service: ConversationService

Manages the lifecycle of conversations: create, load, save, delete, list.

Depends on the ConversationRepository port — the domain does not know
whether conversations are stored in JSON files, SQLite, or the cloud.
"""

import uuid

from src.domain.model.chat_history import ChatHistory
from src.domain.ports.conversation_repository import ConversationRepository


class ConversationService:
    """
    Manages conversation lifecycle through the repository port.

    Uses UUID4 to generate unique conversation identifiers.
    """

    def __init__(self, storage: ConversationRepository):
        self._storage = storage

    def create_conversation(self) -> str:
        """Create a new conversation with a unique ID and persist it."""
        conversation_id = str(uuid.uuid4())
        self._storage.save_conversation(conversation_id, ChatHistory())
        return conversation_id

    def load_conversation(self, conversation_id: str) -> ChatHistory | None:
        """Load a conversation by ID."""
        return self._storage.load_conversation(conversation_id)

    def save_conversation(self, conversation_id: str, history: ChatHistory) -> None:
        """Save a conversation."""
        self._storage.save_conversation(conversation_id, history)

    def delete_conversation(self, conversation_id: str) -> None:
        """Delete a conversation."""
        self._storage.delete_conversation(conversation_id)

    def list_conversations(self) -> list[str]:
        """List all conversation IDs."""
        return self._storage.list_conversations()
