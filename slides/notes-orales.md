# Notes orales - Produire du code en entreprise

Ce fichier rassemble tout ce qu'il faut dire à l'oral pour accompagner les slides.
Les slides ne montrent que l'essentiel visuel ; c'est ici que vit le discours.

---

## Slide 1 - Page de titre

**Objectif** : poser le cadre, se présenter, donner envie.

- Se présenter brièvement : parcours, rôle actuel, lien avec le sujet.
- "Aujourd'hui, on va parler de ce qui se passe quand on écrit du code dans un contexte professionnel. Pas du code qu'on jette après un TP, mais du code qui va vivre des mois, des années, et que d'autres personnes vont devoir lire, comprendre et modifier."
- "On va voir trois choses : comment structurer son code, comment le tester intelligemment, et comment utiliser l'IA comme un vrai outil de travail, pas comme une boîte magique."
- "La deuxième partie de la séance sera un TP où vous allez construire un chatbot en Python en appliquant tout ce qu'on aura vu."
- Vérifier que tout le monde a accès au repo, à Python, à un éditeur.

---

## Slide 2 - Le vrai coût du code

**Objectif** : faire prendre conscience que "ça marche" ne suffit pas.

- **Accroche** : "Tout le monde ici sait écrire du code qui fonctionne. Ce n'est pas le sujet. Le vrai défi, c'est d'écrire du code que quelqu'un d'autre peut comprendre, modifier et faire évoluer 6 mois plus tard. Y compris vous-même dans 6 mois, parce qu'on oublie très vite ce qu'on a écrit."

- **Sur le 70 %** : "Ce chiffre vient d'études sur le cycle de vie des logiciels. On passe beaucoup plus de temps à maintenir du code qu'à en écrire. Corriger des bugs, ajouter des fonctionnalités, adapter un comportement. Si le code est mal structuré, chaque modification devient un risque."

- **Sur le x100** : "Un bug trouvé en développement, ça coûte un café. Le même bug trouvé en production, ça peut coûter un client, une nuit blanche, voire un incident de sécurité. Plus on repousse la détection, plus c'est cher. D'où l'intérêt de tester tôt et souvent."

- **Sur le 10:1** : "On lit le code 10 fois plus souvent qu'on ne l'écrit. Les revues de code, le debug, l'onboarding d'un nouveau collègue... tout ça, c'est de la lecture. Donc le code doit être écrit pour être lu, pas pour être écrit vite."

- **Transition** : "Structurer son code dès le départ, ce n'est pas perdre du temps. C'est un investissement qui se rembourse très vite. On va voir un exemple concret."

---

## Slide 3 - Un chatbot "qui marche"

**Objectif** : montrer un code réaliste mais problématique, identifier les anti-patterns.

- "Regardez ce code. C'est un chatbot fonctionnel. Il envoie un message à l'API Cohere, récupère la réponse, sauvegarde l'historique dans un fichier JSON. Ça marche."

- **Parcourir le code ligne par ligne** :
  - `api_key="sk-abc123"` : "La clé API est écrite en dur dans le code. Si ce code part sur GitHub, la clé est exposée. En entreprise, c'est un incident de sécurité."
  - `open("C:/Users/moi/hist.json")` : "Le chemin est absolu et spécifique à une machine. Un collègue qui clone le repo ne peut pas l'utiliser."
  - `except:` tout court : "Ce except avale toutes les erreurs, y compris les erreurs de syntaxe ou de mémoire. On ne sait jamais ce qui a planté ni pourquoi."
  - Le mélange des responsabilités : "Dans cette seule fonction, on fait de la logique métier, de l'appel réseau à une API externe, et de l'écriture de fichiers. Tout est mélangé."

- **Pourquoi c'est grave** : "Ce code est impossible à tester unitairement. Pour vérifier qu'il fonctionne, il faut une vraie clé API, un vrai accès réseau, et le bon chemin de fichier sur votre machine. Ça veut dire que chaque test coûte un appel API payant, prend du temps, et peut échouer pour des raisons qui n'ont rien à voir avec votre logique."

