@echo off
chcp 437 >nul
color 0A
cd /d "%~dp0"
set ERRFILE=%~dp0ERRORPXGIA.txt
set BILLDIR=%~dp0bill
set LIBSDIR=%~dp0bill\libs
if exist "%ERRFILE%" del "%ERRFILE%"
cls

echo.
echo  =======================================================
echo   PXG 3D ENGINE - Motor Grafico Propio
echo   Project XS GAME - PxgGame3D
echo  =======================================================
echo.
echo  [FASE 1] PXG 3D ENGINE arrancando...
echo  [FASE 1] Motor  : PXG 3D ENGINE
echo  [FASE 1] Render : Python + PyOpenGL + Pygame
echo  [FASE 1] Ruta   : %~dp0
echo.

:: CHECK PYTHON
echo  [CHECK ] Buscando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 goto :nopython
for /f "tokens=*" %%v in ('python --version 2^>^&1') do set PY_VER=%%v
echo  [  OK  ] %PY_VER%
echo.
goto :fase2

:nopython
color 0C
echo  ERROR: Python NO encontrado
echo  Descarga: https://www.python.org/downloads/
echo  Marca: Add Python to PATH
echo [ERROR] Python no encontrado > "%ERRFILE%"
pause
exit /b 1

:: FASE 2 - AUTO-UPDATER
:fase2
echo  [FASE 2] Buscando actualizaciones en GitHub...
echo.
if not exist "%BILLDIR%\updater.py" goto :fase3
python "%BILLDIR%\updater.py"
if %errorlevel%==10 goto :reiniciar
goto :fase3

:reiniciar
echo.
echo  Juego actualizado - Reiniciando en 3 segundos...
timeout /t 3 /nobreak >nul
start "" "%~f0"
exit /b 0

:: FASE 3 - VERIFICAR LIBS
:fase3
echo.
echo  [FASE 3] Verificando librerias en bill\libs\ ...
echo.
set LIBS_OK=1
python -c "import sys; sys.path.insert(0,r'%LIBSDIR%'); import pygame" >nul 2>&1
if %errorlevel% neq 0 set LIBS_OK=0
python -c "import sys; sys.path.insert(0,r'%LIBSDIR%'); import OpenGL" >nul 2>&1
if %errorlevel% neq 0 set LIBS_OK=0
if %LIBS_OK%==0 goto :instalar
goto :libs_ok

:instalar
echo  [ INFO ] Instalando librerias en bill\libs\ ...
echo  [ INFO ] El equipo NO se modifica.
echo.
if not exist "%BILLDIR%\install.py" goto :noinstall
echo  [ BILL ] Ejecutando bill\install.py ...
echo  -------------------------------------------------------
python "%BILLDIR%\install.py"
if %errorlevel% neq 0 goto :installfail
echo  -------------------------------------------------------
echo  [  OK  ] Instalacion completada.
echo.
goto :fase4

:noinstall
color 0C
echo  ERROR: No se encuentra bill\install.py
echo [ERROR] bill\install.py no encontrado >> "%ERRFILE%"
pause
exit /b 1

:installfail
color 0C
echo  ERROR: El instalador fallo.
echo  Abre CMD como Admin y corre: python bill\install.py
echo [ERROR] bill\install.py fallo >> "%ERRFILE%"
pause
exit /b 1

:libs_ok
echo  [  OK  ] pygame    OK en bill\libs\
echo  [  OK  ] PyOpenGL  OK en bill\libs\
echo.

:: FASE 4 - VERIFICAR ARCHIVOS
:fase4
echo  [FASE 4] Verificando archivos del juego...
echo.
if not exist "assets\main.py" goto :nomain
echo  [  OK  ] assets\main.py
if not exist "assets\player.py" echo  [WARN ] assets\player.py no encontrado
if not exist "assets\world.py" echo  [WARN ] assets\world.py no encontrado
if not exist "assets\settings.py" echo  [WARN ] assets\settings.py no encontrado
if not exist "assets\error_logger.py" echo  [WARN ] assets\error_logger.py no encontrado
if exist "assets\player.py" echo  [  OK  ] assets\player.py
if exist "assets\world.py" echo  [  OK  ] assets\world.py
if exist "assets\settings.py" echo  [  OK  ] assets\settings.py
if exist "assets\error_logger.py" echo  [  OK  ] assets\error_logger.py
if exist "assets\textures" echo  [  OK  ] assets\textures\
if not exist "assets\textures" echo  [WARN ] assets\textures\ no encontrada
echo.
set /p GAME_VER=<version.txt
echo  [  VER ] Version: %GAME_VER%
echo.
goto :lanzar

:nomain
color 0C
echo  ERROR: No se encuentra assets\main.py
echo [ERROR] assets\main.py no encontrado >> "%ERRFILE%"
pause
exit /b 1

:: LANZAR JUEGO
:lanzar
echo  =======================================================
echo   PXG 3D ENGINE listo - Iniciando juego...
echo   Libs locales: bill\libs\
echo  =======================================================
echo.
timeout /t 2 /nobreak >nul
python "%BILLDIR%\loader.py" 2>>"%ERRFILE%"
if %errorlevel% neq 0 goto :gameerror
goto :fin

:gameerror
color 0C
echo.
echo  =======================================================
echo   El juego cerro con error
echo  =======================================================
echo  Revisa ERRORPXGIA.txt
echo [ERROR] El juego cerro con error >> "%ERRFILE%"
pause

:fin
