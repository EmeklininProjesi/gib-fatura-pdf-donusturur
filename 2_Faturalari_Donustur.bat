@echo off
chcp 65001 >nul
title GIB Fatura -> PDF Donusturucu
echo ============================================
echo   GIB Fatura RAR -^> PDF Donusturucu
echo ============================================
echo.

if not exist "%~dp0Gelen_Faturalar" mkdir "%~dp0Gelen_Faturalar"
if not exist "%~dp0PDF_Ciktilari" mkdir "%~dp0PDF_Ciktilari"

python "%~dp0gib_fatura_pdf.py"

if errorlevel 1 (
    echo.
    echo ============================================
    echo Bir hata olustu. Yukaridaki mesaji kontrol et.
    echo Eger "ModuleNotFoundError" gibi bir hata gorduysen
    echo once "1_Kurulum.bat" dosyasini calistir.
    echo ============================================
)

echo.
echo Islem bitti. PDF'ler "PDF_Ciktilari" klasorunde.
echo.
pause
