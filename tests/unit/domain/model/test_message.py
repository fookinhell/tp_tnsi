import pytest
from datetime import datetime
from src.domain.model.role import Role
from src.domain.model.message import Message


class TestMessage:
    def test_message_creation(self):
        msg = Message(role=Role.USER, content="Hello, chatbot!")
        assert msg.role == Role.USER
        assert msg.content == "Hello, chatbot!"

    def test_message_has_timestamp(self):
        before = datetime.now()
        msg = Message(role=Role.USER, content="Hello")
        after = datetime.now()
        assert hasattr(msg, "timestamp")
        assert before <= msg.timestamp <= after

    def test_message_immutability(self):
        msg = Message(role=Role.USER, content="Hello")
        with pytest.raises(AttributeError):
            msg.content = "Goodbye"

    def test_message_role_immutability(self):
        msg = Message(role=Role.USER, content="Hello")
        with pytest.raises(AttributeError):
            msg.role = Role.ASSISTANT

    def test_message_empty_content_not_allowed(self):
        with pytest.raises(ValueError):
            Message(role=Role.USER, content="")

    def test_message_whitespace_content_not_allowed(self):
        with pytest.raises(ValueError):
            Message(role=Role.USER, content="   \n  \t  ")

    def test_message_with_custom_timestamp(self):
        custom_time = datetime(2026, 1, 17, 10, 30, 0)
        msg = Message(
            role=Role.ASSISTANT,
            content="Response",
            timestamp=custom_time
        )
        assert msg.timestamp == custom_time

    def test_message_string_representation(self):
        msg = Message(role=Role.USER, content="Test message")
        str_repr = str(msg)
        assert "user" in str_repr.lower() or "USER" in str_repr
        assert "Test message" in str_repr

    def test_message_equality(self):
        msg1 = Message(role=Role.USER, content="Same content")
        msg2 = Message(role=Role.USER, content="Same content")
        assert msg1 == msg2

    def test_message_inequality_different_content(self):
        msg1 = Message(role=Role.USER, content="Content 1")
        msg2 = Message(role=Role.USER, content="Content 2")
        assert msg1 != msg2

    def test_message_inequality_different_role(self):
        msg1 = Message(role=Role.USER, content="Same content")
        msg2 = Message(role=Role.ASSISTANT, content="Same content")
        assert msg1 != msg2
