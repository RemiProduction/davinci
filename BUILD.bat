@echo off
:: ============================================================
:: DaVinci Collab — Script de build Windows
:: Lance PyInstaller puis Inno Setup pour générer l'installateur
::
:: Pré-requis :
::   - Python 3.9+ dans le PATH
::   - pip install pyinstaller websocket-client python-dotenv
::   - Inno Setup 6+ installé (https://jrsoftware.org/isdl.php)
:: ============================================================

setlocal EnableDelayedExpansion
title DaVinci Collab — Build

echo.
echo  ==========================================
echo    DaVinci Collab — Compilation EXE
echo  ==========================================
echo.

:: ── 1. Installation des dépendances Python ────────────────────────────────
echo [1/3] Installation des dependances Python...
pip install pyinstaller websocket-client python-dotenv --quiet
if errorlevel 1 (
    echo    ERREUR : pip a echoue. Verifiez votre installation Python.
    pause & exit /b 1
)
echo    OK

:: ── 2. PyInstaller — compilation de l'agent en .exe ──────────────────────
echo.
echo [2/3] Compilation avec PyInstaller...
pyinstaller davinci_collab.spec --noconfirm --clean
if errorlevel 1 (
    echo    ERREUR : PyInstaller a echoue.
    pause & exit /b 1
)
echo    OK — EXE genere dans dist\DaVinciCollabAgent.exe

:: ── 3. Inno Setup — creation de l'installateur ───────────────────────────
echo.
echo [3/3] Creation de l'installateur avec Inno Setup...

:: Cherche iscc.exe dans les emplacements habituels
set ISCC=""
if exist "C:\Program Files (x86)\Inno Setup 6\iscc.exe" set ISCC="C:\Program Files (x86)\Inno Setup 6\iscc.exe"
if exist "C:\Program Files\Inno Setup 6\iscc.exe"       set ISCC="C:\Program Files\Inno Setup 6\iscc.exe"

if %ISCC%=="" (
    echo    AVERTISSEMENT : Inno Setup introuvable.
    echo    Telechargez-le sur https://jrsoftware.org/isdl.php
    echo    Puis relancez ce script, ou compilez manuellement davinci_collab_setup.iss
    echo.
    echo    L'EXE PyInstaller est disponible dans dist\DaVinciCollabAgent.exe
    pause & exit /b 0
)

mkdir installer_output 2>nul
%ISCC% davinci_collab_setup.iss
if errorlevel 1 (
    echo    ERREUR : Inno Setup a echoue.
    pause & exit /b 1
)

echo.
echo  ==========================================
echo    BUILD TERMINE !
echo  ==========================================
echo.
echo    Installateur : installer_output\DaVinciCollab_Setup_v1.0.0.exe
echo    EXE seul     : dist\DaVinciCollabAgent.exe
echo.
pause
