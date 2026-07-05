@echo off
chcp 65001 >nul
echo ============================================
echo   GIB Fatura Donusturucu - KURULUM
echo ============================================
echo.
echo Bu islem gerekli programlari indirip kuracak.
echo Internet baglantisi gereklidir. Birkac dakika surebilir.
echo.
pause

echo.
echo [1/3] Python paketleri kuruluyor (rarfile, beautifulsoup4, playwright)...
python -m pip install --upgrade pip
python -m pip install rarfile beautifulsoup4 playwright

if errorlevel 1 (
    echo.
    echo ============================================
    echo HATA: Python bulunamadi veya kurulum basarisiz oldu.
    echo Once Python'u kurman gerekiyor: https://www.python.org/downloads/
    echo Kurulum sirasinda "Add Python to PATH" kutucugunu isaretlemeyi unutma.
    echo ============================================
    pause
    exit /b 1
)

echo.
echo [2/3] Playwright tarayici motoru (Chromium) indiriliyor...
python -m playwright install chromium

echo.
echo [3/3] Klasorler hazirlaniyor...
if not exist "%~dp0Gelen_Faturalar" mkdir "%~dp0Gelen_Faturalar"
if not exist "%~dp0PDF_Ciktilari" mkdir "%~dp0PDF_Ciktilari"

echo.
echo ============================================
echo   KURULUM TAMAMLANDI!
echo ============================================
echo.
echo Simdi yapman gerekenler:
echo   1) GIB'den indirdigin .rar fatura dosyalarini
echo      "Gelen_Faturalar" klasorune kopyala.
echo   2) "2_Faturalari_Donustur.bat" dosyasina cift tikla.
echo.
pause