- **Transition** : "Ça fonctionne, oui. Mais ça ne tient pas la route dès qu'on veut faire évoluer, tester ou déployer ce code. Alors comment on s'organise ?"

---

## Slide 4 - Panorama des architectures

**Objectif** : donner une vue d'ensemble avant de plonger dans l'hexagonale.

- "Avant de voir la solution, faisons un tour d'horizon des grandes familles d'architecture logicielle. On va du plus simple au plus découplé."

- **Monolithe** : "Tout dans un seul bloc. C'est ce qu'on fait naturellement quand on commence un projet. C'est simple, c'est rapide, il n'y a qu'un truc à déployer. Mais dès que le projet grossit, ça devient un problème."

- **Couches** : "On commence à séparer. L'interface utilisateur en haut, la logique au milieu, les données en bas. C'est mieux, mais les couches dépendent les unes des autres de haut en bas. Si on change la base de données, ça remonte."

- **Microservices** : "Chaque fonctionnalité est un service indépendant. C'est très puissant, mais c'est aussi très complexe. Ne commencez jamais un projet par des microservices."

- **Hexagonale** : "C'est celle qu'on va utiliser pendant le TP. Le domaine métier est au centre, protégé du monde extérieur. On va voir en détail comment ça fonctionne."

- **Transition** : "On va d'abord regarder de plus près les deux premières, pour comprendre leurs limites, avant de plonger dans l'hexagonale."

---

## Slide 5 - Monolithe et couches

**Objectif** : comprendre les limitations qui motivent l'hexagonale.

- **Monolithe** :
  - "C'est souvent comme ça qu'on démarre un projet, et c'est normal. Un seul fichier, un seul déploiement, tout est simple."
  - "Le problème, c'est quand le projet grandit. Tout est couplé. Modifier la façon dont on stocke les données peut casser l'interface utilisateur. Vous le verrez dans votre carrière : les monolithes deviennent vite difficiles à maintenir."
  - "Mais attention, un monolithe n'est pas forcément mauvais. Pour un prototype, un MVP, c'est parfait. Le piège, c'est de ne jamais en sortir."

- **Architecture en couches** :
  - "C'est le premier réflexe quand on veut structurer : on sépare l'UI, la logique et les données. C'est le pattern classique MVC par exemple."
  - "Le souci, c'est que les dépendances vont toutes dans le même sens : de haut en bas. La logique métier dépend de la couche de données. Si demain on passe de PostgreSQL à MongoDB, on doit réécrire la logique."
  - "C'est exactement ce problème que l'architecture hexagonale résout : elle inverse la direction des dépendances."

---

## Slide 6 - Microservices

**Objectif** : démystifier les microservices, expliquer que ce n'est pas toujours la bonne réponse.

- "Les microservices, on en entend beaucoup parler. Netflix, Amazon, Uber, ils utilisent tous des microservices. Mais ce qu'on oublie de dire, c'est que ces entreprises ont des centaines d'ingénieurs et des outils internes très matures."

- **Expliquer le schéma** : "Chaque boîte est un service indépendant, avec sa propre base de données, son propre déploiement. Le service Auth ne partage pas sa base avec le service Users. Ils communiquent par le réseau."

- **Avantages, à développer** :
  - "On peut déployer le service Notifications sans toucher au service Auth. Si le service Orders a besoin de plus de puissance, on le scale lui seul."
  - "Chaque équipe peut travailler sur son service de façon autonome, avec la techno de son choix."

- **Inconvénients, insister là-dessus** :
  - "Le réseau n'est pas fiable. Que se passe-t-il quand le service Auth est down et que le service Users veut vérifier un token ?"
  - "Comment on s'assure que les données sont cohérentes entre les services ? Pas de transaction distribuée simple."
  - "Le debug est beaucoup plus complexe. Un bug peut impliquer 3 services différents, il faut du tracing distribué."

