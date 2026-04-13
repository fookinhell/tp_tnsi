"""
Exemple de service dans l'architecture hexagonale.

Le service orchestre la logique métier. Il utilise les PORTS
(interfaces) sans connaître les implémentations concrètes.

C'est l'injection de dépendances qui fait le lien au démarrage.
"""


class ChatService:
    """Orchestre l'envoi de messages et la réception de réponses."""

    def __init__(self, llm_provider):
        # On injecte l'abstraction, pas l'implémentation concrète.
        # ChatService ne sait pas si c'est Cohere, OpenAI ou un mock.
        self._llm = llm_provider

    def send_message(self, history, user_input: str) -> str:
        # Créer le message utilisateur
        user_message = Message(role=Role.USER, content=user_input)
        history.add_message(user_message)

        # Demander une réponse au LLM via le PORT (pas via Cohere)
        response_text = self._llm.generate_response(
            history.get_messages()
        )

        # Ajouter la réponse à l'historique
        assistant_message = Message(
            role=Role.ASSISTANT,
            content=response_text,
        )
        history.add_message(assistant_message)

        return response_text


# A aucun moment on ne voit "cohere", "requests" ou "sqlite".
# Le service est PUR : il ne dépend que du domaine.
