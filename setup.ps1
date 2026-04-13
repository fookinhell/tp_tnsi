# ============================================================
# Setup script for the TNSI TP project
# Run: .\setup.ps1
# ============================================================

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  TP Chatbot IA - Setup automatique  " -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# --- Check Python ---
Write-Host "[1/5] Verification de Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  OK : $pythonVersion" -ForegroundColor Green
}
catch {
    Write-Host "  ERREUR : Python n'est pas installé ou pas dans le PATH." -ForegroundColor Red
    Write-Host "  Telecharger : https://www.python.org/downloads/" -ForegroundColor Red
    Write-Host "  Cocher 'Add Python to PATH' lors de l'installation." -ForegroundColor Red
    exit 1
}

# --- Check Git ---
Write-Host "[2/5] Verification de Git..." -ForegroundColor Yellow
try {
    $gitVersion = git --version 2>&1
    Write-Host "  OK : $gitVersion" -ForegroundColor Green
}
catch {
    Write-Host "  ERREUR : Git n'est pas installé ou pas dans le PATH." -ForegroundColor Red
    Write-Host "  Telecharger : https://git-scm.com/" -ForegroundColor Red
    exit 1
}

# --- Create virtual environment ---
Write-Host "[3/5] Creation de l'environnement virtuel..." -ForegroundColor Yellow
if (Test-Path ".venv") {
    Write-Host "  L'environnement .venv existe deja, on le reutilise." -ForegroundColor Yellow
}
else {
    python -m venv .venv
    Write-Host "  OK : environnement .venv cree." -ForegroundColor Green
}

# --- Activate and install ---
Write-Host "[4/5] Activation et installation des dependances..." -ForegroundColor Yellow
& .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
Write-Host "  OK : dependances installees." -ForegroundColor Green

# --- Configure .env ---
Write-Host "[5/5] Configuration de la cle API..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "  Le fichier .env existe deja." -ForegroundColor Yellow
}
else {
    Copy-Item ".env.template" ".env"
    Write-Host "  Fichier .env cree depuis .env.template." -ForegroundColor Green
    Write-Host ""
    Write-Host "  IMPORTANT : editez le fichier .env et remplacez" -ForegroundColor Magenta
    Write-Host "  'your_api_key_here' par votre cle API Cohere." -ForegroundColor Magenta
    Write-Host "  https://dashboard.cohere.com/api-keys" -ForegroundColor Magenta
}

# --- Summary ---
Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "  Setup termine avec succes !        " -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Prochaines etapes :" -ForegroundColor White
Write-Host "  1. Activer l'environnement : .\.venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "  2. Configurer .env avec votre cle API Cohere" -ForegroundColor White
Write-Host "  3. Verifier : pytest tests/ -v" -ForegroundColor White
Write-Host "  4. Commencer le TP a l'etape 1 !" -ForegroundColor White
Write-Host ""
