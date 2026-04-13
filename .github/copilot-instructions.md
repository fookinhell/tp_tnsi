# Copilot Instructions

## Contexte du projet

Ce projet est un TP pédagogique pour le Master "Transition Numérique des SI" à l'Université Paris Dauphine. L'objectif est de construire un chatbot IA en Python en suivant les principes de l'**Architecture Hexagonale** (Ports & Adapters) et du **Test-Driven Development** (TDD).

Le projet doit être réalisé de manière incrémentale, couche par couche, en partant du domaine métier pur puis en ajoutant progressivement les adaptateurs d'infrastructure, l'API REST, et l'interface utilisateur.

## Rôle de l'assistant

Travaille comme un développeur Python professionnel et pédagogue. Le code doit être clair, maintenable, et exemplaire pour des étudiants en master. Privilégie la lisibilité sur la performance ou l'abstraction excessive. Chaque fichier doit contenir des commentaires éducatifs expliquant le "pourquoi" (l'intention), jamais le "quoi" (ce que fait le code).

## Architecture Hexagonale - Règles strictes

```
src/
├── domain/                          # Cœur métier - AUCUNE dépendance externe
│   ├── model/                       # Entités du domaine
│   │   ├── role.py                  # Enum Role (USER, ASSISTANT, SYSTEM)
│   │   ├── message.py               # Dataclass Message (frozen, immuable)
│   │   └── chat_history.py          # ChatHistory - gestion de l'historique
│   ├── ports/                       # Interfaces (contrats abstraits)
│   │   ├── llm_provider.py          # Port : "J'ai besoin de génération de texte"
│   │   └── conversation_repository.py  # Port : "J'ai besoin de persistance"
│   └── services/                    # Orchestration métier
│       ├── chat_service.py          # Cas d'usage : envoyer un message, recevoir une réponse
│       └── conversation_service.py  # Cas d'usage : gérer le cycle de vie des conversations
│
├── infrastructure/                  # Adaptateurs - implémentent les ports
│   ├── llm/
│   │   └── cohere_adapter.py        # Implémente LLMProvider avec l'API Cohere
│   └── storage/
│       ├── json_storage_adapter.py  # Implémente ConversationRepository en fichiers JSON
│       └── sqlite_storage_adapter.py # Implémente ConversationRepository en SQLite
│
├── api/                             # API REST (adaptateur driving)
│   ├── app.py                       # Factory FastAPI - crée l'application avec injection
│   ├── schemas.py                   # Modèles Pydantic (validation entrée/sortie)
│   └── controllers/
│       └── chat_controller.py       # Contrôleur REST - routes et logique HTTP
│
└── ui/                              # Interface utilisateur
    └── streamlit_app.py             # Application Streamlit

tests/
├── conftest.py                      # Fixtures partagées (mocks des ports)
└── unit/
    ├── domain/
    │   ├── model/
    │   │   ├── test_role.py
    │   │   ├── test_message.py
    │   │   └── test_chat_history.py
    │   ├── ports/
    │   │   ├── test_llm_provider.py
    │   │   └── test_conversation_repository.py
    │   └── services/
    │       ├── test_chat_service.py
    │       └── test_conversation_service.py
    └── infrastructure/
        ├── llm/
        │   └── test_cohere_adapter.py
        └── storage/
            ├── test_json_storage_adapter.py
            └── test_sqlite_storage_adapter.py
```

### Règles inviolables

1. **Le domaine n'importe JAMAIS** de module externe (pas de cohere, fastapi, sqlite3, pathlib, json dans domain/).
2. **Les ports vivent dans le domaine** - ce sont des ABC (Abstract Base Classes) qui définissent les contrats.
3. **Les adaptateurs vivent dans l'infrastructure** - ils implémentent les ports avec des technologies concrètes.
4. **L'injection de dépendances** se fait par constructeur. Jamais d'instanciation directe d'adaptateurs dans le domaine.
5. **Les flèches de dépendance pointent vers l'intérieur** : infrastructure → domaine, api → domaine, jamais l'inverse.

## TDD - Workflow obligatoire

Pour chaque fonctionnalité, suivre strictement RED → GREEN → REFACTOR :

1. **RED** : Écrire un test qui échoue. Le nom du test doit être descriptif et utiliser "should" (ex: `test_message_creation_should_set_role_and_content`).
2. **GREEN** : Écrire le minimum de code pour faire passer le test. Pas de code superflu.
3. **REFACTOR** : Améliorer la lisibilité et la structure sans changer le comportement. Les tests doivent toujours passer.

