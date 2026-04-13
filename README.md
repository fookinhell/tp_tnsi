# 🤖 TP - Construire un Chatbot IA en Architecture Hexagonale

> **Master "Transition Numérique des SI" - Université Paris Dauphine**
>
> Construire une application **propre, testée, et maintenable** en suivant les principes de l'Architecture Hexagonale et du Test-Driven Development.

---

## 🎯 Objectif

Vous allez construire un chatbot IA complet, couche par couche, en respectant :

- **L'Architecture Hexagonale** (Ports & Adapters) - le domaine métier ne dépend d'aucune technologie
- **Le TDD** (Test-Driven Development) - chaque fonctionnalité commence par un test qui échoue
- **Les principes SOLID** - code propre, découplé, extensible

À la fin du TP, vous aurez :

| Couche            | Ce que vous construisez                                         |
| ----------------- | --------------------------------------------------------------- |
| `domain/model`    | Entités métier (`Role`, `Message`, `ChatHistory`)               |
| `domain/ports`    | Interfaces abstraites (`LLMProvider`, `ConversationRepository`) |
| `domain/services` | Logique métier (`ChatService`, `ConversationService`)           |
| `infrastructure`  | Adaptateurs concrets (Cohere API, JSON, SQLite)                 |
| `api`             | API REST FastAPI                                                |
| `ui`              | Interface Streamlit                                             |

---

## 📋 Prérequis

