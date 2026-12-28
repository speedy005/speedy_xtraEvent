@echo off
setlocal
cd /d "%~dp0"
echo 180 Sekunden Enigma2-Messung auf der Gigablue. Ergebnis in receiver85.jsonl
echo Neue Messungen werden an die Datei angehaengt.
if "%~1"=="" exit /b 2
ssh -o ConnectTimeout=8 "root@%~1" "python3 -u - 180" < receiver85.py >> receiver85.jsonl
if errorlevel 1 (echo SSH oder Messung fehlgeschlagen.) else (echo Messung beendet.)
pause
