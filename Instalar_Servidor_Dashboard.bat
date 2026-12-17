@echo off
title Instalador de Servidor - Dashboard Operativo de Produccion
color 0B
cd /d "%~dp0"

echo ========================================================================
echo   INSTALACION AUTOMATICA - DASHBOARD OPERATIVO DE PRODUCCION
echo ========================================================================
echo.

:: 1. Verificar que Python este instalado en el servidor
echo [1/4] Verificando instalacion de Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Python no esta instalado o no esta agregado al PATH de Windows.
    echo Por favor instale Python 3.10+ (marcando "Add Python to PATH") y vuelva a ejecutar este script.
    pause
    exit /b 1
)
python --version
echo.

:: 2. Crear el entorno virtual (venv)
echo [2/4] Creando entorno virtual aislado (venv)...
if not exist "venv" (
    python -m venv venv
    if %errorlevel% neq 0 (
        color 0C
        echo [ERROR] No se pudo crear el entorno virtual. Verifique permisos en la carpeta.
        pause
        exit /b 1
    )
    echo     [OK] Entorno virtual creado.
) else (
    echo     [OK] El entorno virtual ya existe.
)
echo.

:: 3. Instalar dependencias desde requirements.txt
echo [3/4] Actualizando pip e instalando librerias necesarias...
"venv\Scripts\python.exe" -m pip install --upgrade pip
"venv\Scripts\pip.exe" install -r requirements.txt
if %errorlevel% neq 0 (
    color 0C
    echo [ERROR] Hubo un problema instalando las dependencias. Verifique conexion a internet/proxy.
    pause
    exit /b 1
)
echo     [OK] Todas las librerias se instalaron correctamente.
echo.

:: 4. Abrir puerto 8501 en el Firewall de Windows (requiere permisos de Administrador)
echo [4/4] Configurando regla de entrada en Firewall para puerto 8501...
netsh advfirewall firewall show rule name="Dashboard Operativo Manufactura" >nul 2>&1
if %errorlevel% neq 0 (
    netsh advfirewall firewall add rule name="Dashboard Operativo Manufactura" dir=in action=allow protocol=TCP localport=8501 >nul 2>&1
    if %errorlevel%==0 (
        echo     [OK] Puerto 8501 abierto en el Firewall.
    ) else (
        echo     [AVISO] No se pudo abrir el puerto automaticamente. Abra manualmente el puerto TCP 8501.
    )
) else (
    echo     [OK] La regla de Firewall ya existia.
)

echo.
echo ========================================================================
echo   INSTALACION COMPLETADA CON EXITO
echo   Para iniciar el servidor ejecute: Iniciar_Servidor_Dashboard.bat
echo   (Se recomienda registrar ese .bat en el Programador de Tareas al inicio)
echo ========================================================================
echo.
pause
