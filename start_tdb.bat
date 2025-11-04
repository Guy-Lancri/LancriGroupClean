:: ====================================================
::   Projet      : LancriGroup
::   Module      : Dashboard
::   Fichier     : start_tdb.bat
::   Auteur      : Guy
::   Ticket      : 3.4.5 / TDB Dépensier (fond + tuiles)
::   Version     : v2.1
::   Créé le     : 03-10-2025 15:20 (Europe/Paris)
::   Dernière modif : 09-10-2025 01h05 (Europe/Paris)
::   Description : Script lancement serveur + ouverture TDB (venv + logging)
::                 - Ouvre : http://127.0.0.1:8000/dashboard/
::   chemin      : C:\Users\Guy\LancriGroup\start_tdb.bat
:: ====================================================

@echo off
setlocal
set "PROJECT_DIR=C:\Users\Guy\LancriGroup"
cd /d "%PROJECT_DIR%"

REM === 1) Fermer tout serveur déjà sur 8000 ===
powershell -NoProfile -Command ^
  "$pids=(Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess | Sort-Object -Unique);" ^
  "if($pids){$pids | ForEach-Object {try {Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue} catch {}}}"

REM === 2) Activer le venv ===
if exist "%PROJECT_DIR%\venv\Scripts\activate.bat" (
  call "%PROJECT_DIR%\venv\Scripts\activate.bat"
) else if exist "%PROJECT_DIR%\.venv\Scripts\activate.bat" (
  call "%PROJECT_DIR%\.venv\Scripts\activate.bat"
) else (
  echo [ERREUR] Environnement virtuel introuvable: venv ou .venv
  pause
  exit /b 1
)

REM === 2b) Résoudre l'exécutable Python du venv ===
set "PYEXE=%VIRTUAL_ENV%\Scripts\python.exe"
if not exist "%PYEXE%" set "PYEXE=%PROJECT_DIR%\venv\Scripts\python.exe"
if not exist "%PYEXE%" set "PYEXE=%PROJECT_DIR%\.venv\Scripts\python.exe"
if not exist "%PYEXE%" (
  echo [ERREUR] python.exe introuvable dans le venv.
  pause
  exit /b 1
)

REM === 3) Ouvrir le navigateur quand 8000 répond (en parallèle) ===
start "" cmd /c powershell -NoProfile -WindowStyle Hidden -Command ^
  "while(-not ((Test-NetConnection -ComputerName '127.0.0.1' -Port 8000 -WarningAction SilentlyContinue).TcpTestSucceeded)){Start-Sleep -Milliseconds 300};" ^
  "$u='http://127.0.0.1:8000/dashboard/';" ^
  "$chrome='C:\Program Files\Google\Chrome\Application\chrome.exe';" ^
  "$edge1='C:\Program Files\Microsoft\Edge\Application\msedge.exe';" ^
  "$edge2='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe';" ^
  "if (Test-Path $chrome){& $chrome $u} elseif (Test-Path $edge1){& $edge1 $u} elseif (Test-Path $edge2){& $edge2 $u} else {Start-Process $u}"

REM === 4) Lancer le serveur (sortie visible dans cette fenêtre) ===
echo Lancement du serveur Django sur http://127.0.0.1:8000/ ...
echo.
"%PYEXE%" manage.py runserver 127.0.0.1:8000
echo.
echo [FIN] Le serveur s'est arrêté. Appuyez sur une touche pour fermer.
pause >nul
