"""
API application factory.

The Factory pattern lets us create the FastAPI app with injected
dependencies — this makes testing easy (inject mocks) and keeps
the wiring separate from the business logic.
"""

from fastapi import FastAPI

from src.api.controllers import ChatController
from src.domain.ports.llm_provider import LLMProvider
from src.domain.ports.conversation_repository import ConversationRepository
from src.domain.services.chat_service import ChatService
from src.domain.services.conversation_service import ConversationService


def create_app(llm_provider: LLMProvider, storage: ConversationRepository) -> FastAPI:
    """
    Factory: build a FastAPI app with injected dependencies.

    This is the composition root — where all pieces are wired together.
    """
    app = FastAPI(title="AI Chatbot API", version="1.0.0")

    # Wire domain services with injected adapters
    chat_service = ChatService(llm_provider=llm_provider, storage=storage)
    conversation_service = ConversationService(storage=storage)

    # Create controller and register routes
    controller = ChatController(chat_service, conversation_service)
    app.include_router(controller.router)

    return app


def create_default_app() -> FastAPI:
    """
    Create the app with real adapters — used in production.

    Loads .env for API keys and instantiates concrete adapters.
    """
    from dotenv import load_dotenv

    from src.infrastructure.llm.cohere_adapter import CohereAdapter
    from src.infrastructure.storage.json_storage_adapter import JSONStorageAdapter

    load_dotenv()
    llm_provider = CohereAdapter()
    storage = JSONStorageAdapter()

    return create_app(llm_provider, storage)


app = create_default_app()