- **Message clé** : "C'est pertinent pour les systèmes matures et les grandes équipes. Si vous êtes 3 développeurs sur un projet, partez sur un monolithe bien structuré, pas sur des microservices. On évite le terme 'overkill' mais c'est l'idée."

---

## Slide 7 - L'architecture hexagonale

**Objectif** : comprendre le pattern central du cours. C'est LA slide clé.

- **Introduction** : "Maintenant, on arrive au cœur du sujet : l'architecture hexagonale, aussi appelée 'Ports and Adapters'. Inventée par Alistair Cockburn en 2005."

- **Le schéma "sans architecture"** :
  - "À gauche, c'est ce qu'on avait avec le code spaghetti. Le ChatService appelle directement Cohere et écrit directement dans un fichier JSON. Tout est couplé."
  - "Si Cohere change son API, ou si on veut passer à OpenAI, il faut modifier le service. Si on veut remplacer JSON par SQLite, idem."

- **Le schéma "avec ports et adapters"** :
  - "À droite, on a introduit une couche intermédiaire. Le service ne parle plus à Cohere directement. Il parle à un contrat, une interface qu'on appelle un port."
  - Prendre le temps ici : "LLMProvider, c'est le port. Il dit 'j'ai besoin de quelqu'un qui sait générer du texte à partir de messages'. Il ne dit pas qui ni comment."
  - "CohereAdapter, c'est l'adapter. C'est lui qui sait comment parler à l'API Cohere. Mais le service ne le connaît pas directement."
  - "Le service parle au contrat. L'adapter remplit le contrat. C'est ça, l'architecture hexagonale."

- **Pourquoi ça change tout** :
  - "Demain, si on veut remplacer Cohere par OpenAI, on écrit un OpenAIAdapter qui implémente le même contrat LLMProvider. Le service ne change pas. Les tests ne changent pas."
  - "Même chose pour le stockage : on a un JSONStorageAdapter et un SQLiteStorageAdapter. Ils implémentent tous les deux le même contrat Repository."

- **La règle d'or** : "Les dépendances pointent toujours vers l'intérieur, vers le domaine. Le domaine ne sait pas qu'il y a un framework web, une base de données ou une API externe. C'est le principe d'inversion de dépendance, le D de SOLID. On y reviendra."

---

## Slide 8 - Appliqué à notre chatbot

**Objectif** : faire le lien entre le concept et le code concret du TP.

- **Commencer par la structure de fichiers** :
  - "Regardez l'arborescence. Deux grands dossiers : `domain/` et `infrastructure/`."
  - "`domain/` contient `model/`, `ports/` et `services/`. C'est le cœur métier. Il n'importe rien du monde extérieur."
  - "Les models, c'est Role (une enum USER/ASSISTANT), Message (une dataclass immutable), et ChatHistory (une collection)."
  - "Les ports, c'est LLMProvider et ConversationRepository. Ce sont des classes abstraites."
  - "Le service, c'est ChatService. Il orchestre : il prend un message, le passe au LLM via le port, et stocke la réponse."
  - "`infrastructure/` contient les adapters concrets : CohereAdapter pour l'IA, JSONStorageAdapter et SQLiteStorageAdapter pour le stockage."

- **Montrer le code du port** :
  - "Regardez la simplicité : une classe abstraite avec une seule méthode abstraite. `generate_response` prend une liste de messages et retourne un texte. C'est tout."
  - "C'est une interface au sens Java/C#. En Python, on utilise `ABC` et `@abstractmethod` pour ça."

- **Montrer le code de l'adapter** :
  - "L'adapter hérite du port. Il implémente la méthode `generate_response` en utilisant le client Cohere. C'est la seule partie du code qui connaît Cohere."
  - "Si Cohere change son API, seul ce fichier change. Le reste du projet est protégé."

