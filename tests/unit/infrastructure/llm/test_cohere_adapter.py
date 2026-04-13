import os
from unittest.mock import MagicMock, patch

import pytest

from src.domain import ChatHistory, Message, Role
from src.infrastructure.llm import CohereAdapter


@pytest.fixture
def mock_cohere_client():
    with patch("src.infrastructure.llm.cohere_adapter.cohere.ClientV2") as mock_class:
        mock_client = MagicMock()
        mock_class.return_value = mock_client

        mock_response = MagicMock()
        text_content = MagicMock()
        text_content.type = "text"
        text_content.text = "Response"
        mock_response.message.content = [text_content]
        mock_client.chat.return_value = mock_response

        yield mock_client, mock_class


class TestCohereAdapterInitialization:
    def test_initialization_with_api_key_parameter_should_create_client(self):
        adapter = CohereAdapter(api_key="test-key-123")
        assert adapter.api_key == "test-key-123"
        assert adapter.model == "command-a-03-2025"
        assert adapter.temperature == 0.3

    def test_initialization_with_custom_model_should_set_model(self):
        adapter = CohereAdapter(api_key="test-key", model="custom-model")
        assert adapter.model == "custom-model"

    def test_initialization_with_custom_temperature_should_set_temperature(self):
        adapter = CohereAdapter(api_key="test-key", temperature=0.8)
        assert adapter.temperature == 0.8

    def test_initialization_with_custom_max_tokens_should_set_max_tokens(self):
        adapter = CohereAdapter(api_key="test-key", max_tokens=500)
        assert adapter.max_tokens == 500

    @patch.dict(os.environ, {"COHERE_API_KEY": "env-test-key"})
    def test_initialization_without_api_key_should_use_environment_variable(self):
        adapter = CohereAdapter()
        assert adapter.api_key == "env-test-key"

    def test_initialization_without_api_key_and_no_env_should_raise_error(self):
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="COHERE_API_KEY not provided"):
                CohereAdapter()


class TestMessageConversion:
    def test_convert_user_message_should_map_role_correctly(self):
        message = Message(role=Role.USER, content="Hello")
        converted = CohereAdapter._convert_message(message)
        assert converted["role"] == "user"
        assert converted["content"] == "Hello"

    def test_convert_assistant_message_should_map_role_correctly(self):
        message = Message(role=Role.ASSISTANT, content="Hi there")
        converted = CohereAdapter._convert_message(message)
        assert converted["role"] == "assistant"
        assert converted["content"] == "Hi there"

    def test_convert_system_message_should_map_role_correctly(self):
        message = Message(role=Role.SYSTEM, content="System prompt")
        converted = CohereAdapter._convert_message(message)
        assert converted["role"] == "system"
        assert converted["content"] == "System prompt"


