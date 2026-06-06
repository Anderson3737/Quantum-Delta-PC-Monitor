"""config.py - Central configuration for the overlay."""

import os, sys, json

if getattr(sys, "frozen", False):
    BASE_DIR      = sys._MEIPASS
    SETTINGS_FILE = os.path.join(os.path.dirname(sys.executable), "settings.json")
else:
    BASE_DIR      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")

ASSETS_DIR         = os.path.join(BASE_DIR, "assets")
LHM_DLL_CANDIDATES = ["LibreHardwareMonitorLib.dll", "LibreHardwareMonitor.dll"]

# Refresh
UPDATE_INTERVAL_MS = 1000

# Window
WINDOW_ALPHA   = 0.85
WINDOW_BG      = "#0a0a0f"
TASKBAR_ANCHOR = "top-right"
OFFSET_X       = 12
OFFSET_Y       = 0
PADDING_X      = 14
PADDING_Y      = 5
CLICK_THROUGH  = False

# Font
FONT_FAMILY = "Consolas"
FONT_SIZE   = 10
FONT_WEIGHT = "bold"

# Value colors (by threshold)
COLOR_NORMAL      = "#ffffff"
COLOR_WARNING     = "#ffd700"
COLOR_CRITICAL    = "#ff3131"
COLOR_UNAVAILABLE = "#5a5a66"

# Label colors (CPU / GPU / RAM text)
COLOR_LABEL = "#8a8a99"
COLOR_CPU   = "#8a8a99"
COLOR_GPU   = "#8a8a99"
COLOR_RAM   = "#8a8a99"

# Bar shape & border
BAR_RADIUS       = 0        # 0=rectangular, up to 20=rounded/oval
BAR_BORDER       = "none"   # "none" | "solid" | "3d"
BAR_BORDER_COLOR = "#aaaaaa"
BAR_BORDER_WIDTH = 1

# Thresholds
LOAD_WARN = 60
LOAD_CRIT = 85
TEMP_WARN = 70
TEMP_CRIT = 85

# Text
PLACEHOLDER = "--"
SEPARATOR   = "  |  "

# Color helpers
def color_for_load(value):
    if value is None:      return COLOR_UNAVAILABLE
    if value >= LOAD_CRIT: return COLOR_CRITICAL
    if value >= LOAD_WARN: return COLOR_WARNING
    return COLOR_NORMAL

def color_for_temp(value):
    if value is None:      return COLOR_UNAVAILABLE
    if value >= TEMP_CRIT: return COLOR_CRITICAL
    if value >= TEMP_WARN: return COLOR_WARNING
    return COLOR_NORMAL

# Persistence
_SAVEABLE = [
    "WINDOW_ALPHA","WINDOW_BG","TASKBAR_ANCHOR","OFFSET_X","OFFSET_Y",
    "PADDING_X","PADDING_Y","CLICK_THROUGH",
    "FONT_FAMILY","FONT_SIZE","FONT_WEIGHT",
    "COLOR_NORMAL","COLOR_WARNING","COLOR_CRITICAL","COLOR_LABEL",
    "COLOR_UNAVAILABLE","COLOR_CPU","COLOR_GPU","COLOR_RAM",
    "BAR_RADIUS","BAR_BORDER","BAR_BORDER_COLOR","BAR_BORDER_WIDTH",
    "LOAD_WARN","LOAD_CRIT","TEMP_WARN","TEMP_CRIT","UPDATE_INTERVAL_MS",
]

def update_from_dict(d):
    g = globals()
    for k,v in d.items():
        if k in _SAVEABLE and k in g:
            g[k] = v

def save():
    try:
        g = globals()
        with open(SETTINGS_FILE,"w",encoding="utf-8") as f:
            json.dump({k:g[k] for k in _SAVEABLE if k in g}, f, indent=2)
    except Exception:
        pass

def load():
    if not os.path.exists(SETTINGS_FILE): return
    try:
        with open(SETTINGS_FILE,"r",encoding="utf-8") as f:
            update_from_dict(json.load(f))
    except Exception:
        pass

load()