- **La puissance du pattern** : "On peut passer de JSON à SQLite, ou de Cohere à OpenAI, en changeant une seule ligne au moment de l'assemblage. Le domaine ne bouge pas. C'est exactement ce qu'on va faire pendant le TP."

---

## Slide 9 - SOLID

**Objectif** : donner les 5 principes de façon concrète, toujours reliés au chatbot.

- **Introduction** : "SOLID, c'est un acronyme inventé par Robert C. Martin, alias Uncle Bob. Ce sont 5 principes qui, si on les respecte, rendent le code plus facile à lire, tester et faire évoluer. Ce ne sont pas des règles abstraites. On va les voir un par un avec des exemples concrets tirés de notre chatbot."

- **S - Single Responsibility** :
  - "Une classe fait une seule chose. `Message` porte un message, point. Elle ne sait pas l'envoyer ni le sauvegarder. `ChatService` orchestre la conversation, il ne sait pas comment le LLM fonctionne."
  - "Le signe qu'une classe a trop de responsabilités, c'est quand vous avez du mal à la décrire sans utiliser le mot 'et'. Si vous dites 'cette classe gère les messages et appelle l'API et sauvegarde en base', c'est un signal d'alerte."

- **O - Open / Closed** :
  - "Ouvert à l'extension, fermé à la modification. Ça veut dire qu'on peut ajouter un nouveau comportement sans modifier le code existant."
  - "Exemple concret : si on veut ajouter un fournisseur OpenAI, on crée un `OpenAIAdapter` qui implémente `LLMProvider`. On n'a pas besoin de toucher à `ChatService`, ni à `CohereAdapter`, ni à aucun fichier existant."

- **L - Liskov Substitution** :
  - "Tout objet d'une sous-classe peut remplacer un objet de la classe parente sans rien casser."
  - "Dans notre projet : `JSONStorageAdapter` et `SQLiteStorageAdapter` implémentent tous les deux le même contrat `ConversationRepository`. On peut passer de l'un à l'autre sans surprises."
  - "Le service s'en fiche de savoir lequel il utilise. Les deux se comportent de la même manière vu de l'extérieur."

- **I - Interface Segregation** :
  - "Des interfaces petites et ciblées. `LLMProvider` a une seule méthode : `generate_response`. Pas besoin d'implémenter 10 méthodes dont vous n'avez pas besoin pour utiliser le contrat."
  - "C'est souvent un problème dans les gros projets : des interfaces fourre-tout avec 20 méthodes, dont chaque implémentation n'en utilise que 3."

- **D - Dependency Inversion** :
  - "On dépend d'abstractions, pas de concret. `ChatService` connaît `LLMProvider`, pas `CohereAdapter`. C'est exactement ce qu'on a vu dans l'architecture hexagonale."
  - "En pratique, ça veut dire que le service reçoit ses dépendances par le constructeur (injection de dépendances). Il ne crée jamais ses propres dépendances."

- **Transition** : "On verra chaque principe en action pendant le TP. Ce ne sont pas des règles qu'on apprend par cœur, ce sont des réflexes qu'on développe en les appliquant."

---

## Slide 10 - TDD

**Objectif** : faire comprendre le TDD comme outil de conception, pas comme corvée de "couverture de tests".

- **Accroche** : "Le Test-Driven Development, ce n'est pas 'tester pour tester'. Ce n'est pas non plus 'écrire plein de tests pour avoir 100 % de couverture'. C'est un outil de conception. On décrit le comportement qu'on veut avant de l'implémenter."

- **Le cycle, étape par étape** :
  - **RED** : "On écrit un test qui échoue. Ça a l'air contre-intuitif, mais c'est la partie la plus importante. Ça force à réfléchir au résultat attendu, à l'interface qu'on veut, avant d'écrire le moindre code de production. Le test est une spécification exécutable."
  - **GREEN** : "On écrit le minimum de code pour que le test passe. Le minimum. Pas 'tout le reste aussi tant qu'on y est'. Juste ce qu'il faut. C'est ce qu'on appelle le 'no gold plating'. On résiste à la tentation d'en faire plus."
  - **REFACTOR** : "Maintenant que le test est vert, on peut améliorer le code. Renommer des variables, extraire des méthodes, simplifier. Les tests sont notre filet de sécurité : s'ils passent toujours, on n'a rien cassé."
  - "Et on recommence. RED, GREEN, REFACTOR. À chaque cycle, le code avance d'un petit pas, toujours couvert par les tests."

