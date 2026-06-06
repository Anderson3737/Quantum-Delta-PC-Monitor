"""
main.py - Punto de entrada del monitor de rendimiento.

Conecta las piezas:
    hardware (sensores) -> provider -> overlay (UI) + tray (control)

Ejecutar SIEMPRE como Administrador para que se lean las temperaturas.
"""

import ctypes
import sys

# Declare DPI awareness before any window is created so Windows renders
# the overlay at native resolution instead of scaling it up (which causes blur).
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

from hardware import monitor
from hardware.cpu import CpuReader
from hardware.gpu import GpuReader
from hardware.memory import MemoryReader
from ui.overlay import Overlay
from ui.tray import TrayIcon


def is_admin():
    """True si el proceso corre con privilegios de administrador (Windows)."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def build_provider(cpu, gpu, mem):
    """Funcion sin argumentos que produce el dict de metricas por ciclo."""
    def provider():
        monitor.refresh()  # un unico refresco de LHM por ciclo
        return {
            "cpu_load": cpu.usage_percent(),
            "cpu_temp": cpu.temperature(),
            "gpu_load": gpu.usage_percent(),
            "gpu_temp": gpu.temperature(),
            "ram_load": mem.usage_percent(),
        }
    return provider


def main():
    if not is_admin():
        print("[AVISO] Ejecuta como Administrador para leer las temperaturas.")

    cpu = CpuReader()
    gpu = GpuReader()
    mem = MemoryReader()

    overlay = Overlay(build_provider(cpu, gpu, mem))

    # Tray icon: mostrar/ocultar, settings, salir
    tray = TrayIcon(overlay)
    overlay.tray = tray   # para que overlay.close() pueda detenerlo
    tray.start()

    try:
        overlay.run()
    finally:
        tray.stop()
        gpu.shutdown()  # libera NVML si se uso


if __name__ == "__main__":
    main()
    sys.exit(0)
