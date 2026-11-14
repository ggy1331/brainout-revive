@echo off
chcp 65001 >nul
rem BRAIN / OUT classic: start a deathmatch server (Hospital, Mall) and join it.
rem Usage: host.bat [bots]   - number of bots, default 0. Nickname: name.txt
setlocal
cd /d "%~dp0"
rem Nickname: asked once, remembered in name.txt (latin letters / digits)
set "NAME="
if exist name.txt set /p NAME=<name.txt
if "%NAME%"=="" set /p "NAME=Ваш ник (латиница/цифры, без пробелов): "
if "%NAME%"=="" set "NAME=%USERNAME%"
> name.txt echo %NAME%
set "BOTS=%~1"
if "%BOTS%"=="" set "BOTS=0"
set server_settings={"bots":%BOTS%}
set "room_settings="
set "JAVA=java"
if exist "C:\Program Files\Java\jdk-17\bin\java.exe" set "JAVA=C:\Program Files\Java\jdk-17\bin\java.exe"
if exist "%~dp0jre\bin\java.exe" set "JAVA=%~dp0jre\bin\java.exe"
set "SLOG=%~dp0server-last.log"
if exist "%SLOG%" del "%SLOG%"
echo Запускаем сервер (deathmatch, боты: %BOTS%)...
echo Друзьям: connect.bat и ваш IP в Radmin VPN.
start "BrainOut classic server" /D "%~dp0server" cmd /c ""%JAVA%" -jar brainout-server.jar no 36555,36556,36557 --offline --settings server-settings.json --maps maps-set-classic.json > "%SLOG%" 2>&1"
for /l %%i in (1,1,90) do (
    timeout /t 1 /nobreak >nul
    findstr /c:"Initialized!" "%SLOG%" >nul 2>&1 && goto ready
    findstr /c:"ERROR: Failed to load." "%SLOG%" >nul 2>&1 && (echo Сервер не запустился, см. server-last.log & pause & exit /b 1)
)
:ready
start "BrainOut classic" /D "%~dp0client" cmd /c ""%JAVA%" -jar brainout-desktop.jar --offline --unsafe --name %NAME% --connect brainout://bG9jYWxob3N0OzM2NTU1OzM2NTU2OzM2NTU3 > "%~dp0client-last.log" 2>&1"
endlocal
