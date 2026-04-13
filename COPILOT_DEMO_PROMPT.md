# Prompt de démonstration Copilot

> Ce fichier contient le prompt idéal à utiliser lors de la démonstration en cours.
> Il est conçu pour fonctionner avec le fichier `.github/copilot-instructions.md` déjà présent dans le projet.

---

## Contexte d'utilisation

1. Ouvrir le projet `tnsi_tp` dans VS Code (branche `main`)
2. S'assurer que GitHub Copilot Chat est actif
3. Copier-coller le prompt ci-dessous dans le chat Copilot (mode Agent, `@workspace`)

---

## Le prompt

```text
Je veux construire un chatbot IA en Python en suivant une approche TDD avec une Architecture Hexagonale.

Le projet doit être construit de manière incrémentale, étape par étape. Pour chaque étape :
1. Écris d'abord les tests (RED)
2. Puis écris le code minimal pour les faire passer (GREEN)
3. Refactore si nécessaire (REFACTOR)
4. Lance les tests entre chaque étape pour vérifier que tout passe

Voici les 7 étapes à suivre dans l'ordre :

**Étape 1 - Modèle de domaine :**
- `Role` : un enum (str, Enum) avec USER, ASSISTANT, SYSTEM
- `Message` : une dataclass frozen avec role, content, timestamp (auto-généré), validation du contenu non vide
- `ChatHistory` : un wrapper autour d'une liste de Messages avec add_message, get_last_message, get_messages_by_role, get_context_window(n), clear, et les dunder __len__, __iter__, __getitem__

**Étape 2 - Ports (interfaces) :**
- `LLMProvider` : ABC avec generate_response(messages, context) -> str
- `ConversationRepository` : ABC avec save/load/delete/list_conversations

**Étape 3 - Services métier :**
- `ChatService` : orchestration avec LLMProvider (obligatoire), context_window_size configurable
- `ConversationService` : gestion du cycle de vie des conversations avec ConversationRepository

**Étape 4 - Adaptateur LLM :**
- `CohereAdapter` : implémente LLMProvider avec cohere.ClientV2, modèle "command-a-03-2025"

**Étape 5 - Adaptateurs de stockage :**
- `JSONStorageAdapter` : persistance en fichiers JSON
- `SQLiteStorageAdapter` : persistance en SQLite avec deux tables

**Étape 6 - API REST :**
- FastAPI avec pattern factory, schemas Pydantic, ChatController avec APIRouter

**Étape 7 - Interface Streamlit :**
- Application complète avec sidebar, gestion des conversations, upload de fichiers pour le contexte

Commence par l'étape 1. Crée les tests d'abord, puis le code de production.
```

---

## Notes pour le formateur

### Ce que ce prompt démontre

- **Copilot suit les instructions du projet** : grâce au fichier `.github/copilot-instructions.md`, Copilot connaît l'architecture cible, les conventions, et les spécifications détaillées de chaque composant.
- **TDD assisté par IA** : Copilot génère d'abord les tests, puis l'implémentation.
- **Architecture Hexagonale** : le domaine reste pur, les ports sont des ABC, les adaptateurs vivent dans l'infrastructure.
- **Progression incrémentale** : chaque étape s'appuie sur la précédente.

### Points à souligner pendant la démo

1. **Le rôle du fichier `copilot-instructions.md`** : sans lui, Copilot ne saurait pas quelle architecture suivre. C'est le "contrat" entre le développeur et l'IA.
2. **Vérification humaine** : toujours relire le code généré, lancer les tests, et corriger si nécessaire. L'IA est un assistant, pas un remplacement.
3. **Itération** : si Copilot ne génère pas exactement ce qu'on veut, on peut reformuler ou donner des instructions plus précises.
4. **Les tests comme filet de sécurité** : chaque étape est validée par des tests automatisés.

### Variantes de démonstration

**Prompt plus court (pour aller plus vite) :**

```text
Implémente l'étape 1 du TP : le modèle de domaine (Role, Message, ChatHistory).
Commence par les tests, puis le code. Suis les spécifications du copilot-instructions.md.
```

**Prompt pour montrer le refactoring :**

```text
Regarde le code actuel de ChatService. Propose des améliorations de lisibilité
et de structure sans changer le comportement. Les tests doivent toujours passer.
```

**Prompt pour montrer l'ajout d'une fonctionnalité :**

```text
Ajoute une méthode `get_statistics()` à ChatHistory qui retourne un dictionnaire
avec le nombre de messages par rôle. Commence par le test.
```
