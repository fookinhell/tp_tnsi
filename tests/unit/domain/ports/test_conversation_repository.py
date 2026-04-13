import pytest
from abc import ABC
from src.domain.ports.conversation_repository import ConversationRepository
from src.domain.model.chat_history import ChatHistory
from src.domain.model.message import Message
from src.domain.model.role import Role


class MockConversationRepository(ConversationRepository):
    """Concrete implementation for testing the abstract interface."""

    def __init__(self):
        self._storage = {}

    def save_conversation(self, conversation_id: str, conversation: ChatHistory) -> None:
        self._storage[conversation_id] = conversation

    def load_conversation(self, conversation_id: str) -> ChatHistory | None:
        return self._storage.get(conversation_id)

    def delete_conversation(self, conversation_id: str) -> None:
        if conversation_id in self._storage:
            del self._storage[conversation_id]

    def list_conversations(self) -> list:
        return list(self._storage.keys())


class TestConversationRepositoryInterface:
    """Test suite for ConversationRepository port (interface)."""

    def test_conversation_repository_is_abstract_class(self):
        """Test that ConversationRepository is an abstract base class."""
        assert issubclass(ConversationRepository, ABC)

    def test_conversation_repository_cannot_be_instantiated(self):
        """Test that the abstract class cannot be instantiated directly."""
        with pytest.raises(TypeError):
            ConversationRepository()

    def test_conversation_repository_has_save_conversation_method(self):
        assert hasattr(ConversationRepository, "save_conversation")

    def test_conversation_repository_has_load_conversation_method(self):
        assert hasattr(ConversationRepository, "load_conversation")

    def test_conversation_repository_has_delete_conversation_method(self):
        assert hasattr(ConversationRepository, "delete_conversation")

    def test_conversation_repository_has_list_conversations_method(self):
        assert hasattr(ConversationRepository, "list_conversations")

    def test_concrete_implementation_can_be_created(self):
        storage = MockConversationRepository()
        assert isinstance(storage, ConversationRepository)

    def test_save_conversation_stores_chat_history(self):
        storage = MockConversationRepository()
        history = ChatHistory()
        history.add_message(Message(role=Role.USER, content="Hello"))

        storage.save_conversation("conv_1", history)

        loaded = storage.load_conversation("conv_1")
        assert loaded is not None
        assert len(loaded) == 1

    def test_load_conversation_returns_none_for_nonexistent_id(self):
        storage = MockConversationRepository()
        result = storage.load_conversation("nonexistent")
        assert result is None

    def test_load_conversation_returns_stored_history(self):
        storage = MockConversationRepository()
        history = ChatHistory()
        history.add_message(Message(role=Role.USER, content="Test message"))
        storage.save_conversation("conv_2", history)

        loaded = storage.load_conversation("conv_2")

        assert loaded is not None
        assert loaded is history
        assert len(loaded) == 1
        assert loaded[0].content == "Test message"

    def test_delete_conversation_removes_stored_conversation(self):
        storage = MockConversationRepository()
        history = ChatHistory()
        storage.save_conversation("conv_3", history)

        storage.delete_conversation("conv_3")

        assert storage.load_conversation("conv_3") is None

    def test_delete_conversation_handles_nonexistent_id(self):
        storage = MockConversationRepository()
        storage.delete_conversation("nonexistent")

    def test_list_conversations_returns_empty_list_initially(self):
        storage = MockConversationRepository()
        result = storage.list_conversations()
        assert result == []

    def test_list_conversations_returns_all_conversation_ids(self):
        storage = MockConversationRepository()
        for cid in ["conv_1", "conv_2", "conv_3"]:
            storage.save_conversation(cid, ChatHistory())

        result = storage.list_conversations()

        assert len(result) == 3
        assert "conv_1" in result
        assert "conv_2" in result
        assert "conv_3" in result

    def test_save_conversation_overwrites_existing_conversation(self):
        storage = MockConversationRepository()
        history1 = ChatHistory()
        history1.add_message(Message(role=Role.USER, content="First message"))

        history2 = ChatHistory()
        history2.add_message(Message(role=Role.USER, content="Second message"))

        storage.save_conversation("conv_1", history1)
        storage.save_conversation("conv_1", history2)

        loaded = storage.load_conversation("conv_1")
        assert loaded is not None
        assert len(loaded) == 1
        assert loaded[0].content == "Second message"

    def test_multiple_conversations_can_be_stored_independently(self):
        storage = MockConversationRepository()

        history1 = ChatHistory()
        history1.add_message(Message(role=Role.USER, content="Conversation 1"))
        history2 = ChatHistory()
        history2.add_message(Message(role=Role.USER, content="Conversation 2"))

        storage.save_conversation("conv_1", history1)
        storage.save_conversation("conv_2", history2)

        loaded1 = storage.load_conversation("conv_1")
        loaded2 = storage.load_conversation("conv_2")

        assert loaded1[0].content == "Conversation 1"
        assert loaded2[0].content == "Conversation 2"

    def test_conversation_storage_preserves_message_order(self):
        storage = MockConversationRepository()
        history = ChatHistory()

        for i in range(5):
            history.add_message(Message(role=Role.USER, content=f"Message {i}"))

        storage.save_conversation("conv_1", history)
        loaded = storage.load_conversation("conv_1")

        for i in range(5):
            assert loaded[i].content == f"Message {i}"
