@echo off
echo ===============================================
echo   BUG PREDICTOR - Lancement Complet
echo ===============================================
echo.

cd /d "%~dp0"

REM 1. Télécharger le dataset
echo [1/3] Telechargement du dataset...
python scripts\download_dataset.py

REM 2. Entraîner le modèle
echo.
echo [2/3] Entrainement du modele...
python pipeline\trainer.py

REM 3. Lancer l'API
echo.
echo [3/3] Demarrage de l'API...
echo.
echo Interface Web : http://localhost:5000
echo.
python app\api.py

pause
