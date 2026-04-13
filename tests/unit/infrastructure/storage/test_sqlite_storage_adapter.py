import sqlite3
from contextlib import contextmanager

import pytest

from src.domain import ChatHistory, Message, Role
from src.infrastructure.storage import SQLiteStorageAdapter


@pytest.fixture
def temp_db_path(tmp_path):
    return tmp_path / "test_conversations.db"


@pytest.fixture
def sqlite_adapter(temp_db_path):
    return SQLiteStorageAdapter(db_path=str(temp_db_path))


@pytest.fixture
def sample_chat_history():
    history = ChatHistory()
    history.add_message(Message(role=Role.USER, content="Hello"))
    history.add_message(Message(role=Role.ASSISTANT, content="Hi there!"))
    return history


@pytest.fixture
def db_connection(temp_db_path):
    @contextmanager
    def _connection():
        conn = sqlite3.connect(temp_db_path)
        try:
            yield conn.cursor()
        finally:
            conn.close()
    return _connection


class TestSQLiteStorageAdapterInitialization:
    def test_initialization_should_create_database_file(self, tmp_path):
        db_path = tmp_path / "new_conversations.db"
        adapter = SQLiteStorageAdapter(db_path=str(db_path))
        assert db_path.exists()
        assert adapter.db_path == str(db_path)

    def test_initialization_should_create_tables(self, sqlite_adapter, db_connection):
        with db_connection() as cursor:
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='conversations'")
            assert cursor.fetchone() is not None
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='messages'")
            assert cursor.fetchone() is not None

    def test_initialization_with_existing_database_should_not_fail(self, temp_db_path):
        SQLiteStorageAdapter(db_path=str(temp_db_path))
        SQLiteStorageAdapter(db_path=str(temp_db_path))


class TestSaveConversation:
    def test_save_conversation_should_store_in_database(
        self, sqlite_adapter, sample_chat_history, db_connection
    ):
        sqlite_adapter.save_conversation("test-conv-1", sample_chat_history)
        with db_connection() as cursor:
            cursor.execute("SELECT conversation_id FROM conversations WHERE conversation_id = ?", ("test-conv-1",))
            assert cursor.fetchone() is not None

    def test_save_conversation_should_persist_all_messages(
        self, sqlite_adapter, sample_chat_history, db_connection
    ):
        sqlite_adapter.save_conversation("test-conv-2", sample_chat_history)
        with db_connection() as cursor:
            cursor.execute("SELECT content FROM messages WHERE conversation_id = ? ORDER BY message_order", ("test-conv-2",))
            messages = cursor.fetchall()
        assert len(messages) == 2
        assert messages[0][0] == "Hello"
        assert messages[1][0] == "Hi there!"

    def test_save_conversation_should_persist_message_roles(
        self, sqlite_adapter, sample_chat_history, db_connection
    ):
        sqlite_adapter.save_conversation("test-conv-3", sample_chat_history)
        with db_connection() as cursor:
            cursor.execute("SELECT role FROM messages WHERE conversation_id = ? ORDER BY message_order", ("test-conv-3",))
            roles = cursor.fetchall()
        assert roles[0][0] == "USER"
        assert roles[1][0] == "ASSISTANT"

    def test_save_conversation_should_overwrite_existing_conversation(self, sqlite_adapter):
        history1 = ChatHistory()
        history1.add_message(Message(role=Role.USER, content="First message"))
        sqlite_adapter.save_conversation("test-conv-4", history1)

        history2 = ChatHistory()
        history2.add_message(Message(role=Role.USER, content="Second message"))
        sqlite_adapter.save_conversation("test-conv-4", history2)

        loaded = sqlite_adapter.load_conversation("test-conv-4")
        assert len(loaded) == 1
        assert list(loaded)[0].content == "Second message"


class TestLoadConversation:
    def test_load_conversation_should_return_chat_history(
        self, sqlite_adapter, sample_chat_history
    ):
        sqlite_adapter.save_conversation("test-load-1", sample_chat_history)
        loaded = sqlite_adapter.load_conversation("test-load-1")
        assert loaded is not None
        assert len(loaded) == 2

    def test_load_conversation_should_restore_messages_correctly(
        self, sqlite_adapter, sample_chat_history
    ):
        sqlite_adapter.save_conversation("test-load-2", sample_chat_history)
        loaded = sqlite_adapter.load_conversation("test-load-2")
        messages = list(loaded)
        assert messages[0].role == Role.USER
        assert messages[0].content == "Hello"
        assert messages[1].role == Role.ASSISTANT
        assert messages[1].content == "Hi there!"

    def test_load_conversation_should_maintain_message_order(self, sqlite_adapter):
        history = ChatHistory()
        for i in range(3):
            role = Role.USER if i % 2 == 0 else Role.ASSISTANT
            history.add_message(Message(role=role, content=f"Message {i}"))
        sqlite_adapter.save_conversation("test-order", history)

        loaded = sqlite_adapter.load_conversation("test-order")
        messages = list(loaded)
        for i in range(3):
            assert messages[i].content == f"Message {i}"

    def test_load_conversation_with_nonexistent_id_should_return_none(self, sqlite_adapter):
        assert sqlite_adapter.load_conversation("nonexistent") is None

    def test_load_conversation_should_handle_empty_chat_history(self, sqlite_adapter):
        sqlite_adapter.save_conversation("test-empty", ChatHistory())
        loaded = sqlite_adapter.load_conversation("test-empty")
        assert loaded is not None
        assert len(loaded) == 0


class TestDeleteConversation:
    def test_delete_conversation_should_remove_from_database(
        self, sqlite_adapter, sample_chat_history, db_connection
    ):
        sqlite_adapter.save_conversation("test-del-1", sample_chat_history)
        sqlite_adapter.delete_conversation("test-del-1")
        with db_connection() as cursor:
            cursor.execute("SELECT conversation_id FROM conversations WHERE conversation_id = ?", ("test-del-1",))
            assert cursor.fetchone() is None

    def test_delete_conversation_should_remove_associated_messages(
        self, sqlite_adapter, sample_chat_history, db_connection
    ):
        sqlite_adapter.save_conversation("test-del-2", sample_chat_history)
        sqlite_adapter.delete_conversation("test-del-2")
        with db_connection() as cursor:
            cursor.execute("SELECT COUNT(*) FROM messages WHERE conversation_id = ?", ("test-del-2",))
            assert cursor.fetchone()[0] == 0

    def test_delete_conversation_with_nonexistent_id_should_not_raise_error(self, sqlite_adapter):
        sqlite_adapter.delete_conversation("nonexistent")


class TestListConversations:
    def test_list_conversations_should_return_empty_list_initially(self, sqlite_adapter):
        assert sqlite_adapter.list_conversations() == []

    def test_list_conversations_should_return_all_conversation_ids(
        self, sqlite_adapter, sample_chat_history
    ):
        for cid in ["conv-1", "conv-2", "conv-3"]:
            sqlite_adapter.save_conversation(cid, sample_chat_history)
        convs = sqlite_adapter.list_conversations()
        assert len(convs) == 3
        assert set(convs) == {"conv-1", "conv-2", "conv-3"}

    def test_list_conversations_after_deletion_should_reflect_changes(
        self, sqlite_adapter, sample_chat_history
    ):
        sqlite_adapter.save_conversation("conv-1", sample_chat_history)
        sqlite_adapter.save_conversation("conv-2", sample_chat_history)
        sqlite_adapter.delete_conversation("conv-1")
        convs = sqlite_adapter.list_conversations()
        assert len(convs) == 1
        assert "conv-2" in convs
