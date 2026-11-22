@echo off
rem Ouvre Je bridge. Option : --navigateur
cd /d "%~dp0"
.venv\Scripts\python -I -X utf8 src\app.py %*
if errorlevel 1 pause
