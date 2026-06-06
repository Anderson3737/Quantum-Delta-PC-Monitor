"""
tray.py - Icono en la bandeja del sistema (system tray).

Permite mostrar/ocultar el overlay, abrir Settings y salir, todo desde el
icono junto al reloj de Windows. Corre en un hilo aparte para no bloquear
el mainloop de Tkinter.
"""

import os
import sys
import threading

import pystray
from PIL import Image

from utils import config


def _icon_path():
    """Ruta al icon.ico tanto en dev como dentro del .exe (PyInstaller)."""
    base = getattr(sys, "_MEIPASS", config.BASE_DIR)
    for name in ("icon.ico", "icon.png"):
        p = os.path.join(base, "assets", name)
        if os.path.isfile(p):
            return p
    return None


def _load_image():
    """Carga el icono; si falla, genera un cuadro de respaldo."""
    path = _icon_path()
    if path:
        try:
            return Image.open(path)
        except Exception:
            pass
    # Respaldo: cuadrado cyan simple
    return Image.new("RGBA", (64, 64), (0, 229, 255, 255))


class TrayIcon:
    """
    Envuelve pystray. Recibe el overlay para controlarlo.
    Toda accion sobre Tkinter se reenvia al hilo principal con root.after,
    porque Tkinter NO es thread-safe.
    """

    def __init__(self, overlay):
        self.overlay = overlay
        self._image = _load_image()
        self._icon = pystray.Icon(
            "QuantumDelta",
            self._image,
            "Quantum Delta PC Performance Monitor",
            menu=self._build_menu(),
        )
        self._thread = None

    def _build_menu(self):
        return pystray.Menu(
            pystray.MenuItem(
                "Mostrar / Ocultar",
                self._on_toggle,
                default=True,           # doble clic en el icono = toggle
            ),
            pystray.MenuItem("Settings", self._on_settings),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Salir", self._on_exit),
        )

    # ---- Acciones (se ejecutan en el hilo del tray -> reenviar a Tkinter) ----
    def _on_toggle(self, icon, item):
        self.overlay.root.after(0, self.overlay.toggle_visible)

    def _on_settings(self, icon, item):
        self.overlay.root.after(0, self.overlay.open_settings)

    def _on_exit(self, icon, item):
        icon.stop()
        self.overlay.root.after(0, self.overlay.close)

    # ---- Ciclo de vida -------------------------------------------------------
    def start(self):
        """Arranca el tray en un hilo daemon para no bloquear el mainloop."""
        self._thread = threading.Thread(target=self._icon.run, daemon=True)
        self._thread.start()

    def stop(self):
        try:
            self._icon.stop()
        except Exception:
            pass