- **Python 3.10+** - [python.org/downloads](https://www.python.org/downloads/)
- **Git** - [git-scm.com](https://git-scm.com/)
- **VS Code** avec l'extension **GitHub Copilot** - [code.visualstudio.com](https://code.visualstudio.com/)
- Un compte **Cohere** (gratuit) pour la clé API - [dashboard.cohere.com](https://dashboard.cohere.com/api-keys)

---

## 🚀 Installation

### Option A - Script automatique (recommandé)

```powershell
# Windows PowerShell
.\setup.ps1
```

```bash
# macOS / Linux
chmod +x setup.sh && ./setup.sh
```

### Option B - Installation manuelle

```bash
# 1. Cloner le projet
git clone <repository-url>
cd tnsi_tp

# 2. Créer l'environnement virtuel
python -m venv .venv

# 3. Activer l'environnement
# Windows PowerShell :
.\.venv\Scripts\Activate.ps1
# macOS / Linux :
source .venv/bin/activate

# 4. Installer les dépendances
pip install --upgrade pip
pip install -r requirements.txt

# 5. Configurer la clé API Cohere
cp .env.template .env
# Éditer .env et remplacer your_api_key_here par votre clé
```

### Vérification

```bash
# Vérifier que l'environnement fonctionne
python -c "import pytest; print('pytest OK')"
python -c "import cohere; print('cohere OK')"

# Lancer les tests (ils doivent tous passer au départ)
pytest tests/ -v
```

---

## 🏗️ Architecture du projet

```
src/
├── domain/                          # Cœur métier - ZÉRO dépendance externe
│   ├── model/                       # Entités : Role, Message, ChatHistory
│   ├── ports/                       # Interfaces : LLMProvider, ConversationRepository
│   └── services/                    # Logique : ChatService, ConversationService
│
├── infrastructure/                  # Adaptateurs - implémentent les ports
│   ├── llm/                         # CohereAdapter (appelle l'API Cohere)
│   └── storage/                     # JSONStorageAdapter, SQLiteStorageAdapter
│
├── api/                             # API REST FastAPI
│   ├── app.py                       # Factory : create_app(llm, storage)
│   ├── schemas.py                   # Validation Pydantic
│   └── controllers/                 # Routes HTTP
│
└── ui/                              # Interface Streamlit
    └── streamlit_app.py

tests/
├── conftest.py                      # Fixtures partagées (mocks)
└── unit/                            # Tests unitaires isolés
```

**Règle d'or** : les flèches de dépendance pointent toujours **vers l'intérieur** (vers le domaine). Le domaine ne connaît ni Cohere, ni JSON, ni SQLite, ni FastAPI.

---

## 📖 Plan du TP - 7 étapes

Chaque étape suit le workflow TDD : **RED** (test qui échoue) → **GREEN** (code minimal) → **REFACTOR** (améliorer).

### Étape 1 - Modèle de domaine

Branche : `step-1-domain-model`

| Fichier                            | Ce que vous construisez                                 |
| ---------------------------------- | ------------------------------------------------------- |
| `src/domain/model/role.py`         | Enum `Role` (USER, ASSISTANT, SYSTEM) héritant de `str` |
| `src/domain/model/message.py`      | Dataclass `Message` (frozen, immuable, avec validation) |
| `src/domain/model/chat_history.py` | Classe `ChatHistory` (wrapper de liste avec méthodes)   |

**Tests correspondants :**

- `tests/unit/domain/model/test_role.py`
- `tests/unit/domain/model/test_message.py`
- `tests/unit/domain/model/test_chat_history.py`

**Commandes utiles :**

```bash
pytest tests/unit/domain/model/ -v
```

---

### Étape 2 - Ports (interfaces)

Branche : `step-2-ports`

| Fichier                                       | Ce que vous construisez                         |
| --------------------------------------------- | ----------------------------------------------- |
| `src/domain/ports/llm_provider.py`            | ABC avec `generate_response(messages, context)` |
| `src/domain/ports/conversation_repository.py` | ABC avec save/load/delete/list                  |

**Tests correspondants :**

- `tests/unit/domain/ports/test_llm_provider.py`
- `tests/unit/domain/ports/test_conversation_repository.py`

---

### Étape 3 - Services métier

Branche : `step-3-services`

| Fichier                                       | Ce que vous construisez                        |
| --------------------------------------------- | ---------------------------------------------- |
| `src/domain/services/chat_service.py`         | Orchestration : envoi de message → réponse LLM |
| `src/domain/services/conversation_service.py` | Gestion du cycle de vie des conversations      |

**Tests correspondants :**

- `tests/unit/domain/services/test_chat_service.py`
- `tests/unit/domain/services/test_conversation_service.py`
- `tests/conftest.py` (fixtures partagées : `mock_llm_provider`, `mock_storage_service`)

---

### Étape 4 - Adaptateur LLM (Cohere)

Branche : `step-4-cohere-adapter`

| Fichier                                    | Ce que vous construisez                         |
| ------------------------------------------ | ----------------------------------------------- |
| `src/infrastructure/llm/cohere_adapter.py` | Implémente `LLMProvider` avec `cohere.ClientV2` |

**Tests correspondants :**

- `tests/unit/infrastructure/llm/test_cohere_adapter.py` (mock de `cohere.ClientV2`)

> ⚠️ C'est ici que vous utilisez votre clé API. Copiez `.env.template` vers `.env` et renseignez votre clé.

---

### Étape 5 - Adaptateurs de stockage

Branche : `step-5-storage-adapters`

| Fichier                                                | Ce que vous construisez   |
| ------------------------------------------------------ | ------------------------- |
| `src/infrastructure/storage/json_storage_adapter.py`   | Stockage en fichiers JSON |
| `src/infrastructure/storage/sqlite_storage_adapter.py` | Stockage en base SQLite   |

**Tests correspondants :**

- `tests/unit/infrastructure/storage/test_json_storage_adapter.py`
- `tests/unit/infrastructure/storage/test_sqlite_storage_adapter.py`

---

### Étape 6 - API REST

Branche : `step-6-api`

| Fichier                                  | Ce que vous construisez                       |
| ---------------------------------------- | --------------------------------------------- |
| `src/api/schemas.py`                     | Modèles Pydantic (validation entrée/sortie)   |
| `src/api/app.py`                         | Factory FastAPI avec injection de dépendances |
| `src/api/controllers/chat_controller.py` | Routes REST (CRUD conversations + messages)   |

**Tests correspondants :**

- `tests/unit/api/test_chat_api.py`

**Lancer l'API :**

```bash
$env:PYTHONPATH = "$PWD"   # PowerShell
uvicorn src.api.app:app --reload
# Swagger : http://localhost:8000/docs
```

---

### Étape 7 - Interface Streamlit

Branche : `step-7-streamlit`

| Fichier                   | Ce que vous construisez                    |
| ------------------------- | ------------------------------------------ |
| `src/ui/streamlit_app.py` | UI complète avec gestion des conversations |

**Lancer l'UI :**

```bash
$env:PYTHONPATH = "$PWD"   # PowerShell
python -m streamlit run src/ui/streamlit_app.py
```

---

## 🧪 Commandes utiles

```bash
# Tous les tests
pytest tests/ -v

# Tests d'une couche spécifique
pytest tests/unit/domain/model/ -v
pytest tests/unit/domain/services/ -v
pytest tests/unit/infrastructure/ -v

# Tests avec couverture
pytest tests/ --cov=src --cov-report=html

# Lancer l'API FastAPI
$env:PYTHONPATH = "$PWD"
uvicorn src.api.app:app --reload

# Lancer Streamlit
$env:PYTHONPATH = "$PWD"
python -m streamlit run src/ui/streamlit_app.py
```

---

## 🔑 Configuration de la clé API

1. Allez sur [dashboard.cohere.com/api-keys](https://dashboard.cohere.com/api-keys)
2. Créez un compte gratuit et générez une clé API
3. Copiez `.env.template` vers `.env`
4. Remplacez `your_api_key_here` par votre clé

```bash
cp .env.template .env
```

> ⚠️ **Ne committez jamais le fichier `.env`** - il est dans le `.gitignore`.

---

## 💡 Utiliser GitHub Copilot

Ce projet est conçu pour être réalisé avec l'aide de **GitHub Copilot**. Le fichier `.github/copilot-instructions.md` guide Copilot pour :

- Respecter l'Architecture Hexagonale
- Suivre le workflow TDD
- Produire du code éducatif avec commentaires explicatifs
- Suivre l'ordre d'implémentation du TP

**Conseil** : laissez Copilot écrire les tests d'abord, puis l'implémentation. C'est le meilleur moyen de pratiquer le TDD avec l'IA.

---

## 📚 Ressources

- [Architecture Hexagonale - Alistair Cockburn](https://alistair.cockburn.us/hexagonal-architecture/)
- [TDD By Example - Kent Beck](https://www.amazon.fr/Test-Driven-Development-Kent-Beck/dp/0321146530)
- [SOLID Principles](https://en.wikipedia.org/wiki/SOLID)
- [Cohere API Docs](https://docs.cohere.com/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Streamlit Docs](https://docs.streamlit.io/)
- [pytest Docs](https://docs.pytest.org/)
