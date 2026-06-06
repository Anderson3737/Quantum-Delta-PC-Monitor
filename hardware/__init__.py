"""
hardware/__init__.py - Paquete de lectura de sensores.

Aqui vive el gestor COMPARTIDO de LibreHardwareMonitor (LHM). Tanto cpu.py
como gpu.py lo reutilizan: asi el DLL se carga UNA sola vez y abrimos una
unica sesion de hardware, en lugar de instanciar 'Computer' por separado en
cada modulo (lo que seria mas lento y podria chocar entre si).

Si LHM no se puede cargar (falta el DLL, no esta pythonnet, o se ejecuta sin
privilegios de administrador), el gestor queda en estado 'no disponible' y
todas las lecturas devuelven None. El overlay sigue funcionando con las
metricas que si se puedan obtener (uso de CPU/RAM via psutil, GPU NVIDIA via
pynvml).
"""

import os
import threading

from utils import config


class LHMMonitor:
    """Envoltura singleton sobre LibreHardwareMonitor mediante pythonnet."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        # Patron singleton seguro entre hilos: una sola instancia para toda la
        # aplicacion. El flag _initialized evita re-ejecutar __init__.
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.available = False
        self._computer = None
        self._HardwareType = None
        self._SensorType = None
        self._load_backend()

    def _load_backend(self):
        """Intenta cargar el DLL y abrir la sesion de LibreHardwareMonitor."""
        try:
            import clr  # pythonnet; el import falla si no esta instalado
        except Exception:
            return  # sin pythonnet no hay temperaturas; seguimos sin el

        dll_path = self._find_dll()
        if dll_path is None:
            return

        # Carga del ensamblado. Intentamos dos vias por robustez:
        loaded = False
        try:
            # 1) AddReference acepta la ruta (sin extension) en pythonnet 3.x.
            clr.AddReference(os.path.splitext(dll_path)[0])
            loaded = True
        except Exception:
            try:
                # 2) Plan B: cargar el ensamblado por ruta absoluta via reflexion.
                from System.Reflection import Assembly
                Assembly.LoadFile(dll_path)
                loaded = True
            except Exception:
                loaded = False
        if not loaded:
            return

        try:
            from LibreHardwareMonitor.Hardware import (
                Computer,
                HardwareType,
                SensorType,
            )
        except Exception:
            return

        self._HardwareType = HardwareType
        self._SensorType = SensorType

        # Activamos solo lo que necesitamos. Cada flag enciende un grupo de
        # sensores; dejamos fuera placa base, disco, red, etc.
        comp = Computer()
        comp.IsCpuEnabled = True
        comp.IsGpuEnabled = True
        comp.IsMemoryEnabled = True
        try:
            comp.Open()  # abre los drivers de bajo nivel (requiere admin)
        except Exception:
            return

        self._computer = comp
        self.available = True

    @staticmethod
    def _find_dll():
        """Busca el DLL de LHM probando los nombres conocidos en /assets."""
        for name in config.LHM_DLL_CANDIDATES:
            candidate = os.path.join(config.ASSETS_DIR, name)
            if os.path.isfile(candidate):
                return candidate
        return None

    def refresh(self):
        """
        Refresca las lecturas de todo el hardware activo. Hay que llamarlo
        UNA vez por ciclo antes de leer sensores; LHM no actualiza los valores
        por su cuenta.
        """
        if not self.available:
            return
        try:
            for hw in self._computer.Hardware:
                hw.Update()
                # Algunos componentes exponen 'subhardware' (p. ej. los
                # controladores integrados de la CPU); tambien se refrescan.
                for sub in hw.SubHardware:
                    sub.Update()
        except Exception:
            pass

    def read_sensor(self, hardware_types, sensor_type, name_contains=None):
        """
        Devuelve el valor (float) del primer sensor que cumpla los criterios,
        o None si no se encuentra:
          - hardware_types: lista de HardwareType aceptados (p. ej. [Cpu]).
          - sensor_type:    SensorType buscado (Temperature, Load, ...).
          - name_contains:  si se indica, el nombre del sensor debe contener
            ese texto (sin distinguir mayusculas). Sirve para elegir, por
            ejemplo, 'CPU Package' frente a un nucleo individual.
        """
        if not self.available:
            return None
        try:
            for hw in self._computer.Hardware:
                if hw.HardwareType not in hardware_types:
                    continue
                value = self._scan_sensors(hw, sensor_type, name_contains)
                if value is not None:
                    return value
        except Exception:
            return None
        return None

    def _scan_sensors(self, hardware, sensor_type, name_contains):
        """Recorre los sensores de un componente y de su subhardware."""
        def match(sensor):
            if sensor.SensorType != sensor_type:
                return None
            if name_contains and name_contains.lower() not in sensor.Name.lower():
                return None
            if sensor.Value is None:  # el sensor existe pero aun no tiene lectura
                return None
            return float(sensor.Value)

        for sensor in hardware.Sensors:
            value = match(sensor)
            if value is not None:
                return value
        for sub in hardware.SubHardware:
            for sensor in sub.Sensors:
                value = match(sensor)
                if value is not None:
                    return value
        return None

    @property
    def HardwareType(self):
        return self._HardwareType

    @property
    def SensorType(self):
        return self._SensorType


# Instancia compartida lista para importar desde cpu.py y gpu.py.
monitor = LHMMonitor()
