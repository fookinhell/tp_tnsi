"""
Exemple de test avec le pattern Arrange / Act / Assert.

Ce test montre comment on teste le ChatService SANS appeler
la vraie API Cohere. On utilise un mock qui simule le comportement
du LLMProvider.
"""
from unittest.mock import Mock


def test_chat_service_should_return_llm_response():
    """Le service doit retourner la réponse générée par le LLM."""

    # -- ARRANGE : on prépare le contexte --
    # On crée un faux LLM qui respecte le contrat LLMProvider
    mock_llm = Mock(spec=LLMProvider)
    mock_llm.generate_response.return_value = "Bonjour !"

    # On crée le service avec le faux LLM
    service = ChatService(llm_provider=mock_llm)
    history = ChatHistory()

    # -- ACT : on exécute l'action testée --
    response = service.send_message(history, "Salut")

    # -- ASSERT : on vérifie les résultats --
    assert response == "Bonjour !"
    assert len(history) == 2  # message user + réponse assistant


def test_chat_service_should_add_user_message_to_history():
    """Le message de l'utilisateur doit être ajouté à l'historique."""

    mock_llm = Mock(spec=LLMProvider)
    mock_llm.generate_response.return_value = "Réponse"

    service = ChatService(llm_provider=mock_llm)
    history = ChatHistory()

    service.send_message(history, "Ma question")

    first_message = history[0]
    assert first_message.role == Role.USER
    assert first_message.content == "Ma question"


def test_chat_service_should_call_llm_with_history():
    """Le service doit transmettre l'historique complet au LLM."""

    mock_llm = Mock(spec=LLMProvider)
    mock_llm.generate_response.return_value = "Ok"

    service = ChatService(llm_provider=mock_llm)
    history = ChatHistory()

    service.send_message(history, "Premier message")

    # On vérifie que le LLM a bien été appelé
    mock_llm.generate_response.assert_called_once()


# Aucun appel reseau, aucune cle API, aucun fichier.
# Le test s'execute en quelques millisecondes.
# On peut le lancer 1000 fois sans rien casser.
