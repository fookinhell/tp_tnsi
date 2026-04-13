from src.domain.model.chat_history import ChatHistory
from src.domain.services.conversation_service import ConversationService


def test_create_conversation_should_persist_empty_history(mock_storage_service):
    mock_storage_service.load_conversation.return_value = None
    service = ConversationService(storage=mock_storage_service)

    conversation_id = service.create_conversation()

    assert conversation_id
    mock_storage_service.save_conversation.assert_called_once()
    saved_history = mock_storage_service.save_conversation.call_args[0][1]
    assert isinstance(saved_history, ChatHistory)
    assert len(saved_history) == 0


def test_load_conversation_should_return_storage_value(mock_storage_service):
    service = ConversationService(storage=mock_storage_service)

    service.load_conversation("conv-1")

    mock_storage_service.load_conversation.assert_called_once_with("conv-1")


def test_save_conversation_should_delegate_to_storage(
    mock_storage_service, sample_chat_history
):
    service = ConversationService(storage=mock_storage_service)

    service.save_conversation("conv-2", sample_chat_history)

    mock_storage_service.save_conversation.assert_called_once_with(
        "conv-2", sample_chat_history
    )


def test_delete_conversation_should_delegate_to_storage(mock_storage_service):
    service = ConversationService(storage=mock_storage_service)

    service.delete_conversation("conv-3")

    mock_storage_service.delete_conversation.assert_called_once_with("conv-3")


def test_list_conversations_should_delegate_to_storage(mock_storage_service):
    service = ConversationService(storage=mock_storage_service)

    service.list_conversations()

    mock_storage_service.list_conversations.assert_called_once()
