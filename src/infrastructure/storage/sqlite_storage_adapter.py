"""
Infrastructure adapter: SQLiteStorageAdapter

Implements the ConversationRepository port using an SQLite database.
Two tables: 'conversations' (metadata) and 'messages' (content).

Uses a context manager for database connections to ensure
proper resource cleanup — a best practice for any I/O resource.
"""

import sqlite3
from contextlib import contextmanager
from datetime import datetime

from src.domain.model.chat_history import ChatHistory
from src.domain.model.message import Message
from src.domain.model.role import Role
from src.domain.ports.conversation_repository import ConversationRepository


class SQLiteStorageAdapter(ConversationRepository):
    """
    Stores conversations in an SQLite database.

    Schema:
    - conversations: conversation_id (PK), created_at
    - messages: id (PK), conversation_id (FK), role, content, timestamp, message_order
    """

    def __init__(self, db_path: str = "local_data/conversations.db"):
        self.db_path = db_path
        self._init_database()

    @contextmanager
    def _get_connection(self):
        """Context manager for database connections — ensures cleanup."""
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_database(self):
        """Create tables if they do not exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    conversation_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    message_order INTEGER NOT NULL,
                    FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id)
                )
            """)

    def save_conversation(self, conversation_id: str, conversation: ChatHistory) -> None:
        """
        Save a conversation using upsert: delete existing then insert.

        This ensures a clean save even if the conversation already exists.
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Delete existing data (upsert pattern)
            cursor.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
            cursor.execute("DELETE FROM conversations WHERE conversation_id = ?", (conversation_id,))
            # Insert conversation metadata
            cursor.execute(
                "INSERT INTO conversations (conversation_id, created_at) VALUES (?, ?)",
                (conversation_id, datetime.now().isoformat()),
            )
            # Insert messages with order tracking
            for order, msg in enumerate(conversation):
                cursor.execute(
                    "INSERT INTO messages (conversation_id, role, content, timestamp, message_order) VALUES (?, ?, ?, ?, ?)",
                    (conversation_id, msg.role.name, msg.content, msg.timestamp.isoformat(), order),
                )

    def load_conversation(self, conversation_id: str) -> ChatHistory | None:
        """Load a conversation from the database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT conversation_id FROM conversations WHERE conversation_id = ?",
                (conversation_id,),
            )
            if cursor.fetchone() is None:
                return None

            cursor.execute(
                "SELECT role, content, timestamp FROM messages WHERE conversation_id = ? ORDER BY message_order",
                (conversation_id,),
            )
            rows = cursor.fetchall()

        history = ChatHistory()
        for role_name, content, timestamp_str in rows:
            message = Message(
                role=Role[role_name],
                content=content,
                timestamp=datetime.fromisoformat(timestamp_str),
            )
            history.add_message(message)
        return history

    def delete_conversation(self, conversation_id: str) -> None:
        """Delete a conversation and its messages from the database."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
            cursor.execute("DELETE FROM conversations WHERE conversation_id = ?", (conversation_id,))

    def list_conversations(self) -> list[str]:
        """List all conversation IDs."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT conversation_id FROM conversations")
            return [row[0] for row in cursor.fetchall()]
