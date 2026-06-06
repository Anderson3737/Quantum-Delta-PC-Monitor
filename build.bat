@echo off
REM ============================================================
REM build.bat - Compila el overlay en un .exe standalone
REM Requiere: Python 3.x con las dependencias de requirements.txt
REM Ejecuta este .bat desde la carpeta raiz del proyecto.
REM ============================================================

REM (Opcional) entorno virtual aislado:
REM python -m venv .venv
REM call .venv\Scripts\activate.bat

echo Instalando dependencias...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo Compilando con PyInstaller...
REM   --onefile     : un unico .exe
REM   --noconsole   : sin ventana de consola (overlay puro)
REM   --uac-admin   : el .exe pide privilegios de administrador (UAC) al abrir
REM   --name        : nombre del ejecutable
REM   --add-data    : incluye el DLL de LibreHardwareMonitor dentro del .exe
REM                   (sintaxis Windows -> ORIGEN;DESTINO, el ; es el separador)
REM Si tu DLL se llama LibreHardwareMonitorLib.dll, cambia el nombre abajo.
REM Si LHM necesita HidSharp.dll, anade otra linea --add-data para ese archivo.
pyinstaller --onefile --noconsole --uac-admin ^
  --name "PCPerfMonitor" ^
  --add-data "assets\LibreHardwareMonitor.dll;assets" ^
  main.py

echo.
echo Listo. El ejecutable esta en la carpeta dist\
echo Si el .exe falla al cargar pythonnet, recompila anadiendo:
echo   --collect-all pythonnet --collect-all clr_loader
pause
