@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"
title TactPad - PC Remote
set "VENV=%~dp0pc\.venv"
set "VPY=%VENV%\Scripts\python.exe"

echo.
echo   ===============================================
echo     TACTPAD - PC REMOTE  -  telefonunu oyun koluna cevir
echo   ===============================================
echo.

if exist "%VENV%\.kurulum-tamam" goto :calistir

rem ---------- 1) Python bul (3.12 onerilir) ----------
echo [1/4] Python araniyor...
set "PYEXE="
for %%V in (3.12 3.13 3.11 3.10) do (
  if not defined PYEXE (
    for /f "delims=" %%P in ('py -%%V -c "import sys;print(sys.executable)" 2^>nul') do set "PYEXE=%%P"
  )
)
if not defined PYEXE if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set "PYEXE=%LocalAppData%\Programs\Python\Python312\python.exe"
if not defined PYEXE (
  echo     Python bulunamadi. Python 3.12 kuruluyor ^(winget^)...
  winget install -e --id Python.Python.3.12 --scope user --accept-source-agreements --accept-package-agreements
  if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set "PYEXE=%LocalAppData%\Programs\Python\Python312\python.exe"
)
if not defined PYEXE (
  echo.
  echo  [HATA] Python kurulamadi. https://www.python.org/downloads/ adresinden Python 3.12 kurun
  echo         ^(kurulumda "Add python.exe to PATH" kutusunu isaretleyin^) ve baslat.bat'i yeniden calistirin.
  pause
  exit /b 1
)
echo     Bulundu: %PYEXE%

rem ---------- 2) Sanal ortam ----------
echo [2/4] Uygulama ortami hazirlaniyor...
if not exist "%VPY%" "%PYEXE%" -m venv "%VENV%"
if not exist "%VPY%" (
  echo  [HATA] Sanal ortam olusturulamadi.
  pause
  exit /b 1
)

rem ---------- 3) Paketler ----------
echo [3/4] Paketler yukleniyor ^(ilk seferde 1-2 dakika surebilir^)...
rem vgamepad'in kendi surucu kurulumunu kapat (hatali "ended prematurely" penceresi); surucuyu asagida biz kuruyoruz
set "VGAMEPAD_SKIP_VIGEMBUS_INSTALL=true"
"%VPY%" -m pip install --disable-pip-version-check -q --upgrade pip
"%VPY%" -m pip install --disable-pip-version-check -r "%~dp0pc\requirements.txt"
if errorlevel 1 (
  echo  [HATA] Paketler yuklenemedi. Internet baglantinizi kontrol edip tekrar deneyin.
  pause
  exit /b 1
)

rem ---------- 4) ViGEmBus surucusu ----------
echo [4/4] Sanal kol surucusu kontrol ediliyor...
sc query ViGEmBus >nul 2>&1
if errorlevel 1 (
  echo     Sanal kol surucusu kuruluyor: acilan pencerede "Next" ve "Install" deyin.
  set "MSI=%VENV%\Lib\site-packages\vgamepad\win\vigem\install\x64\ViGEmBusSetup_x64.msi"
  call :surucu
) else (
  echo     Surucu zaten kurulu.
)
echo ok> "%VENV%\.kurulum-tamam"

:calistir
rem gereksinimler degistiyse paketleri guncelle (ilk kurulumdan sonra eklenen paketler icin)
fc /b "%~dp0pc\requirements.txt" "%VENV%\.req" >nul 2>&1
if errorlevel 1 (
  echo  Yeni paketler yukleniyor...
  set "VGAMEPAD_SKIP_VIGEMBUS_INSTALL=true"
  "%VPY%" -m pip install --disable-pip-version-check -q -r "%~dp0pc\requirements.txt" && copy /y "%~dp0pc\requirements.txt" "%VENV%\.req" >nul
)
sc query ViGEmBus >nul 2>&1
if errorlevel 1 (
  echo  [UYARI] ViGEmBus surucusu bulunamadi. Kurulum baslatiliyor...
  set "MSI=%VENV%\Lib\site-packages\vgamepad\win\vigem\install\x64\ViGEmBusSetup_x64.msi"
  call :surucu
)
echo.
echo  Uygulama aciliyor... Windows Guvenlik Duvari sorarsa "Erisime izin ver" deyin.
echo.
"%VPY%" "%~dp0pc\pcremote.py" %*
if errorlevel 1 pause
exit /b 0

:surucu
if exist "%MSI%" (
  msiexec /i "%MSI%"
) else (
  echo  ViGEmBus kurulum dosyasi bulunamadi. https://github.com/nefarius/ViGEmBus/releases adresinden kurun.
)
exit /b 0
