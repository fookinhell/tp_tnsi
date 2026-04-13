"""
Exemple de code "spaghetti" : tout est mélangé dans une seule fonction.

Ce fichier sert d'illustration pendant le cours pour montrer
ce qu'il ne faut PAS faire en production.

Problèmes :
- Clé API en dur dans le code
- Chemin de fichier codé en dur
- Aucune séparation entre logique, réseau et stockage
- Impossible à tester sans appeler la vraie API Cohere
- Si on veut changer de fournisseur IA ou de stockage, on réécrit tout
"""
import cohere
import json


def chat(user_message):
    # Clé API écrite directement dans le code...
    co = cohere.ClientV2(api_key="sk-abc123-ma-cle-secrete")

    # Chemin absolu, spécifique à une machine
    try:
        with open("C:/Users/moi/conversations/historique.json") as f:
            history = json.load(f)
    except Exception:
        history = []

    history.append({"role": "user", "content": user_message})

    # Appel direct à l'API, pas d'abstraction
    response = co.chat(
        model="command-r-plus",
        messages=history,
    )
    reply = response.message.content[0].text

    history.append({"role": "assistant", "content": reply})

    # Sauvegarde en dur dans un fichier JSON
    with open("C:/Users/moi/conversations/historique.json", "w") as f:
        json.dump(history, f)

    print(f"Bot: {reply}")
    return reply


# Pour tester ça... il faut une vraie clé API,
# un vrai accès réseau, et le bon chemin de fichier.
# Bonne chance.
