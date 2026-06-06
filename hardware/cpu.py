"""
cpu.py - Uso y temperatura del procesador.

  - Uso %  -> psutil (sin admin, multiplataforma).
  - Temp   -> LibreHardwareMonitor (requiere admin en Windows).

En Windows, psutil.sensors_temperatures() no devuelve nada, por eso la
temperatura sale siempre de LHM.
"""

import psutil

from hardware import monitor  # backend compartido de LibreHardwareMonitor


class CpuReader:
    """Lee uso (%) y temperatura (C) de la CPU."""

    def __init__(self):
        # psutil.cpu_percent() compara contra la lectura ANTERIOR. La primera
        # llamada siempre devuelve 0.0, asi que la "cebamos" una vez aqui para
        # que la primera lectura real ya sea valida.
        psutil.cpu_percent(interval=None)

    def usage_percent(self):
        """% de uso de CPU desde la ultima llamada (0-100) o None."""
        try:
            # interval=None -> no bloquea; mide respecto a la llamada previa.
            return psutil.cpu_percent(interval=None)
        except Exception:
            return None

    def temperature(self):
        """Temperatura de la CPU en C, o None si no esta disponible."""
        if not monitor.available:
            return None
        ht = monitor.HardwareType
        st = monitor.SensorType
        # Preferimos el sensor 'Package' (temperatura global del encapsulado).
        # Si no existe (algunos AMD lo llaman 'Tctl/Tdie'), caemos al primer
        # sensor de temperatura que reporte la CPU.
        value = monitor.read_sensor([ht.Cpu], st.Temperature, name_contains="Package")
        if value is None:
            value = monitor.read_sensor([ht.Cpu], st.Temperature)
        return value
