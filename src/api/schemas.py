"""
API schemas: Pydantic models for request/response validation.

Pydantic enforces data validation at the API boundary.
The domain layer never sees these models — they exist only
to validate HTTP input/output and are converted to/from
domain objects in the controller.
"""

from pydantic import BaseModel, field_validator


class SendMessageRequest(BaseModel):
    """Validate incoming message content."""
    content: str

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Content must not be empty or blank")
        return value


class MessageResponse(BaseModel):
    """Serialize a single message for the API response."""
    role: str
    content: str
    timestamp: str


class ConversationResponse(BaseModel):
    """Serialize a full conversation."""
    conversation_id: str
    messages: list[MessageResponse]


class SendMessageResponse(BaseModel):
    """Response after sending a message — includes the assistant reply."""
    assistant_message: MessageResponse
    messages: list[MessageResponse]
