"""
Infrastructure adapter: JSONStorageAdapter

Implements the ConversationRepository port using JSON files.
Each conversation is stored as a separate .json file in a directory.

This is a simple, human-readable storage solution — great for
development and debugging.
"""

import json
from datetime import datetime
from pathlib import Path

from src.domain.model.chat_history import ChatHistory
from src.domain.model.message import Message
from src.domain.model.role import Role
from src.domain.ports.conversation_repository import ConversationRepository


class JSONStorageAdapter(ConversationRepository):
    """
    Stores conversations as JSON files on disk.

    Each conversation gets its own file: {conversation_id}.json
    """

    def __init__(self, storage_dir: str = "local_data/conversations"):
        self.storage_dir = storage_dir
        # Create the directory if it does not exist
        Path(self.storage_dir).mkdir(parents=True, exist_ok=True)

    def save_conversation(self, conversation_id: str, conversation: ChatHistory) -> None:
        """Serialize conversation to JSON and write to file."""
        file_path = Path(self.storage_dir) / f"{conversation_id}.json"
        data = {
            "messages": [
                {
                    "role": msg.role.name,
                    "content": msg.content,
                    "timestamp": msg.timestamp.isoformat(),
                }
                for msg in conversation
            ]
        }
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_conversation(self, conversation_id: str) -> ChatHistory | None:
        """Read JSON file and reconstruct ChatHistory."""
        file_path = Path(self.storage_dir) / f"{conversation_id}.json"
        if not file_path.exists():
            return None

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        history = ChatHistory()
        for msg_data in data["messages"]:
            message = Message(
                role=Role[msg_data["role"]],
                content=msg_data["content"],
                timestamp=datetime.fromisoformat(msg_data["timestamp"]),
            )
            history.add_message(message)
        return history

    def delete_conversation(self, conversation_id: str) -> None:
        """Delete the JSON file for the given conversation."""
        file_path = Path(self.storage_dir) / f"{conversation_id}.json"
        if file_path.exists():
            file_path.unlink()

    def list_conversations(self) -> list[str]:
        """List all conversation IDs by scanning .json files."""
        return [
            f.stem
            for f in Path(self.storage_dir).glob("*.json")
        ]
