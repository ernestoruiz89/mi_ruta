@echo off
setlocal EnableExtensions
chcp 65001 >nul
title Mi Ruta - Iniciador
cd /d "%~dp0"

echo.
echo ========================================
echo        Iniciando Mi Ruta
echo ========================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    where py >nul 2>&1
    if errorlevel 1 goto :falta_python
    set "PY_CMD=py"
) else (
    set "PY_CMD=python"
)

where pnpm >nul 2>&1
if errorlevel 1 goto :falta_pnpm

if not exist "backend\.venv\Scripts\python.exe" (
    echo [1/5] Creando entorno virtual de Python...
    %PY_CMD% -m venv "backend\.venv"
    if errorlevel 1 goto :error_preparacion
) else (
    echo [1/5] Entorno virtual de Python listo.
)

if not exist "backend\.venv\Lib\site-packages\flask" (
    echo [2/5] Instalando dependencias de Python...
    "backend\.venv\Scripts\python.exe" -m pip install -r "backend\requirements.txt" --disable-pip-version-check
    if errorlevel 1 goto :error_preparacion
) else (
    echo [2/5] Dependencias de Python listas.
)

if not exist "frontend\node_modules" (
    echo [3/5] Instalando dependencias del frontend...
    pushd "frontend"
    call pnpm install
    if errorlevel 1 (popd & goto :error_preparacion)
    popd
) else (
    echo [3/5] Dependencias del frontend listas.
)

if not exist "backend\base_conocimiento\.env" copy /Y "backend\base_conocimiento\.env.example" "backend\base_conocimiento\.env" >nul
if not exist "backend\motor_inferencia\.env" copy /Y "backend\motor_inferencia\.env.example" "backend\motor_inferencia\.env" >nul
if not exist "frontend\.env" if exist "frontend\.env.example" copy /Y "frontend\.env.example" "frontend\.env" >nul

echo [4/5] Abriendo base de conocimiento y motor de inferencia...
start "Mi Ruta - Base de conocimiento" /D "%~dp0backend\base_conocimiento" cmd /k "..\.venv\Scripts\python.exe ejecutar.py"
timeout /t 3 /nobreak >nul
start "Mi Ruta - Motor de inferencia" /D "%~dp0backend\motor_inferencia" cmd /k "..\.venv\Scripts\python.exe ejecutar.py"

echo [5/5] Abriendo interfaz React...
start "Mi Ruta - Frontend React" /D "%~dp0frontend" cmd /k "pnpm dev"
timeout /t 5 /nobreak >nul
start "" "http://localhost:5173"

echo.
echo Mi Ruta se abrio en http://localhost:5173
echo Motor: http://localhost:5000
echo Base de conocimiento: http://localhost:5001
echo Para detenerla, cierra las tres ventanas de servicio.
timeout /t 4 /nobreak >nul
exit /b 0

:falta_python
echo [ERROR] No se encontro Python 3.12 o posterior.
pause
exit /b 1

:falta_pnpm
echo [ERROR] No se encontro pnpm. Instala con: npm install -g pnpm
pause
exit /b 1

:error_preparacion
echo [ERROR] No fue posible preparar la aplicacion.
pause
exit /b 1
