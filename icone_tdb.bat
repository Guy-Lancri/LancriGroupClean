



# ========= ** Start  Lancrigroup ** =========
# Date : 27-08-2025
# Heure : 18h30


# ============================================

@echo off
REM === Démarrage Organigramme (TDB) ===
cd /d "C:\Users\Guy\LancriGroup"

REM (optionnel) activer l'environnement virtuel s'il existe
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat

set PORT=8000

REM tuer un éventuel serveur encore ouvert sur ce port
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%PORT% ^| findstr LISTENING') do set PID=%%a
if defined PID taskkill /PID %PID% /F >nul 2>&1

REM lancer le serveur Django dans une console
start "" cmd /k "py -3 manage.py runserver %PORT%"
echo Ouvre le navigateur sur http://127.0.0.1:%PORT%/


REM attendre un court instant puis ouvrir le navigateur
timeout /t 2 >nul
start "" http://127.0.0.1:%PORT%/
