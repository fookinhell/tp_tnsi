import pytest
from unittest.mock import Mock
from src.domain.services.chat_service import ChatService
from src.domain.model.chat_history import ChatHistory
from src.domain.model.message import Message
from src.domain.model.role import Role
from src.domain.ports.llm_provider import LLMProvider
from src.domain.ports.conversation_repository import ConversationRepository


class TestChatService:
    """Test suite for ChatService following TDD principles."""

    @pytest.fixture
    def mock_llm_provider(self):
        """Create a mock LLM provider for testing."""
        mock = Mock(spec=LLMProvider)
        mock.generate_response.return_value = "This is a mocked response"
        return mock

    @pytest.fixture
    def mock_storage_service(self):
        """Create a mock storage service for testing."""
        return Mock(spec=ConversationRepository)

    @pytest.fixture
    def chat_service(self, mock_llm_provider):
        """Create a ChatService instance with mocked dependencies."""
        return ChatService(llm_provider=mock_llm_provider)

    @pytest.fixture
    def chat_history(self):
        """Create a fresh chat history for each test."""
        return ChatHistory()

    def test_chat_service_initialization_with_llm_provider(self, mock_llm_provider):
        """Test that ChatService can be initialized with just an LLM provider."""
        service = ChatService(llm_provider=mock_llm_provider)
        assert service is not None

    def test_chat_service_initialization_with_all_dependencies(
        self, mock_llm_provider, mock_storage_service
    ):
        """Test that ChatService accepts optional storage and context window size."""
        service = ChatService(
            llm_provider=mock_llm_provider,
            storage=mock_storage_service,
            context_window_size=5,
        )
        assert service is not None

    def test_send_message_adds_user_message_to_history(
        self, chat_service, chat_history
    ):
        """Test that sending a message adds the user message to history."""
        user_content = "Hello, AI!"

        chat_service.send_message(user_content, chat_history)

        assert len(chat_history) >= 1
        assert chat_history[0].role == Role.USER
        assert chat_history[0].content == user_content

    def test_send_message_adds_assistant_response_to_history(
        self, chat_service, chat_history
    ):
        """Test that assistant response is added to history."""
        user_content = "Hello, AI!"

        chat_service.send_message(user_content, chat_history)

        assert len(chat_history) == 2
        assert chat_history[1].role == Role.ASSISTANT
        assert chat_history[1].content == "This is a mocked response"

    def test_send_message_calls_llm_provider_with_correct_messages(
        self, mock_llm_provider, chat_history
    ):
        """Test that the LLM provider is called with the correct message list."""
        service = ChatService(llm_provider=mock_llm_provider)
        user_content = "What is AI?"

        service.send_message(user_content, chat_history)

        mock_llm_provider.generate_response.assert_called_once()
        call_args = mock_llm_provider.generate_response.call_args
        messages_arg = call_args[0][0]

        assert len(messages_arg) == 1
        assert messages_arg[0].role == Role.USER
        assert messages_arg[0].content == user_content

    def test_send_message_returns_assistant_message(self, chat_service, chat_history):
        """Test that send_message returns the assistant's message."""
        user_content = "Tell me a joke"

        response = chat_service.send_message(user_content, chat_history)

        assert isinstance(response, Message)
        assert response.role == Role.ASSISTANT
        assert response.content == "This is a mocked response"

    def test_send_message_with_context(self, mock_llm_provider, chat_history):
        """Test that context is passed to the LLM provider."""
        service = ChatService(llm_provider=mock_llm_provider)
        user_content = "Explain this"
        context = ["Context item 1", "Context item 2"]

        service.send_message(user_content, chat_history, context=context)

        call_args = mock_llm_provider.generate_response.call_args
        assert call_args.kwargs.get("context") == context

    def test_send_message_respects_context_window_size(self, mock_llm_provider):
        """Test that only the specified number of recent messages are sent to LLM."""
        service = ChatService(llm_provider=mock_llm_provider, context_window_size=2)
        history = ChatHistory()

        for i in range(5):
            msg = Message(role=Role.USER if i % 2 == 0 else Role.ASSISTANT, content=f"Message {i}")
            history.add_message(msg)

        service.send_message("New message", history)

        call_args = mock_llm_provider.generate_response.call_args
        messages_arg = call_args[0][0]

        # Context window of 2 applied after adding user message to history
        assert len(messages_arg) == 2

    def test_send_message_with_empty_content_raises_error(
        self, chat_service, chat_history
    ):
        """Test that sending empty content raises appropriate error."""
        with pytest.raises(ValueError):
            chat_service.send_message("", chat_history)

    def test_send_message_with_whitespace_only_raises_error(
        self, chat_service, chat_history
    ):
        """Test that sending whitespace-only content raises appropriate error."""
        with pytest.raises(ValueError):
            chat_service.send_message("   ", chat_history)

    def test_send_message_preserves_message_order(self, chat_service):
        """Test that multiple messages maintain correct order."""
        history = ChatHistory()

        chat_service.send_message("First message", history)
        chat_service.send_message("Second message", history)
        chat_service.send_message("Third message", history)

        assert len(history) == 6  # 3 user + 3 assistant messages
        assert history[0].content == "First message"
        assert history[2].content == "Second message"
        assert history[4].content == "Third message"

    def test_send_message_handles_llm_provider_errors(self, mock_llm_provider, chat_history):
        """Test that errors from LLM provider are properly propagated."""
        mock_llm_provider.generate_response.side_effect = Exception("API Error")
        service = ChatService(llm_provider=mock_llm_provider)

        with pytest.raises(Exception) as exc_info:
            service.send_message("Hello", chat_history)

        assert "API Error" in str(exc_info.value)

    def test_different_context_window_sizes(self, mock_llm_provider):
        """Test various context window sizes."""
        for window_size in [1, 5, 10, 50]:
            service = ChatService(
                llm_provider=mock_llm_provider, context_window_size=window_size
            )
            history = ChatHistory()

            for i in range(window_size + 5):
                msg = Message(
                    role=Role.USER if i % 2 == 0 else Role.ASSISTANT,
                    content=f"Msg {i}"
                )
                history.add_message(msg)

            service.send_message("Test", history)

            call_args = mock_llm_provider.generate_response.call_args
            messages_arg = call_args[0][0]

            # Context window applied after adding user message to history
            assert len(messages_arg) == window_size
