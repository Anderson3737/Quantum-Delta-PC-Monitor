"""
gpu.py - Uso y temperatura de la GPU con deteccion automatica de fabricante.

Estrategia:
  - NVIDIA       -> pynvml (NVML). Directo y no requiere admin para uso/temp.
  - AMD / Intel  -> LibreHardwareMonitor.

La deteccion ocurre una sola vez en __init__: si NVML inicializa y hay al
menos una GPU NVIDIA, se usa esa via; en caso contrario se cae a LHM.
"""

from hardware import monitor  # backend compartido de LibreHardwareMonitor


class GpuReader:
    """Lee uso (%) y temperatura (C) de la GPU activa."""

    def __init__(self):
        self.backend = None       # "nvidia" | "lhm" | None
        self._nvml = None
        self._handle = None
        self._lhm_types = None    # HardwareType de GPU a buscar en LHM

        # Orden de preferencia: NVIDIA por NVML; si no, LHM (AMD/Intel/Nvidia).
        if self._init_nvidia():
            self.backend = "nvidia"
        elif self._init_lhm():
            self.backend = "lhm"
        # Si ninguno funciona, backend = None y todo devuelve None.

    # ---- NVIDIA (pynvml) --------------------------------------------------
    def _init_nvidia(self):
        try:
            import pynvml
            pynvml.nvmlInit()
            if pynvml.nvmlDeviceGetCount() < 1:
                pynvml.nvmlShutdown()
                return False
            self._nvml = pynvml
            # Tomamos la primera GPU (indice 0). Suficiente para un overlay.
            self._handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            return True
        except Exception:
            return False

    # ---- AMD / Intel (LibreHardwareMonitor) -------------------------------
    def _init_lhm(self):
        if not monitor.available:
            return False
        ht = monitor.HardwareType
        # AMD e Intel primero; NVIDIA como red de seguridad por si pynvml fallo
        # pero LHM si ve la tarjeta.
        self._lhm_types = [ht.GpuAmd, ht.GpuIntel, ht.GpuNvidia]
        return True

    # ---- Lecturas publicas ------------------------------------------------
    def usage_percent(self):
        """% de uso de la GPU (0-100) o None."""
        if self.backend == "nvidia":
            try:
                # .gpu = % de tiempo que la GPU estuvo ejecutando trabajo.
                rates = self._nvml.nvmlDeviceGetUtilizationRates(self._handle)
                return float(rates.gpu)
            except Exception:
                return None
        if self.backend == "lhm":
            st = monitor.SensorType
            # En LHM el uso global de la GPU se reporta como 'GPU Core' (Load).
            value = monitor.read_sensor(self._lhm_types, st.Load, name_contains="Core")
            if value is None:
                value = monitor.read_sensor(self._lhm_types, st.Load)
            return value
        return None

    def temperature(self):
        """Temperatura de la GPU en C o None."""
        if self.backend == "nvidia":
            try:
                temp = self._nvml.nvmlDeviceGetTemperature(
                    self._handle, self._nvml.NVML_TEMPERATURE_GPU
                )
                return float(temp)
            except Exception:
                return None
        if self.backend == "lhm":
            st = monitor.SensorType
            # 'GPU Core' tambien es el nombre habitual del sensor de temperatura.
            value = monitor.read_sensor(self._lhm_types, st.Temperature, name_contains="Core")
            if value is None:
                value = monitor.read_sensor(self._lhm_types, st.Temperature)
            return value
        return None

    def shutdown(self):
        """Libera NVML al cerrar la app (buena practica con pynvml)."""
        if self.backend == "nvidia" and self._nvml is not None:
            try:
                self._nvml.nvmlShutdown()
            except Exception:
                pass
