@echo off
chcp 65001 >nul
cd /d "%~dp0"
title PC Remote - Guncelleme
echo.
echo  PC Remote en son surume guncelleniyor (ayarlariniz ve kurulumunuz korunur)...
echo  Once acik olan PC Remote penceresini kapatin.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop';" ^
  "$z=Join-Path $env:TEMP 'pcr-guncel.zip'; $d=Join-Path $env:TEMP 'pcr-guncel';" ^
  "Invoke-WebRequest 'https://github.com/Arda8789/pc-remote/archive/refs/heads/main.zip' -OutFile $z -UseBasicParsing;" ^
  "if (Test-Path $d) { Remove-Item $d -Recurse -Force }; Expand-Archive $z $d -Force;" ^
  "$s = Get-ChildItem $d | Select-Object -First 1;" ^
  "Get-ChildItem $s.FullName | ForEach-Object { Copy-Item $_.FullName -Destination '%~dp0.' -Recurse -Force };" ^
  "Remove-Item $z -Force; Remove-Item $d -Recurse -Force; Write-Host '  Guncelleme tamam.' -ForegroundColor Green"
if errorlevel 1 (
  echo.
  echo  [HATA] Guncelleme indirilemedi. Depo gizli ^(private^) ise GitHub'dan ZIP'i elle indirin.
)
echo.
pause