class TestGenerateResponse:
    def test_generate_response_with_single_message_should_call_cohere_api(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        text_item = MagicMock()
        text_item.type = "text"
        text_item.text = "Generated response"
        mock_client.chat.return_value.message.content = [text_item]

        adapter = CohereAdapter(api_key="test-key")
        messages = [Message(role=Role.USER, content="What is AI?")]

        response = adapter.generate_response(messages)

        assert response == "Generated response"
        mock_client.chat.assert_called_once()

    def test_generate_response_should_pass_correct_model_to_cohere(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        adapter = CohereAdapter(api_key="test-key", model="custom-model")
        messages = [Message(role=Role.USER, content="Hello")]

        adapter.generate_response(messages)

        call_kwargs = mock_client.chat.call_args[1]
        assert call_kwargs["model"] == "custom-model"

    def test_generate_response_should_pass_temperature_to_cohere(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        adapter = CohereAdapter(api_key="test-key", temperature=0.9)
        messages = [Message(role=Role.USER, content="Hello")]

        adapter.generate_response(messages)

        call_kwargs = mock_client.chat.call_args[1]
        assert call_kwargs["temperature"] == 0.9

    def test_generate_response_should_include_max_tokens_if_set(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        adapter = CohereAdapter(api_key="test-key", max_tokens=100)
        messages = [Message(role=Role.USER, content="Hello")]

        adapter.generate_response(messages)

        call_kwargs = mock_client.chat.call_args[1]
        assert call_kwargs["max_tokens"] == 100

    def test_generate_response_should_not_include_max_tokens_if_none(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        adapter = CohereAdapter(api_key="test-key", max_tokens=None)
        messages = [Message(role=Role.USER, content="Hello")]

        adapter.generate_response(messages)

        call_kwargs = mock_client.chat.call_args[1]
        assert "max_tokens" not in call_kwargs

    def test_generate_response_with_multiple_messages_should_format_all(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        adapter = CohereAdapter(api_key="test-key")
        messages = [
            Message(role=Role.USER, content="Hello"),
            Message(role=Role.ASSISTANT, content="Hi there"),
            Message(role=Role.USER, content="How are you?"),
        ]

        adapter.generate_response(messages)

        call_kwargs = mock_client.chat.call_args[1]
        assert len(call_kwargs["messages"]) == 3
        assert call_kwargs["messages"][0]["role"] == "user"
        assert call_kwargs["messages"][1]["role"] == "assistant"
        assert call_kwargs["messages"][2]["role"] == "user"

    def test_generate_response_when_message_is_none_should_raise_error(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        mock_response = MagicMock()
        mock_response.message = None
        mock_client.chat.return_value = mock_response

        adapter = CohereAdapter(api_key="test-key")
        messages = [Message(role=Role.USER, content="Hello")]

        with pytest.raises(ValueError, match="No text content in response from Cohere API"):
            adapter.generate_response(messages)

    def test_generate_response_when_content_is_empty_should_raise_error(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        mock_response = MagicMock()
        mock_response.message = MagicMock()
        mock_response.message.content = None
        mock_client.chat.return_value = mock_response

        adapter = CohereAdapter(api_key="test-key")
        messages = [Message(role=Role.USER, content="Hello")]

        with pytest.raises(ValueError, match="No text content in response from Cohere API"):
            adapter.generate_response(messages)

    def test_generate_response_when_content_is_empty_list_should_raise_error(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        mock_response = MagicMock()
        mock_response.message = MagicMock()
        mock_response.message.content = []
        mock_client.chat.return_value = mock_response

        adapter = CohereAdapter(api_key="test-key")
        messages = [Message(role=Role.USER, content="Hello")]

        with pytest.raises(ValueError, match="No text content in response from Cohere API"):
            adapter.generate_response(messages)

    def test_generate_response_when_content_is_thinking_block_should_raise_error(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        mock_response = MagicMock()
        mock_response.message = MagicMock()

        thinking_item = MagicMock()
        thinking_item.type = "thinking"
        thinking_item.thinking = "Let me think about this..."

        mock_response.message.content = [thinking_item]
        mock_client.chat.return_value = mock_response

        adapter = CohereAdapter(api_key="test-key")
        messages = [Message(role=Role.USER, content="Hello")]

        with pytest.raises(ValueError, match="No text content in response from Cohere API"):
            adapter.generate_response(messages)

    def test_generate_response_with_thinking_and_text_should_return_text(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        mock_response = MagicMock()
        mock_response.message = MagicMock()

        thinking_item = MagicMock()
        thinking_item.type = "thinking"
        text_item = MagicMock()
        text_item.type = "text"
        text_item.text = "Here's my answer"

        mock_response.message.content = [thinking_item, text_item]
        mock_client.chat.return_value = mock_response

        adapter = CohereAdapter(api_key="test-key")
        messages = [Message(role=Role.USER, content="Hello")]

        response = adapter.generate_response(messages)
        assert response == "Here's my answer"


class TestContextHandling:
    def test_generate_response_with_context_should_append_context_message(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        adapter = CohereAdapter(api_key="test-key")
        messages = [Message(role=Role.USER, content="Tell me about this")]
        context = ["Document 1: ...", "Document 2: ..."]

        adapter.generate_response(messages, context=context)

        call_kwargs = mock_client.chat.call_args[1]
        assert len(call_kwargs["messages"]) == 2
        last_message = call_kwargs["messages"][-1]
        assert last_message["role"] == "user"
        assert "Context:" in last_message["content"]
        assert "Document 1:" in last_message["content"]
        assert "Document 2:" in last_message["content"]

    def test_generate_response_without_context_should_not_append_context(
        self, mock_cohere_client
    ):
        mock_client, _ = mock_cohere_client
        adapter = CohereAdapter(api_key="test-key")
        messages = [Message(role=Role.USER, content="Hello")]

        adapter.generate_response(messages, context=None)

        call_kwargs = mock_client.chat.call_args[1]
        assert len(call_kwargs["messages"]) == 1
