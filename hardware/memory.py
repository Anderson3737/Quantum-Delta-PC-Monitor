"""
memory.py - Lectura del uso de RAM.

Usa psutil, que es multiplataforma y no requiere privilegios de administrador.
"""

import psutil


class MemoryReader:
    """Lee el porcentaje de RAM en uso del sistema."""

    def usage_percent(self):
        """
        Devuelve el % de memoria fisica usada (0-100) como float,
        o None si por alguna razon no se puede leer.
        """
        try:
            # virtual_memory().percent ya viene calculado por psutil:
            # (total - available) / total * 100
            return psutil.virtual_memory().percent
        except Exception:
            return None
