"""
API controller: ChatController

Bridges HTTP requests to domain services. Converts between
Pydantic schemas (API boundary) and domain objects (core).

Uses FastAPI's APIRouter to define routes, which are then
included in the main application via the factory pattern.
"""

from fastapi import APIRouter, HTTPException, Response

from src.api.schemas import (
    ConversationResponse,
    MessageResponse,
    SendMessageRequest,
    SendMessageResponse,
)
from src.domain.model.chat_history import ChatHistory
from src.domain.services.chat_service import ChatService
from src.domain.services.conversation_service import ConversationService


class ChatController:
    """
    REST controller — translates HTTP to domain operations.

    Owns a ChatService and ConversationService, and exposes
    an APIRouter with all conversation-related routes.
    """

    def __init__(self, chat_service: ChatService, conversation_service: ConversationService):
        self._chat_service = chat_service
        self._conversation_service = conversation_service
        self._router = APIRouter(prefix="/api")
        self._register_routes()

    @property
    def router(self) -> APIRouter:
        """Expose the router for inclusion in the FastAPI app."""
        return self._router

    def _register_routes(self):
        """Register all REST routes on the router."""

        @self._router.post("/conversations", status_code=201)
        def create_conversation():
            conversation_id = self._conversation_service.create_conversation()
            return {"conversation_id": conversation_id}

        @self._router.get("/conversations/{conversation_id}")
        def get_conversation(conversation_id: str):
            history = self._conversation_service.load_conversation(conversation_id)
            if history is None:
                raise HTTPException(status_code=404, detail="Conversation not found")
            return ConversationResponse(
                conversation_id=conversation_id,
                messages=[
                    MessageResponse(
                        role=msg.role.value,
                        content=msg.content,
                        timestamp=msg.timestamp.isoformat(),
                    )
                    for msg in history
                ],
            )

        @self._router.delete("/conversations/{conversation_id}", status_code=204)
        def delete_conversation(conversation_id: str):
            self._conversation_service.delete_conversation(conversation_id)
            return Response(status_code=204)

        @self._router.post("/conversations/{conversation_id}/messages")
        def send_message(conversation_id: str, request: SendMessageRequest):
            # Load or create conversation history
            history = self._conversation_service.load_conversation(conversation_id)
            if history is None:
                history = ChatHistory()

            # Delegate to domain service
            assistant_msg = self._chat_service.send_message(request.content, history)

            # Persist updated history
            self._conversation_service.save_conversation(conversation_id, history)

            return SendMessageResponse(
                assistant_message=MessageResponse(
                    role=assistant_msg.role.value,
                    content=assistant_msg.content,
                    timestamp=assistant_msg.timestamp.isoformat(),
                ),
                messages=[
                    MessageResponse(
                        role=msg.role.value,
                        content=msg.content,
                        timestamp=msg.timestamp.isoformat(),
                    )
                    for msg in history
                ],
            )
