#!/usr/bin/env bash
# ============================================================
# Setup script for the TNSI TP project
# Run: chmod +x setup.sh && ./setup.sh
# ============================================================

set -e

echo ""
echo "====================================="
echo "  TP Chatbot IA - Setup automatique  "
echo "====================================="
echo ""

# --- Check Python ---
echo "[1/5] Vérification de Python..."
if command -v python3 &> /dev/null; then
    PYTHON=python3
elif command -v python &> /dev/null; then
    PYTHON=python
else
    echo "  ERREUR : Python n'est pas installé."
    echo "  Installer : https://www.python.org/downloads/"
    exit 1
fi
echo "  OK : $($PYTHON --version)"

# --- Check Git ---
echo "[2/5] Vérification de Git..."
if ! command -v git &> /dev/null; then
    echo "  ERREUR : Git n'est pas installé."
    echo "  Installer : https://git-scm.com/"
    exit 1
fi
echo "  OK : $(git --version)"

# --- Create virtual environment ---
echo "[3/5] Création de l'environnement virtuel..."
if [ -d ".venv" ]; then
    echo "  L'environnement .venv existe déjà, on le réutilise."
else
    $PYTHON -m venv .venv
    echo "  OK : environnement .venv créé."
fi

# --- Activate and install ---
echo "[4/5] Activation et installation des dépendances..."
source .venv/bin/activate
$PYTHON -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
echo "  OK : dépendances installées."

# --- Configure .env ---
echo "[5/5] Configuration de la clé API..."
if [ -f ".env" ]; then
    echo "  Le fichier .env existe déjà."
else
    cp .env.template .env
    echo "  Fichier .env créé depuis .env.template."
    echo ""
    echo "  IMPORTANT : éditez le fichier .env et remplacez"
    echo "  'your_api_key_here' par votre clé API Cohere."
    echo "  https://dashboard.cohere.com/api-keys"
fi

# --- Summary ---
echo ""
echo "====================================="
echo "  Setup terminé avec succès !        "
echo "====================================="
echo ""
echo "Prochaines étapes :"
echo "  1. Activer l'environnement : source .venv/bin/activate"
echo "  2. Configurer .env avec votre clé API Cohere"
echo "  3. Vérifier : pytest tests/ -v"
echo "  4. Commencer le TP à l'étape 1 !"
echo ""
