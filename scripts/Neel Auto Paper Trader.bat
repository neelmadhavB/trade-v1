@echo off
title Neel Auto Paper Trader
cd /d D:\dev\trade-v1
start "" http://localhost:5173
powershell.exe -NoExit -ExecutionPolicy Bypass -File "D:\dev\trade-v1\scripts\start-dev.ps1"
