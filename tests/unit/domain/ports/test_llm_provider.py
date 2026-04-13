import pytest
from abc import ABC, abstractmethod
from src.domain.ports.llm_provider import LLMProvider
from src.domain.model.message import Message
from src.domain.model.role import Role


class MockLLMProvider(LLMProvider):
    def __init__(self, behavior=None):
        self.behavior = behavior or (lambda msgs, ctx: "Default response")

    def generate_response(self, messages, context=None):
        return self.behavior(messages, context)


class TestLLMProviderInterface:
    def test_llm_provider_is_abstract_class(self):
        """LLMProvider should be an abstract base class."""
        assert issubclass(LLMProvider, ABC)

    def test_llm_provider_generate_response_is_abstract_method(self):
        """generate_response should be an abstract method."""
        with pytest.raises(TypeError):
            provider = LLMProvider()

    def test_llm_provider_generate_response_signature_should_accept_messages_and_context(self):
        """generate_response should accept messages and optional context."""
        provider = MockLLMProvider(lambda msgs, ctx: "Test response")
        messages = [Message(role=Role.USER, content="Hello")]

        response = provider.generate_response(messages)
        assert isinstance(response, str)

    def test_llm_provider_returns_string_response(self):
        """generate_response should return a string."""
        provider = MockLLMProvider(lambda msgs, ctx: "Response text")
        messages = [Message(role=Role.USER, content="Test")]
        response = provider.generate_response(messages)

        assert isinstance(response, str)

    def test_llm_provider_with_context_should_use_provided_context(self):
        """generate_response should accept optional context."""
        def conditional_behavior(msgs, ctx):
            return f"With context: {ctx}" if ctx else "Without context"

        provider = MockLLMProvider(conditional_behavior)
        messages = [Message(role=Role.USER, content="Question")]

        response1 = provider.generate_response(messages)
        assert response1 == "Without context"

        context_data = ["relevant document 1", "relevant document 2"]
        response2 = provider.generate_response(messages, context=context_data)
        assert "With context" in response2

    def test_llm_provider_handles_empty_messages_should_raise_error(self):
        """generate_response should handle empty message list gracefully."""
        def validating_behavior(msgs, ctx):
            if not msgs:
                raise ValueError("Messages cannot be empty")
            return "Response"

        provider = MockLLMProvider(validating_behavior)

        with pytest.raises(ValueError):
            provider.generate_response([])

    def test_llm_provider_handles_multiple_messages_should_process_all(self):
        """generate_response should handle conversation history."""
        def counting_behavior(msgs, ctx):
            return f"Processed {len(msgs)} messages"

        provider = MockLLMProvider(counting_behavior)
        messages = [
            Message(role=Role.USER, content="First question"),
            Message(role=Role.ASSISTANT, content="First answer"),
            Message(role=Role.USER, content="Follow-up question"),
        ]

        response = provider.generate_response(messages)
        assert "Processed 3 messages" in response