- **Pourquoi ça marche** :
  - "Documentation vivante : les tests décrivent exactement ce que le code est censé faire. Pas besoin de lire un wiki périmé depuis 2 ans."
  - "Filet de sécurité : quand on refactore, quand on ajoute une feature, si les tests passent, on sait qu'on n'a rien cassé."
  - "Design émergent : en écrivant les tests d'abord, on pense à l'interface, aux inputs et outputs. Le design émerge naturellement, au lieu d'être décidé a priori."

- **En pratique pendant le TP** :
  - "On va utiliser `pytest`. C'est le framework de test standard en Python. Simple, rapide, lisible."
  - "On écrit les tests dans des fichiers dédiés, pas dans la console. Chaque fichier de test est le miroir du fichier qu'il teste."
  - "On les exécute souvent : `pytest tests/ -v`. Après chaque modification, on relance."
  - "On mocke les dépendances externes : l'API Cohere, le stockage. Comme ça, les tests sont rapides, gratuits et reproductibles."

---

## Slide 11 - Anatomie d'un test

**Objectif** : décortiquer un vrai test pour lever toute appréhension.

- "On va regarder un vrai test de notre chatbot, ligne par ligne. Pas de la théorie, du code concret."

- **Le nom du test** :
  - "`test_chat_service_should_return_llm_response` : c'est long, et c'est volontaire."
  - "Le `should` est important. Il dit 'le service devrait retourner la réponse du LLM'. Si le test échoue, le message d'erreur vous dit exactement quel comportement ne fonctionne plus."
  - "Un bon nom de test, c'est une phrase qui décrit un comportement. Quand vous avez 50 tests, les noms deviennent la documentation du projet."

- **Le pattern Arrange / Act / Assert** :
  - "Un test se découpe toujours en 3 parties."
  - "**Arrange** : on prépare le contexte. Ici, on crée un faux LLM (un mock), on lui dit de retourner 'Bonjour !'. On crée le service en lui injectant ce faux LLM. On crée un historique vide."
  - "**Act** : on exécute l'action qu'on teste. Ici, `service.send_message(history, 'Salut')`. Une seule ligne, une seule action."
  - "**Assert** : on vérifie le résultat. La réponse est bien 'Bonjour !', et l'historique contient 2 messages (celui de l'utilisateur et celui de l'assistant)."
  - "Ce pattern rend chaque test lisible et prévisible. Même quelqu'un qui n'a pas écrit le test comprend ce qu'il fait."

- **Le mock** :
  - "`Mock(spec=LLMProvider)` crée un faux objet qui respecte le contrat du port. Il a les mêmes méthodes, les mêmes signatures."
  - "On teste le service sans appeler Cohere, sans réseau, sans clé API. C'est rapide (pas d'appel réseau), gratuit (pas de consommation d'API), et reproductible (le mock retourne toujours la même chose)."
  - "C'est le gros avantage de l'architecture hexagonale : parce qu'on dépend d'une abstraction, pas d'un service concret, on peut facilement la remplacer par un mock dans les tests."

- **Message clé** : "Les tests ne sont pas une corvée qu'on fait à la fin quand il reste du temps. Ce sont la meilleure documentation de votre code : ils montrent ce que le code est censé faire, pas ce qu'il fait par accident."

---

## Slide 12 - L'IA écrit du code

**Objectif** : montrer que l'IA amplifie ce qu'on lui donne, du bon comme du mauvais.

