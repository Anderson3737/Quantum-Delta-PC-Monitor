# Quantum Delta PC Performance Monitor

A real-time CPU, GPU and RAM overlay for Windows 11. Build the standalone executable
with `build.bat` (see **Build Executable** below); it runs as Administrator with no
Python installation required.

## Metrics
- CPU: usage % and temperature (°C)
- GPU: usage % and temperature (°C)
- RAM: usage %
- You can change the colors and values.

Color thresholds: **white** normal → **yellow** (usage ≥60% / temp ≥70°C) →
**red** (usage ≥85% / temp ≥85°C).

## Usage
- **Right-click** the overlay bar to open Settings
- **Double-click** the overlay bar to close it
- **System tray icon** (near the clock) → double-click to show/hide the overlay
- Right-click the tray icon for: Show/Hide, Settings, Exit

## Requirements
- Windows 11 (also works on Windows 10)
- Administrator privileges (required to read temperatures)
- `assets/LibreHardwareMonitorLib.dll` for CPU/GPU temperatures
- .NET Runtime (included with Windows 11 by default)

## Run from Source
```bat
pip install -r requirements.txt
```
Open a terminal **as Administrator** and run:
```bat
python main.py
```

## Build Executable
```bat
build.bat
```
The executable is output to `dist\QuantumDelta.exe` and will prompt UAC (admin) on launch.

## Automatic GPU Detection
| Manufacturer | Data Source          | Requires Admin |
|-------------|----------------------|:--------------:|
| NVIDIA      | pynvml (NVML)        | No             |
| AMD         | LibreHardwareMonitor | Yes            |
| Intel       | LibreHardwareMonitor | Yes            |

> **Note:** Integrated GPUs (iGPU) may show load % but temperature will
> display as `--`. This is normal — iGPUs do not expose temperature sensors
> via LibreHardwareMonitor.

## Settings
All settings are configurable via right-click on the overlay bar:
colors, thresholds, position, transparency, font, refresh rate,
border style, and corner radius. Settings are saved automatically.

## Troubleshooting
- **Temperatures show `--`**: run as Administrator, or verify the DLL is in `assets/`.
- **Overlay hides on click**: make sure you are running as Administrator.
- **Overlay appears behind taskbar**: increase `OFFSET_Y` in Settings → Position.
- **`pynvml` fails to install**: try `pip install nvidia-ml-py` instead.
- **`.exe` does not load pythonnet**: recompile with `--collect-all pythonnet --collect-all clr_loader` (see `build.bat`).
- **Cannot close the overlay**: if `CLICK_THROUGH=True` is active, double-click won't work — kill it from Task Manager or use the tray icon Exit option.

## Developed by
**Anderson Santos**
