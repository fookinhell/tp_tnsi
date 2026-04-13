import pytest
from src.domain.model.role import Role
from src.domain.model.message import Message
from src.domain.model.chat_history import ChatHistory


class TestChatHistory:

    def test_chat_history_creation_should_be_empty(self):
        """Should create an empty chat history."""
        history = ChatHistory()
        assert len(history) == 0
        assert list(history) == []

    def test_chat_history_add_message_should_increase_length(self):
        """Should add a message to chat history."""
        history = ChatHistory()
        msg = Message(role=Role.USER, content="Hello")

        history.add_message(msg)
        assert len(history) == 1
        assert msg in list(history)

    def test_chat_history_add_multiple_messages_should_preserve_all(self):
        """Should add multiple messages in sequence."""
        history = ChatHistory()
        msg1 = Message(role=Role.USER, content="Hi")
        msg2 = Message(role=Role.ASSISTANT, content="Hello!")
        msg3 = Message(role=Role.USER, content="How are you?")

        history.add_message(msg1)
        history.add_message(msg2)
        history.add_message(msg3)

        assert len(history) == 3
        messages = list(history)
        assert messages[0] == msg1
        assert messages[1] == msg2
        assert messages[2] == msg3

    def test_chat_history_preserves_order_when_adding_messages(self):
        """Messages should maintain insertion order."""
        history = ChatHistory()
        messages = [
            Message(role=Role.USER, content=f"Message {i}")
            for i in range(5)
        ]

        for msg in messages:
            history.add_message(msg)

        assert list(history) == messages

    def test_chat_history_get_last_message_should_return_most_recent(self):
        """Should retrieve the last message."""
        history = ChatHistory()
        msg1 = Message(role=Role.USER, content="First")
        msg2 = Message(role=Role.ASSISTANT, content="Second")

        history.add_message(msg1)
        history.add_message(msg2)

        assert history.get_last_message() == msg2

    def test_chat_history_get_last_message_empty_should_return_none(self):
        """Should return None if history is empty."""
        history = ChatHistory()
        assert history.get_last_message() is None

    def test_chat_history_get_user_messages_should_filter_by_role(self):
        """Should retrieve only user messages."""
        history = ChatHistory()
        user_msg1 = Message(role=Role.USER, content="Q1")
        assist_msg = Message(role=Role.ASSISTANT, content="A1")
        user_msg2 = Message(role=Role.USER, content="Q2")

        history.add_message(user_msg1)
        history.add_message(assist_msg)
        history.add_message(user_msg2)

        user_messages = history.get_messages_by_role(Role.USER)
        assert len(user_messages) == 2
        assert user_msg1 in user_messages
        assert user_msg2 in user_messages
        assert assist_msg not in user_messages

    def test_chat_history_get_assistant_messages_should_filter_by_role(self):
        """Should retrieve only assistant messages."""
        history = ChatHistory()
        user_msg = Message(role=Role.USER, content="Q")
        assist_msg1 = Message(role=Role.ASSISTANT, content="A1")
        assist_msg2 = Message(role=Role.ASSISTANT, content="A2")

        history.add_message(user_msg)
        history.add_message(assist_msg1)
        history.add_message(assist_msg2)

        assist_messages = history.get_messages_by_role(Role.ASSISTANT)
        assert len(assist_messages) == 2
        assert assist_msg1 in assist_messages
        assert assist_msg2 in assist_messages

    def test_chat_history_get_system_messages_should_filter_by_role(self):
        """Should retrieve only system messages."""
        history = ChatHistory()
        system_msg = Message(role=Role.SYSTEM, content="System context")
        user_msg = Message(role=Role.USER, content="Q")

        history.add_message(system_msg)
        history.add_message(user_msg)

        system_messages = history.get_messages_by_role(Role.SYSTEM)
        assert len(system_messages) == 1
        assert system_msg in system_messages

    def test_chat_history_get_context_window_should_return_last_n_messages(self):
        """Should retrieve last N messages for context window."""
        history = ChatHistory()
        messages = [
            Message(role=Role.USER, content=f"Message {i}")
            for i in range(10)
        ]

        for msg in messages:
            history.add_message(msg)

        context = history.get_context_window(3)
        assert len(context) == 3
        assert context == messages[-3:]

    def test_chat_history_get_context_window_exceeds_length_should_return_all(self):
        """Should return all messages if window exceeds history."""
        history = ChatHistory()
        messages = [
            Message(role=Role.USER, content=f"Message {i}")
            for i in range(3)
        ]

        for msg in messages:
            history.add_message(msg)

        context = history.get_context_window(10)
        assert len(context) == 3
        assert context == messages

    def test_chat_history_get_context_window_empty_should_return_empty_list(self):
        """Should return empty list for empty history."""
        history = ChatHistory()
        context = history.get_context_window(5)
        assert context == []

    def test_chat_history_clear_should_remove_all_messages(self):
        """Should clear all messages."""
        history = ChatHistory()
        history.add_message(Message(role=Role.USER, content="Test"))
        history.add_message(Message(role=Role.ASSISTANT, content="Response"))

        assert len(history) > 0
        history.clear()
        assert len(history) == 0

    def test_chat_history_iteration_should_be_supported(self):
        """Should be iterable."""
        history = ChatHistory()
        messages = [
            Message(role=Role.USER, content="Q"),
            Message(role=Role.ASSISTANT, content="A"),
        ]

        for msg in messages:
            history.add_message(msg)

        collected = [msg for msg in history]
        assert collected == messages

    def test_chat_history_indexing_should_access_by_position(self):
        """Should support indexing."""
        history = ChatHistory()
        msg1 = Message(role=Role.USER, content="First")
        msg2 = Message(role=Role.ASSISTANT, content="Second")

        history.add_message(msg1)
        history.add_message(msg2)

        assert history[0] == msg1
        assert history[1] == msg2
        assert history[-1] == msg2

    def test_chat_history_index_out_of_range_should_raise_error(self):
        """Should raise IndexError for out of range index."""
        history = ChatHistory()
        history.add_message(Message(role=Role.USER, content="Test"))

        with pytest.raises(IndexError):
            _ = history[10]