- **Accroche** : "Copilot, ChatGPT, Claude... ces outils savent générer du code. La question, ce n'est pas 'est-ce que l'IA sait coder ?'. La question, c'est : est-ce qu'elle produit du bon code ?"

- **Colonne de gauche** (sans consignes) :
  - "Si on demande juste 'génère un service de chat en Python', regardez ce qu'on obtient."
  - "C'est exactement le code spaghetti qu'on a vu sur la slide 3. La clé API en dur, pas d'interface, pas de séparation, pas de tests."
  - "L'IA n'est pas stupide, elle fait ce qu'on lui demande. Mais sans contexte, elle produit le code le plus courant sur internet. Et le code le plus courant sur internet, c'est rarement du code propre."

- **Colonne de droite** (avec instructions) :
  - "Maintenant, si on donne des consignes précises, si on lui dit de suivre l'architecture hexagonale, de faire de l'injection de dépendances, d'utiliser des types... regardez la différence."
  - "On a de l'injection de dépendance, des type hints, des interfaces, une vraie séparation. L'IA produit du code aligné avec les conventions du projet."
  - "C'est le même outil. La seule différence, c'est le cadre qu'on lui donne."

- **Transition** : "Comment on fait concrètement pour donner ces consignes ? C'est ce qu'on va voir tout de suite."

---

## Slide 13 - Cadrer l'IA

**Objectif** : montrer le mécanisme concret du fichier d'instructions.

- "Dans notre projet, il y a un fichier `.github/copilot-instructions.md`. C'est un fichier Markdown tout simple qui contient les règles du projet."

- **Comment ça marche** :
  - "GitHub Copilot lit automatiquement ce fichier quand il travaille dans le projet. Il adapte ses suggestions en conséquence."
  - "C'est comme un guide de style, mais pour l'IA. Vous lui dites 'utilise l'architecture hexagonale, fais du TDD, préfère les dataclasses', et elle s'aligne."
  - "D'autres outils ont des mécanismes similaires : Claude a ses fichiers de projet, Cursor a des règles..."

- **Ce qu'on y met** (développer chaque point) :
  - "Les conventions d'architecture : le domaine n'a pas de dépendance sur l'infrastructure, les ports vivent dans le domaine, les adapters dans l'infrastructure."
  - "Le workflow TDD : on commence par un test qui échoue, on implémente le minimum, on refactore."
  - "Le style de code : on préfère les dataclasses, les enums, les type hints, on garde les fonctions petites."
  - "Les règles de test : on utilise pytest, des fixtures pour le setup partagé, des mocks pour les services externes."

- **L'analogie du stagiaire** : "Vous ne laissez pas un stagiaire coder sans consignes, sans conventions, sans revue de code. Faites exactement pareil avec l'IA. L'IA est un outil puissant, mais c'est vous l'architecte. C'est vous qui décidez de la structure, des conventions, de la qualité."

---

## Slide 14 - Récap

**Objectif** : ancrer les 3 messages clés et lancer le TP avec énergie.

- "On a vu trois choses aujourd'hui." (pointer chaque carte)

- **Structurer** : "L'architecture hexagonale, c'est mettre le domaine métier au centre et le protéger du monde extérieur avec des ports et des adapters. On peut changer de technologie sans tout reconstruire."

- **Tester d'abord** : "Le TDD, c'est décrire le comportement avant de l'implémenter. Les tests deviennent une documentation vivante et un filet de sécurité."

- **Cadrer ses outils** : "L'IA générative est puissante, mais sans règles, elle produit du code jetable. Avec un bon fichier d'instructions, elle devient un vrai assistant de développement."

- **Lancer le TP** :
  - "Maintenant, on va mettre tout ça en pratique. Vous allez construire ce chatbot de zéro, en suivant le cycle TDD, en respectant l'architecture hexagonale, et en utilisant l'IA comme outil cadré."
  - "Ouvrez votre terminal, clonez le repo, et on y va."
  - Vérifier une dernière fois que tout le monde a l'environnement prêt.
