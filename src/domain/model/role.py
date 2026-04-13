"""
Domain entity: Role

Defines the possible roles in a conversation.
Inherits from str so that Role values serialize naturally to JSON
(e.g. Role.USER becomes "user" without a custom encoder).
"""

from enum import Enum


class Role(str, Enum):
    """Represents who authored a message in the conversation."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