### Conventions de test

- Utiliser **pytest** avec des fixtures pour le setup partagé.
- **Mocker les ports** (pas les implémentations) via `unittest.mock.Mock(spec=PortClass)`.
- Chaque test doit être **isolé et déterministe** - pas de dépendance à l'ordre d'exécution.
- Les tests doivent se lire comme de la **documentation du comportement**.
- Nommer les fichiers `test_<module>.py` et les classes `Test<Module>`.
- Organiser les fixtures partagées dans `tests/conftest.py`.

## Spécifications techniques détaillées

### Modèle de domaine

#### `Role` (src/domain/model/role.py)

- `Enum` qui hérite aussi de `str` pour la sérialisation JSON naturelle.
- Trois valeurs : `USER = "user"`, `ASSISTANT = "assistant"`, `SYSTEM = "system"`.
- Doit être itérable et constructible depuis une chaîne (`Role("user") == Role.USER`).

#### `Message` (src/domain/model/message.py)

- `@dataclass(frozen=True)` pour garantir l'immuabilité.
- Champs : `role: Role`, `content: str`, `timestamp: datetime` (auto-généré si non fourni).
- **Validation dans `__post_init__`** : lever `ValueError` si `content` est vide ou ne contient que des espaces.
- Supporter `__eq__` basé sur role et content (le timestamp peut être exclu).
- Supporter `__str__` qui affiche le rôle et le contenu.

#### `ChatHistory` (src/domain/model/chat_history.py)

- Wrapper autour d'une `list[Message]` privée.
- Méthodes : `add_message(msg)`, `get_last_message() -> Message | None`, `get_messages_by_role(role) -> list[Message]`, `get_context_window(n) -> list[Message]`, `clear()`.
- Supporter `__len__`, `__iter__`, `__getitem__` pour être utilisable comme une collection.
- `get_context_window(n)` retourne les n derniers messages.

### Ports (interfaces)

#### `LLMProvider` (src/domain/ports/llm_provider.py)

- ABC avec une seule méthode abstraite : `generate_response(messages: list[Message], context: list[str] | None = None) -> str`.
- C'est le contrat que tout fournisseur de LLM doit respecter.

#### `ConversationRepository` (src/domain/ports/conversation_repository.py)

- ABC avec quatre méthodes abstraites : `save_conversation(id, history)`, `load_conversation(id) -> ChatHistory | None`, `delete_conversation(id)`, `list_conversations() -> list[str]`.

### Services métier

#### `ChatService` (src/domain/services/chat_service.py)

- Dépend de `LLMProvider` (obligatoire), `ConversationRepository` (optionnel), `context_window_size: int` (défaut 10).
- `send_message(content, history, context=None) -> Message` :
  1. Valide le contenu (non vide).
  2. Crée un `Message(role=Role.USER, content=content)` et l'ajoute à l'historique.
  3. Récupère la fenêtre de contexte via `history.get_context_window(context_window_size)`.
  4. Appelle `llm_provider.generate_response(context_messages, context=context)`.
  5. Crée un `Message(role=Role.ASSISTANT, content=response)` et l'ajoute à l'historique.
  6. Retourne le message assistant.

#### `ConversationService` (src/domain/services/conversation_service.py)

- Dépend de `ConversationRepository`.
- Méthodes : `create_conversation() -> str` (génère un UUID), `load_conversation(id)`, `save_conversation(id, history)`, `delete_conversation(id)`, `list_conversations()`.

### Adaptateurs d'infrastructure

#### `CohereAdapter` (src/infrastructure/llm/cohere_adapter.py)

- Implémente `LLMProvider`.
- Utilise `cohere.ClientV2` avec le modèle `"command-a-03-2025"`, température `0.3`.
- `api_key` : paramètre ou variable d'environnement `COHERE_API_KEY`.
- Méthode statique `_convert_message(msg) -> dict` pour convertir `Message` en format Cohere.
- Si `context` est fourni, ajouter un message utilisateur supplémentaire avec le contexte formaté.
- Gérer les réponses avec blocs "thinking" + "text" : extraire uniquement le text.
- Lever `ValueError` si aucun contenu texte dans la réponse.

