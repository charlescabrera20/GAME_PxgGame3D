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

:: -------------------------------------------------------
:: CHECK PYTHON
:: -------------------------------------------------------
echo  [CHECK ] Buscando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo.
    echo  ERROR: Python NO encontrado
    echo.
    echo  Descarga Python 3.8+ desde:
    echo    https://www.python.org/downloads/
    echo  Al instalar marca: Add Python to PATH
    echo.
    echo [ERROR] Python no encontrado > "%ERRFILE%"
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('python --version 2^>^&1') do set PY_VER=%%v
echo  [  OK  ] %PY_VER%
echo.

:: -------------------------------------------------------
:: FASE 2 - AUTO-UPDATER desde GitHub
:: -------------------------------------------------------
echo  [FASE 2] Buscando actualizaciones en GitHub...
echo.

if exist "%BILLDIR%\updater.py" (
    python "%BILLDIR%\updater.py"
    set UPD_CODE=%errorlevel%
    if %UPD_CODE%==10 (
        echo.
        echo  Juego actualizado - Reiniciando en 3 segundos...
        timeout /t 3 /nobreak >nul
        start "" "%~f0"
        exit /b 0
    )
) else (
    echo  [WARN ] updater.py no encontrado, omitiendo update.
)
echo.

:: -------------------------------------------------------
:: FASE 3 - VERIFICAR LIBS LOCALES en bill\libs\
:: -------------------------------------------------------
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
echo  [ INFO ] Librerias faltantes. Instalando en bill\libs\...
echo  [ INFO ] El equipo NO se modifica.
echo.
if not exist "%BILLDIR%\install.py" (
    color 0C
    echo  ERROR: No se encuentra bill\install.py
    echo [ERROR] bill\install.py no encontrado >> "%ERRFILE%"
    pause
    exit /b 1
)
echo  [ BILL ] Ejecutando bill\install.py ...
echo  -------------------------------------------------------
python "%BILLDIR%\install.py"
if %errorlevel% neq 0 (
    color 0C
    echo.
    echo  ERROR: El instalador fallo.
    echo  Abre CMD como Administrador y corre:
    echo    python bill\install.py
    echo [ERROR] bill\install.py fallo >> "%ERRFILE%"
    pause
    exit /b 1
)
echo  -------------------------------------------------------
echo.
echo  [  OK  ] Instalacion completada en bill\libs\
echo.
goto :fase4

:libs_ok
echo  [  OK  ] pygame    encontrado en bill\libs\
echo  [  OK  ] PyOpenGL  encontrado en bill\libs\
echo.

:: -------------------------------------------------------
:: FASE 4 - VERIFICAR ARCHIVOS DEL JUEGO
:: -------------------------------------------------------
:fase4
echo  [FASE 4] Verificando archivos del juego...
echo.

if not exist "assets\main.py" (
    color 0C
    echo.
    echo  ERROR: No se encuentra assets\main.py
    echo [ERROR] assets\main.py no encontrado >> "%ERRFILE%"
    pause
    exit /b 1
)

echo  [  OK  ] assets\main.py
for %%f in (player.py world.py settings.py error_logger.py) do (
    if not exist "assets\%%f" (
        echo  [WARN ] assets\%%f no encontrado
        echo [WARN] assets\%%f no encontrado >> "%ERRFILE%"
    ) else (
        echo  [  OK  ] assets\%%f
    )
)
if exist "assets\textures" (
    echo  [  OK  ] assets\textures\
) else (
    echo  [WARN ] assets\textures\ no encontrada
    echo [WARN] assets\textures no encontrada >> "%ERRFILE%"
)
echo.

if exist "version.txt" (
    set /p GAME_VER=<version.txt
    echo  [  VER ] Version: %GAME_VER%
    echo.
)

:: -------------------------------------------------------
:: LANZAR JUEGO via bill\loader.py
:: -------------------------------------------------------
echo  =======================================================
echo   PXG 3D ENGINE listo - Iniciando juego...
echo   Libs locales: bill\libs\
echo  =======================================================
echo.
timeout /t 2 /nobreak >nul

python "%BILLDIR%\loader.py" 2>>"%ERRFILE%"
set EXITCODE=%errorlevel%

if %EXITCODE% neq 0 (
    color 0C
    echo.
    echo  =======================================================
    echo   El juego cerro con error  (codigo: %EXITCODE%)
    echo  =======================================================
    echo.
    echo  Revisa ERRORPXGIA.txt
    echo [ERROR] El juego cerro con codigo: %EXITCODE% >> "%ERRFILE%"
    pause
)
