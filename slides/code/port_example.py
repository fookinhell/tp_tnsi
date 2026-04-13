"""
Exemple de port (interface) dans l'architecture hexagonale.

Le port définit un CONTRAT : "j'ai besoin d'un service
qui génère du texte à partir de messages".

Il ne dit PAS comment le faire. C'est le rôle de l'adapter.
"""
from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Port : j'ai besoin de générer du texte."""

    @abstractmethod
    def generate_response(self, messages: list) -> str:
        """Génère une réponse à partir d'un historique de messages."""
        ...


class ConversationRepository(ABC):
    """Port : j'ai besoin de sauvegarder et charger des conversations."""

    @abstractmethod
    def save_conversation(self, conversation_id: str, history) -> None:
        ...

    @abstractmethod
    def load_conversation(self, conversation_id: str):
        ...

    @abstractmethod
    def delete_conversation(self, conversation_id: str) -> None:
        ...

    @abstractmethod
    def list_conversations(self) -> list[str]:
        ...


# Ces interfaces vivent dans le DOMAINE.
# Elles ne savent rien de Cohere, de SQLite ou de JSON.
# Elles décrivent un BESOIN, pas une SOLUTION.
