@echo off
title Akilli Tarihci Robot Sistemi - TUBITAK 4006
echo Robot sistemi baslatiliyor...
echo.

:: Bulundugu klasoru calisma dizini yap
cd /d "%~dp0"

:: Python sunucusunu calistir
python backend/app.py

if %ERRORLEVEL% neq 0 (
    echo.
    echo Bir hata olustu!
    pause
)
