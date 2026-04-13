"""
Shared test fixtures and configuration for all tests.

This file is automatically discovered by pytest and makes fixtures
available to all test files without needing to import them.
"""

import pytest
from src.domain.model.chat_history import ChatHistory
from src.domain.model.message import Message
from src.domain.model.role import Role


@pytest.fixture
def empty_chat_history():
    """
    Create a fresh, empty ChatHistory instance for each test.

    This ensures test isolation - each test gets its own history.
    """
    return ChatHistory()


@pytest.fixture
def sample_chat_history():
    """
    Create a ChatHistory with sample messages for testing.

    Contains a typical conversation pattern:
    - User question
    - Assistant response
    - Follow-up user question
    """
    history = ChatHistory()
    history.add_message(Message(role=Role.USER, content="Hello, how are you?"))
    history.add_message(Message(role=Role.ASSISTANT, content="I'm doing well, thank you!"))
    history.add_message(Message(role=Role.USER, content="Can you help me with Python?"))
    return history


@pytest.fixture
def sample_user_message():
    """Create a sample user message for testing."""
    return Message(role=Role.USER, content="This is a test message")


@pytest.fixture
def sample_assistant_message():
    """Create a sample assistant message for testing."""
    return Message(role=Role.ASSISTANT, content="This is a test response")
