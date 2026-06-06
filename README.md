# Real Time PC Performance Monitoring in Taskbar

Overlay minimalista para Windows 11 que muestra, sobre el taskbar, el uso y la
temperatura de CPU/GPU y el uso de RAM en tiempo real. Sin bordes, sin barra de
titulo, siempre visible.

## Metricas
- CPU: % de uso y temperatura (°C)
- GPU: % de uso y temperatura (°C)
- RAM: % de uso

Colores por umbral: **verde** normal -> **amarillo** (uso ≥60% / temp ≥70°C) ->
**rojo** (uso ≥85% / temp ≥85°C).

## Requisitos
- Windows 11 (tambien funciona en 10)
- Python 3.x
- `assets/LibreHardwareMonitor.dll` (o `LibreHardwareMonitorLib.dll`) para las temperaturas
- **Ejecutar como Administrador** (sin admin, las temperaturas salen como `--`)

## Uso en desarrollo
```bat
pip install -r requirements.txt
```
Abre una terminal **como Administrador** y ejecuta:
```bat
python main.py
```
**Doble clic** sobre la barra para cerrarla.

## Compilar a .exe
```bat
build.bat
```
El ejecutable queda en `dist\PCPerfMonitor.exe` y pide UAC (admin) al abrirse.

## Deteccion automatica de GPU
| Fabricante | Fuente de datos      | Requiere admin |
|-----------|----------------------|:--------------:|
| NVIDIA    | pynvml (NVML)        | No             |
| AMD       | LibreHardwareMonitor | Si             |
| Intel     | LibreHardwareMonitor | Si             |

## Ajustes
Todo se configura en **`utils/config.py`**: colores, umbrales, anclaje y
desplazamiento sobre el taskbar, transparencia, fuente, intervalo de refresco y
modo click-through.

## Problemas comunes
- **Las temperaturas salen `--`**: no estas como Administrador, o falta el DLL en `assets/`.
- **El overlay queda detras del taskbar**: ya se reafirma "siempre encima" cada ciclo; si tu equipo lo tapa igualmente, sube `OFFSET_Y` en `config.py` para colocarlo justo encima del taskbar.
- **`pynvml` falla al instalar**: prueba `pip install nvidia-ml-py` (provee el mismo modulo `pynvml`).
- **El `.exe` no carga pythonnet**: recompila con `--collect-all pythonnet --collect-all clr_loader` (ver nota en `build.bat`).
- **No puedo cerrarlo**: si activaste `CLICK_THROUGH=True`, el doble-clic no funciona; cierralo desde el Administrador de tareas.
