@echo off
title Neel Auto Paper Trader
cd /d "%~dp0"
start "" http://localhost:5173
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0scripts\start-dev.ps1"