#### `JSONStorageAdapter` (src/infrastructure/storage/json_storage_adapter.py)

- Implémente `ConversationRepository`.
- Stocke chaque conversation dans un fichier `{id}.json` dans un répertoire configurable.
- Crée le répertoire automatiquement s'il n'existe pas.
- Format JSON : `{"messages": [{"role": "USER", "content": "...", "timestamp": "..."}]}`.

#### `SQLiteStorageAdapter` (src/infrastructure/storage/sqlite_storage_adapter.py)

- Implémente `ConversationRepository`.
- Deux tables : `conversations` (conversation_id TEXT PK, created_at TEXT) et `messages` (id INTEGER PK, conversation_id TEXT FK, role TEXT, content TEXT, timestamp TEXT, message_order INTEGER).
- Utilise un context manager interne pour les connexions.
- `save_conversation` supprime puis réinsère (upsert).

### API REST (FastAPI)

#### `app.py` (src/api/app.py)

- Pattern factory : `create_app(llm_provider, storage) -> FastAPI`.
- Fonction `create_default_app()` qui charge `.env`, instancie `CohereAdapter` et `JSONStorageAdapter`, et appelle `create_app`.
- Inclut le router du ChatController.

#### `schemas.py` (src/api/schemas.py)

- Modèles Pydantic : `SendMessageRequest` (content: str avec validation non-vide), `MessageResponse`, `ConversationResponse`, `SendMessageResponse`.

#### `chat_controller.py` (src/api/controllers/chat_controller.py)

- Classe `ChatController` qui encapsule `ChatService` et `ConversationService`.
- Routes : `POST /api/conversations`, `GET /api/conversations/{id}`, `DELETE /api/conversations/{id}`, `POST /api/conversations/{id}/messages`.
- Expose un `APIRouter` via propriété `router`.

### UI Streamlit

#### `streamlit_app.py` (src/ui/streamlit_app.py)

- Interface complète avec sidebar pour la gestion des conversations.
- Affichage des messages avec `st.chat_message`.
- Upload de fichiers pour le contexte.
- Intégration avec `ChatService` et `ConversationService`.

## Style Python

- Utiliser `dataclasses`, `enum`, `pathlib`, et les **type hints** partout.
- Utiliser des **context managers** pour les ressources (fichiers, connexions DB).
- Garder les fonctions et classes petites et focalisées.
- Préférer le code explicite et lisible au code astucieux.
- Utiliser `from __future__ import annotations` si nécessaire pour les types modernes.

## Packages `__init__.py`

Chaque package doit avoir un `__init__.py` avec des ré-exports propres :

- `src/domain/model/__init__.py` : exporte `Role`, `Message`, `ChatHistory`.
- `src/domain/ports/__init__.py` : exporte `LLMProvider`, `ConversationRepository`.
- `src/domain/services/__init__.py` : exporte `ChatService`, `ConversationService`.
- `src/domain/__init__.py` : ré-exporte tout le domaine.
- `src/infrastructure/llm/__init__.py` : exporte `CohereAdapter`.
- `src/infrastructure/storage/__init__.py` : exporte `JSONStorageAdapter`, `SQLiteStorageAdapter`.

## Ordre d'implémentation (TP progressif)

L'implémentation doit suivre cet ordre strict, chaque étape en TDD :

1. **Étape 1 - Modèle de domaine** : `Role` → `Message` → `ChatHistory`
2. **Étape 2 - Ports** : `LLMProvider` → `ConversationRepository`
3. **Étape 3 - Services métier** : `ChatService` → `ConversationService`
4. **Étape 4 - Adaptateur LLM** : `CohereAdapter` (premier contact avec l'extérieur)
5. **Étape 5 - Adaptateurs de stockage** : `JSONStorageAdapter` → `SQLiteStorageAdapter`
6. **Étape 6 - API REST** : `schemas.py` → `app.py` → `chat_controller.py`
7. **Étape 7 - Interface Streamlit** : `streamlit_app.py`

## Commentaires éducatifs

Ajouter des commentaires en anglais qui expliquent :

- Pourquoi une classe est `frozen` (immuabilité).
- Pourquoi on utilise une ABC (découplage, testabilité).
- Pourquoi l'injection de dépendances plutôt que l'instanciation directe.
- Le pattern Factory pour FastAPI.
- La différence entre ports (contrats) et adaptateurs (implémentations).
