@echo off
chcp 65001 >nul
rem BRAIN / OUT classic: join a friend's server by IP (LAN / Radmin VPN).
rem Usage: connect.bat [IP]   - without arguments it asks; the last IP is remembered.
setlocal
cd /d "%~dp0"
rem Nickname: asked once, remembered in name.txt (latin letters / digits)
set "NAME="
if exist name.txt set /p NAME=<name.txt
if "%NAME%"=="" set /p "NAME=Ваш ник (латиница/цифры, без пробелов): "
if "%NAME%"=="" set "NAME=%USERNAME%"
> name.txt echo %NAME%
set "IP=%~1"
set "LAST_IP="
if exist connect-last.txt set /p LAST_IP=<connect-last.txt
if "%IP%"=="" (
    if defined LAST_IP (
        set /p "IP=IP хоста [Enter = %LAST_IP%]: "
    ) else (
        set /p "IP=IP хоста (Radmin VPN, например 26.x.x.x): "
    )
)
if "%IP%"=="" set "IP=%LAST_IP%"
if "%IP%"=="" (echo Не указан IP. & pause & exit /b 1)
> connect-last.txt echo %IP%
for /f %%i in ('powershell -NoProfile -Command "[Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes('%IP%;36555;36556;36557'))"') do set "LOC=%%i"
set "JAVA=java"
if exist "C:\Program Files\Java\jdk-17\bin\java.exe" set "JAVA=C:\Program Files\Java\jdk-17\bin\java.exe"
if exist "%~dp0jre\bin\java.exe" set "JAVA=%~dp0jre\bin\java.exe"
echo Подключаемся к %IP% ...
start "BrainOut classic" /D "%~dp0client" cmd /c ""%JAVA%" -jar brainout-desktop.jar --offline --unsafe --name %NAME% --connect brainout://%LOC% > "%~dp0client-last.log" 2>&1"
endlocal
