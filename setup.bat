@echo off
echo =================================
echo    PythonMailer - Setup rapide
echo =================================
echo.

:: Vérifier si Python est installé
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python n'est pas installé ou pas dans le PATH
    echo Installez Python 3.10+ depuis https://python.org
    pause
    exit /b 1
)

:: Créer l'environnement virtuel s'il n'existe pas
if not exist ".venv" (
    echo Creation de l'environnement virtuel...
    python -m venv .venv
    if errorlevel 1 (
        echo ERREUR: Impossible de créer l'environnement virtuel
        pause
        exit /b 1
    )
)

:: Activer l'environnement virtuel
echo Activation de l'environnement virtuel...
call .venv\Scripts\activate.bat

:: Installer les dépendances
echo Installation des dépendances...
pip install -r requirements.txt

:: Vérifier si .env existe
if not exist ".env" (
    echo.
    echo ATTENTION: Fichier .env manquant !
    echo Copiez .env.example vers .env et configurez vos paramètres SMTP
    echo.
    echo copy .env.example .env
    echo Puis éditez .env avec vos vraies données
    echo.
)

:: Vérifier si contacts.csv existe
if not exist "contacts.csv" (
    echo.
    echo ATTENTION: Fichier contacts.csv manquant !
    echo Créez un fichier contacts.csv avec le format :
    echo email
    echo contact1@exemple.com
    echo contact2@exemple.com
    echo.
)

echo.
echo =================================
echo    Configuration terminée !
echo =================================
echo.
echo Prochaines étapes :
echo 1. Configurez votre fichier .env
echo 2. Ajoutez vos contacts dans contacts.csv
echo 3. Testez avec : python send_mailer.py
echo 4. Consultez les logs : python view_sent_emails.py
echo.
pause