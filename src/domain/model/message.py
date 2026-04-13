"""
Domain entity: Message

A single message in a conversation. Frozen (immutable) because domain
objects should not change after creation — this prevents accidental
mutation and makes the code easier to reason about.
"""

from dataclasses import dataclass, field
from datetime import datetime

from src.domain.model.role import Role


@dataclass(frozen=True)
class Message:
    """
    Immutable value object representing one message in a conversation.

    Frozen dataclass: once created, a Message cannot be modified.
    This guarantees data integrity throughout the application.
    """

    role: Role
    content: str
    # Auto-generated timestamp — factory via default_factory
    timestamp: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Validate that content is not empty or whitespace-only."""
        if not self.content or not self.content.strip():
            raise ValueError("Message content cannot be empty or whitespace-only")

    def __eq__(self, other):
        """Two messages are equal if they share the same role and content."""
        if not isinstance(other, Message):
            return NotImplemented
        return self.role == other.role and self.content == other.content

    def __hash__(self):
        """Hash based on role and content (consistent with __eq__)."""
        return hash((self.role, self.content))

    def __str__(self):
        """Human-readable representation: [ROLE] content."""
        return f"[{self.role.value}] {self.content}"
