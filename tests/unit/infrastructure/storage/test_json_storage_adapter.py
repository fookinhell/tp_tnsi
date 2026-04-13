import json
from pathlib import Path

import pytest

from src.domain import ChatHistory, Message, Role
from src.infrastructure.storage import JSONStorageAdapter


@pytest.fixture
def temp_storage_dir(tmp_path):
    storage_dir = tmp_path / "conversations"
    storage_dir.mkdir()
    return storage_dir


@pytest.fixture
def json_adapter(temp_storage_dir):
    return JSONStorageAdapter(storage_dir=str(temp_storage_dir))


@pytest.fixture
def sample_chat_history():
    history = ChatHistory()
    history.add_message(Message(role=Role.USER, content="Hello"))
    history.add_message(Message(role=Role.ASSISTANT, content="Hi there!"))
    return history


class TestJSONStorageAdapterInitialization:
    def test_initialization_should_create_storage_directory(self, tmp_path):
        storage_dir = tmp_path / "new_conversations"
        adapter = JSONStorageAdapter(storage_dir=str(storage_dir))

        assert storage_dir.exists()
        assert adapter.storage_dir == str(storage_dir)

    def test_initialization_with_existing_directory_should_not_fail(self, temp_storage_dir):
        adapter = JSONStorageAdapter(storage_dir=str(temp_storage_dir))
        assert adapter.storage_dir == str(temp_storage_dir)


class TestSaveConversation:
    def test_save_conversation_should_create_json_file(
        self, json_adapter, sample_chat_history, temp_storage_dir
    ):
        json_adapter.save_conversation("test-conv-1", sample_chat_history)
        expected_file = Path(temp_storage_dir) / "test-conv-1.json"
        assert expected_file.exists()

    def test_save_conversation_should_persist_all_messages(
        self, json_adapter, sample_chat_history, temp_storage_dir
    ):
        json_adapter.save_conversation("test-conv-2", sample_chat_history)
        file_path = Path(temp_storage_dir) / "test-conv-2.json"
        with open(file_path, "r") as f:
            data = json.load(f)

        assert len(data["messages"]) == 2
        assert data["messages"][0]["content"] == "Hello"
        assert data["messages"][1]["content"] == "Hi there!"

    def test_save_conversation_should_persist_message_roles(
        self, json_adapter, sample_chat_history, temp_storage_dir
    ):
        json_adapter.save_conversation("test-conv-3", sample_chat_history)
        file_path = Path(temp_storage_dir) / "test-conv-3.json"
        with open(file_path, "r") as f:
            data = json.load(f)

        assert data["messages"][0]["role"] == "USER"
        assert data["messages"][1]["role"] == "ASSISTANT"

    def test_save_conversation_should_overwrite_existing_file(
        self, json_adapter, temp_storage_dir
    ):
        history1 = ChatHistory()
        history1.add_message(Message(role=Role.USER, content="First message"))
        json_adapter.save_conversation("test-conv-4", history1)

        history2 = ChatHistory()
        history2.add_message(Message(role=Role.USER, content="Second message"))
        json_adapter.save_conversation("test-conv-4", history2)

        file_path = Path(temp_storage_dir) / "test-conv-4.json"
        with open(file_path, "r") as f:
            data = json.load(f)

        assert len(data["messages"]) == 1
        assert data["messages"][0]["content"] == "Second message"


class TestLoadConversation:
    def test_load_conversation_should_return_chat_history(
        self, json_adapter, sample_chat_history
    ):
        json_adapter.save_conversation("test-load-1", sample_chat_history)
        loaded = json_adapter.load_conversation("test-load-1")
        assert loaded is not None
        assert len(loaded) == 2

    def test_load_conversation_should_restore_messages_correctly(
        self, json_adapter, sample_chat_history
    ):
        json_adapter.save_conversation("test-load-2", sample_chat_history)
        loaded = json_adapter.load_conversation("test-load-2")
        messages = list(loaded)
        assert messages[0].role == Role.USER
        assert messages[0].content == "Hello"
        assert messages[1].role == Role.ASSISTANT
        assert messages[1].content == "Hi there!"

    def test_load_conversation_with_nonexistent_id_should_return_none(self, json_adapter):
        assert json_adapter.load_conversation("nonexistent") is None

    def test_load_conversation_should_handle_empty_chat_history(self, json_adapter):
        json_adapter.save_conversation("test-empty", ChatHistory())
        loaded = json_adapter.load_conversation("test-empty")
        assert loaded is not None
        assert len(loaded) == 0


class TestDeleteConversation:
    def test_delete_conversation_should_remove_file(
        self, json_adapter, sample_chat_history, temp_storage_dir
    ):
        json_adapter.save_conversation("test-del-1", sample_chat_history)
        json_adapter.delete_conversation("test-del-1")
        assert not (Path(temp_storage_dir) / "test-del-1.json").exists()

    def test_delete_conversation_with_nonexistent_id_should_not_raise_error(self, json_adapter):
        json_adapter.delete_conversation("nonexistent")


class TestListConversations:
    def test_list_conversations_should_return_empty_list_initially(self, json_adapter):
        assert json_adapter.list_conversations() == []

    def test_list_conversations_should_return_all_conversation_ids(
        self, json_adapter, sample_chat_history
    ):
        for cid in ["conv-1", "conv-2", "conv-3"]:
            json_adapter.save_conversation(cid, sample_chat_history)
        convs = json_adapter.list_conversations()
        assert len(convs) == 3
        assert "conv-1" in convs
        assert "conv-2" in convs
        assert "conv-3" in convs

    def test_list_conversations_should_exclude_non_json_files(
        self, json_adapter, sample_chat_history, temp_storage_dir
    ):
        json_adapter.save_conversation("conv-1", sample_chat_history)
        (Path(temp_storage_dir) / "readme.txt").write_text("not a conversation")
        convs = json_adapter.list_conversations()
        assert len(convs) == 1
        assert "conv-1" in convs

    def test_list_conversations_after_deletion_should_reflect_changes(
        self, json_adapter, sample_chat_history
    ):
        json_adapter.save_conversation("conv-1", sample_chat_history)
        json_adapter.save_conversation("conv-2", sample_chat_history)
        json_adapter.delete_conversation("conv-1")
        convs = json_adapter.list_conversations()
        assert len(convs) == 1
        assert "conv-2" in convs
