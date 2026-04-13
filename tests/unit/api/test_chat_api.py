from fastapi.testclient import TestClient

from src.api.app import create_app
from src.domain.model.chat_history import ChatHistory


def test_post_message_should_return_assistant_message(
    mock_llm_provider, mock_storage_service
):
    mock_storage_service.load_conversation.return_value = None
    mock_llm_provider.generate_response.return_value = "Hello from LLM"

    app = create_app(mock_llm_provider, mock_storage_service)
    client = TestClient(app)

    response = client.post(
        "/api/conversations/conv-1/messages", json={"content": "Hi"}
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["assistant_message"]["role"] == "assistant"
    assert payload["assistant_message"]["content"] == "Hello from LLM"
    assert len(payload["messages"]) == 2

    mock_storage_service.load_conversation.assert_called_once_with("conv-1")
    mock_storage_service.save_conversation.assert_called_once()

    saved_history = mock_storage_service.save_conversation.call_args[0][1]
    assert isinstance(saved_history, ChatHistory)
    assert len(saved_history) == 2


def test_post_message_should_reject_blank_content(
    mock_llm_provider, mock_storage_service
):
    app = create_app(mock_llm_provider, mock_storage_service)
    client = TestClient(app)

    response = client.post(
        "/api/conversations/conv-blank/messages", json={"content": "   "}
    )

    assert response.status_code == 422


def test_get_conversation_should_return_404_when_missing(mock_storage_service, mock_llm_provider):
    mock_storage_service.load_conversation.return_value = None

    app = create_app(mock_llm_provider, mock_storage_service)
    client = TestClient(app)

    response = client.get("/api/conversations/unknown")

    assert response.status_code == 404


def test_get_conversation_should_return_messages(
    sample_chat_history, mock_storage_service, mock_llm_provider
):
    mock_storage_service.load_conversation.return_value = sample_chat_history

    app = create_app(mock_llm_provider, mock_storage_service)
    client = TestClient(app)

    response = client.get("/api/conversations/conv-2")

    assert response.status_code == 200
    payload = response.json()
    assert payload["conversation_id"] == "conv-2"
    assert len(payload["messages"]) == len(sample_chat_history)


def test_delete_conversation_should_call_storage(mock_storage_service, mock_llm_provider):
    app = create_app(mock_llm_provider, mock_storage_service)
    client = TestClient(app)

    response = client.delete("/api/conversations/conv-3")

    assert response.status_code == 204
    mock_storage_service.delete_conversation.assert_called_once_with("conv-3")


def test_create_conversation_should_persist_empty_history(
    mock_storage_service, mock_llm_provider
):
    mock_storage_service.load_conversation.return_value = None

    app = create_app(mock_llm_provider, mock_storage_service)
    client = TestClient(app)

    response = client.post("/api/conversations")

    assert response.status_code == 201
    payload = response.json()
    assert payload["conversation_id"]

    mock_storage_service.save_conversation.assert_called_once()
    saved_history = mock_storage_service.save_conversation.call_args[0][1]
    assert isinstance(saved_history, ChatHistory)
    assert len(saved_history) == 0
