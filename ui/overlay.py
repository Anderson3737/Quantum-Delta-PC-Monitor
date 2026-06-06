"""
overlay.py - Frameless overlay with canvas-based rounded/bordered bar.

Right-click  -> Settings panel
Double-click -> Close
"""

import ctypes
import ctypes.wintypes as wintypes
import tkinter as tk
import tkinter.font as tkfont
import win32api, win32con, win32gui
from utils import config

_LOAD_KEYS  = {"cpu_load", "gpu_load", "ram_load"}
_TRANS_KEY  = "#010101"   # transparent cutout color (must not appear in text)

# ---------------------------------------------------------------------------
# WndProc patch - swallow WM_ACTIVATE(WA_INACTIVE) so Tkinter never hides
# the overrideredirect window when another window receives focus.
# ---------------------------------------------------------------------------
_WM_ACTIVATE  = 0x0006
_WA_INACTIVE  = 0
_GWL_WNDPROC  = -4
_GA_ROOT      = 2          # GetAncestor flag: ventana top-level real

_u32 = ctypes.windll.user32
_u32.SetWindowLongPtrW.restype  = ctypes.c_longlong
_u32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_longlong]
_u32.CallWindowProcW.restype    = ctypes.c_longlong
_u32.CallWindowProcW.argtypes   = [ctypes.c_longlong, wintypes.HWND,
                                    wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
_u32.ShowWindow.restype         = ctypes.c_bool
_u32.ShowWindow.argtypes        = [wintypes.HWND, ctypes.c_int]
_u32.GetAncestor.restype        = wintypes.HWND
_u32.GetAncestor.argtypes       = [wintypes.HWND, wintypes.UINT]

_WNDPROCTYPE = ctypes.WINFUNCTYPE(
    ctypes.c_longlong,
    wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM,
)

def _patch_wndproc(hwnd):
    """Returns the ctypes wrapper - caller must store it to prevent GC."""
    _orig = [None]

    def _proc(h, msg, wp, lp):
        # Tragar WM_ACTIVATE al perder foco -> evita que se esconda al hacer clic
        if msg == _WM_ACTIVATE and (wp & 0xFFFF) == _WA_INACTIVE:
            return 0
        return _u32.CallWindowProcW(_orig[0], h, msg, wp, lp)

    wrapped = _WNDPROCTYPE(_proc)
    _orig[0] = _u32.SetWindowLongPtrW(hwnd, _GWL_WNDPROC, wrapped)
    return wrapped


# ---------------------------------------------------------------------------
# Canvas drawing helpers
# ---------------------------------------------------------------------------
def _rounded_rect(canvas, x1, y1, x2, y2, r, fill="", outline="", width=1, tags=""):
    """Draw a filled and/or outlined rounded rectangle on a Canvas."""
    r = max(0, min(r, (x2-x1)//2, (y2-y1)//2))
    if r == 0:
        if fill:
            canvas.create_rectangle(x1,y1,x2,y2, fill=fill, outline=outline or fill,
                                    width=width if outline else 0, tags=tags)
        if outline and not fill:
            canvas.create_rectangle(x1,y1,x2,y2, fill="", outline=outline,
                                    width=width, tags=tags)
        return
    if fill:
        canvas.create_rectangle(x1+r, y1,   x2-r, y2,   fill=fill, outline="", tags=tags)
        canvas.create_rectangle(x1,   y1+r, x2,   y2-r, fill=fill, outline="", tags=tags)
        canvas.create_arc(x1,     y1,     x1+2*r, y1+2*r, start=90,  extent=90, fill=fill, outline="", style="pieslice", tags=tags)
        canvas.create_arc(x2-2*r, y1,     x2,     y1+2*r, start=0,   extent=90, fill=fill, outline="", style="pieslice", tags=tags)
        canvas.create_arc(x1,     y2-2*r, x1+2*r, y2,     start=180, extent=90, fill=fill, outline="", style="pieslice", tags=tags)
        canvas.create_arc(x2-2*r, y2-2*r, x2,     y2,     start=270, extent=90, fill=fill, outline="", style="pieslice", tags=tags)
    if outline:
        canvas.create_arc(x1,     y1,     x1+2*r, y1+2*r, start=90,  extent=90, outline=outline, width=width, style="arc", tags=tags)
        canvas.create_arc(x2-2*r, y1,     x2,     y1+2*r, start=0,   extent=90, outline=outline, width=width, style="arc", tags=tags)
        canvas.create_arc(x1,     y2-2*r, x1+2*r, y2,     start=180, extent=90, outline=outline, width=width, style="arc", tags=tags)
        canvas.create_arc(x2-2*r, y2-2*r, x2,     y2,     start=270, extent=90, outline=outline, width=width, style="arc", tags=tags)
        canvas.create_line(x1+r, y1,   x2-r, y1,   fill=outline, width=width, tags=tags)
        canvas.create_line(x2,   y1+r, x2,   y2-r, fill=outline, width=width, tags=tags)
        canvas.create_line(x1+r, y2,   x2-r, y2,   fill=outline, width=width, tags=tags)
        canvas.create_line(x1,   y1+r, x1,   y2-r, fill=outline, width=width, tags=tags)


def _shift_color(hex_color, delta):
    """Lighten (delta>0) or darken (delta<0) a hex color."""
    try:
        r = max(0, min(255, int(hex_color[1:3], 16) + delta))
        g = max(0, min(255, int(hex_color[3:5], 16) + delta))
        b = max(0, min(255, int(hex_color[5:7], 16) + delta))
        return "#%02x%02x%02x" % (r, g, b)
    except Exception:
        return hex_color


# ---------------------------------------------------------------------------
# Overlay
# ---------------------------------------------------------------------------
class Overlay:
    def __init__(self, provider):
        self.provider      = provider
        self._settings_win = None
        self._wndproc      = None   # must stay alive to prevent GC
        self._last_hwnd    = None   # track hwnd changes for re-patching
        self.tray          = None   # TrayIcon (se asigna desde main)
        self._visible      = True   # estado mostrar/ocultar
        self._drag_offset_x = 0
        self._drag_offset_y = 0

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", config.WINDOW_ALPHA)
        self.root.configure(bg=_TRANS_KEY)
        try:
            self.root.attributes("-transparentcolor", _TRANS_KEY)
        except Exception:
            pass

        self._canvas = tk.Canvas(self.root, bg=_TRANS_KEY,
                                 highlightthickness=0, bd=0)
        self._canvas.pack()

        self._build_labels()

        self.root.update_idletasks()
        self._resize_canvas()
        self._draw_bar()
        self._apply_window_styles()
        self._position_window()

        self._tick()
        self._keep_alive()

    # ---- Build labels ----------------------------------------------------
    def _build_labels(self):
        self._font = tkfont.Font(family=config.FONT_FAMILY,
                                 size=config.FONT_SIZE,
                                 weight=config.FONT_WEIGHT)

        self.bar      = tk.Frame(self._canvas, bg=config.WINDOW_BG)
        self._bar_win = self._canvas.create_window(
            config.PADDING_X, config.PADDING_Y, anchor="nw", window=self.bar)

        self.values        = {}
        self._group_labels = {}
        self._sep_labels   = []
        self._space_labels = []

        groups = [
            ("CPU", [("cpu_load", "%"), ("cpu_temp", "\u00b0C")]),
            ("GPU", [("gpu_load", "%"), ("gpu_temp", "\u00b0C")]),
            ("RAM", [("ram_load", "%")]),
        ]

        for gi, (gname, metrics) in enumerate(groups):
            if gi > 0:
                sep = self._lbl(self.bar, "  |  ", config.COLOR_LABEL)
                self._sep_labels.append(sep)

            color = getattr(config, f"COLOR_{gname}", config.COLOR_LABEL)
            glbl  = self._lbl(self.bar, gname + " ", color)
            self._group_labels[gname] = glbl

            for mi, (key, suffix) in enumerate(metrics):
                if mi > 0:
                    sp = self._lbl(self.bar, " ", config.COLOR_LABEL)
                    self._space_labels.append(sp)
                vlbl = self._lbl(self.bar, config.PLACEHOLDER + suffix,
                                 config.COLOR_UNAVAILABLE)
                self.values[key] = (vlbl, suffix)

        for w in self._all_widgets():
            w.bind("<Double-Button-1>", lambda e: self.close())
            w.bind("<Button-3>",        lambda e: self.open_settings())
            w.bind("<ButtonPress-1>",   self._drag_start)
            w.bind("<B1-Motion>",       self._drag_move)
            w.bind("<ButtonRelease-1>", self._drag_end)

    def _lbl(self, parent, text, fg):
        l = tk.Label(parent, text=text, font=self._font,
                     bg=config.WINDOW_BG, fg=fg)
        l.pack(side=tk.LEFT)
        return l

    def _all_widgets(self):
        w = [self.root, self._canvas, self.bar]
        w += list(self._group_labels.values())
        w += self._sep_labels + self._space_labels
        w += [l for l,_ in self.values.values()]
        return w

    # ---- Canvas sizing & drawing -----------------------------------------
    def _resize_canvas(self):
        self.root.update_idletasks()
        bw = self.bar.winfo_reqwidth()
        bh = self.bar.winfo_reqheight()
        w  = bw + 2 * config.PADDING_X
        h  = bh + 2 * config.PADDING_Y
        self._canvas.configure(width=w, height=h)
        self._canvas.coords(self._bar_win, config.PADDING_X, config.PADDING_Y)

    def _draw_bar(self):
        self._canvas.delete("bar")
        w = int(self._canvas["width"])
        h = int(self._canvas["height"])
        r = min(config.BAR_RADIUS, w // 2, h // 2)

        _rounded_rect(self._canvas, 0, 0, w, h, r,
                      fill=config.WINDOW_BG, tags="bar")

        if config.BAR_BORDER == "solid":
            _rounded_rect(self._canvas, 0, 0, w-1, h-1, r,
                          outline=config.BAR_BORDER_COLOR,
                          width=config.BAR_BORDER_WIDTH, tags="bar")
        elif config.BAR_BORDER == "3d":
            light = _shift_color(config.WINDOW_BG, 80)
            dark  = _shift_color(config.WINDOW_BG, -40)
            _rounded_rect(self._canvas, 0, 0, w-1, h-1, r,
                          outline=light, width=1, tags="bar")
            _rounded_rect(self._canvas, 1, 1, w, h, r,
                          outline=dark,  width=1, tags="bar")

        self._canvas.tag_raise(self._bar_win)

    # ---- Visibilidad (control desde el tray) -----------------------------
    def show_overlay(self):
        self._visible = True
        try:
            self.root.deiconify()
            self._apply_window_styles()
            self._position_window()
            self._reassert_topmost()
        except Exception:
            pass

    def hide_overlay(self):
        self._visible = False
        try:
            self.root.withdraw()
        except Exception:
            pass

    def toggle_visible(self):
        if self._visible:
            self.hide_overlay()
        else:
            self.show_overlay()

    # ---- Settings --------------------------------------------------------
    def open_settings(self):
        try:
            if self._settings_win and self._settings_win.win.winfo_exists():
                self._settings_win.win.lift()
                return
        except Exception:
            pass
        from ui.settings import SettingsWindow
        self._settings_win = SettingsWindow(self)

    def refresh_style(self):
        """Apply current config to the overlay live."""
        self._font.configure(family=config.FONT_FAMILY,
                             size=config.FONT_SIZE,
                             weight=config.FONT_WEIGHT)
        self.root.attributes("-alpha", config.WINDOW_ALPHA)
        self.bar.configure(bg=config.WINDOW_BG)

        for gname, lbl in self._group_labels.items():
            color = getattr(config, f"COLOR_{gname}", config.COLOR_LABEL)
            lbl.configure(bg=config.WINDOW_BG, fg=color, font=self._font)

        for lbl in self._sep_labels + self._space_labels:
            lbl.configure(bg=config.WINDOW_BG, fg=config.COLOR_LABEL, font=self._font)

        for lbl, _ in self.values.values():
            lbl.configure(bg=config.WINDOW_BG, font=self._font)

        self._resize_canvas()
        self._draw_bar()
        self._position_window()

    # ---- Window styles ---------------------------------------------------
    def _apply_window_styles(self):
        try:
            hwnd     = self._hwnd()
            ex_style = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            # NO forzar WS_EX_LAYERED: Tkinter ya lo aplica para el
            # transparentcolor. Forzarlo de nuevo rompe el render del texto.
            ex_style |= win32con.WS_EX_TOOLWINDOW | win32con.WS_EX_NOACTIVATE
            if config.CLICK_THROUGH:
                ex_style |= win32con.WS_EX_LAYERED | win32con.WS_EX_TRANSPARENT
            win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, ex_style)
            win32gui.SetWindowPos(hwnd, 0, 0, 0, 0, 0,
                win32con.SWP_NOMOVE | win32con.SWP_NOSIZE |
                win32con.SWP_NOZORDER | win32con.SWP_NOACTIVATE |
                win32con.SWP_FRAMECHANGED)
            # Parche del WndProc sobre la ventana top-level CORRECTA
            self._wndproc   = _patch_wndproc(hwnd)
            self._last_hwnd = hwnd
        except Exception:
            pass

    # ---- Drag to reposition ------------------------------------------------
    def _drag_start(self, event):
        self._drag_offset_x = event.x_root - self.root.winfo_x()
        self._drag_offset_y = event.y_root - self.root.winfo_y()

    def _drag_move(self, event):
        x = event.x_root - self._drag_offset_x
        y = event.y_root - self._drag_offset_y
        self.root.geometry("+%d+%d" % (x, y))

    def _drag_end(self, event):
        config.TASKBAR_ANCHOR = "free"
        config.OFFSET_X = self.root.winfo_x()
        config.OFFSET_Y = self.root.winfo_y()
        config.save()

    # ---- Positioning -----------------------------------------------------
    def _position_window(self):
        self.root.update_idletasks()
        w = int(self._canvas["width"])
        h = int(self._canvas["height"])

        anchor = config.TASKBAR_ANCHOR

        if anchor == "free":
            self.root.geometry("%dx%d+%d+%d" % (w, h, int(config.OFFSET_X), int(config.OFFSET_Y)))
            return

        try:
            screen_w    = win32api.GetSystemMetrics(win32con.SM_CXSCREEN)
            screen_h    = win32api.GetSystemMetrics(win32con.SM_CYSCREEN)
            info        = win32api.GetMonitorInfo(win32api.MonitorFromPoint((0,0)))
            work        = info["Work"]
            work_left   = work[0]
            work_top    = work[1]
            work_bottom = work[3]
            taskbar_h   = screen_h - work_bottom
        except Exception:
            screen_w    = self.root.winfo_screenwidth()
            screen_h    = self.root.winfo_screenheight()
            work_left   = 0
            work_top    = 0
            taskbar_h   = 48
            work_bottom = screen_h - taskbar_h

        if anchor.startswith("top-"):
            y = work_top + config.OFFSET_Y
            if anchor == "top-left":
                x = work_left + config.OFFSET_X
            elif anchor == "top-center":
                x = (screen_w - w) // 2
            else:
                x = screen_w - w - config.OFFSET_X
        else:
            if taskbar_h > 0:
                y = work_bottom + max(0, (taskbar_h - h) // 2) - config.OFFSET_Y
            else:
                y = screen_h - h - config.OFFSET_Y

            if anchor == "left":
                x = work_left + config.OFFSET_X
            elif anchor == "center":
                x = (screen_w - w) // 2
            else:
                x = screen_w - w - config.OFFSET_X

        self.root.geometry("%dx%d+%d+%d" % (w, h, int(x), int(y)))

    # ---- Keep alive loop -------------------------------------------------
    def _keep_alive(self):
        """100 ms loop: mantiene el overlay visible y topmost siempre."""
        try:
            if self._visible:   # no forzar visibilidad si esta oculto a proposito
                hwnd = self._hwnd()

                # Re-aplicar estilos y patch si el hwnd cambio (raro pero posible)
                if hwnd != self._last_hwnd:
                    self._apply_window_styles()

                # Forzar visibilidad sin robar foco
                _u32.ShowWindow(hwnd, 4)  # SW_SHOWNOACTIVATE

                # Forzar topmost
                win32gui.SetWindowPos(
                    hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0,
                    win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE
                )
        except Exception:
            pass
        self.root.after(100, self._keep_alive)

    def _reassert_topmost(self):
        try:
            win32gui.SetWindowPos(
                self._hwnd(), win32con.HWND_TOPMOST, 0, 0, 0, 0,
                win32con.SWP_NOMOVE | win32con.SWP_NOSIZE | win32con.SWP_NOACTIVATE
            )
        except Exception:
            pass

    def _hwnd(self):
        # Tkinter con overrideredirect devuelve la ventana hija de contenido.
        # GetAncestor(GA_ROOT) sube a la ventana top-level real, que es la que
        # recibe WM_ACTIVATE y la que hay que mantener topmost. Sin esto, el
        # parche y el topmost actuan sobre la ventana equivocada y el overlay
        # se esconde al hacer clic en otro sitio.
        child = self.root.winfo_id()
        root  = _u32.GetAncestor(child, _GA_ROOT)
        return int(root) if root else child

    # ---- Tick loop -------------------------------------------------------
    def _tick(self):
        try:
            metrics = self.provider()
        except Exception:
            metrics = {}
        self._refresh_values(metrics)
        if self._visible:
            self._reassert_topmost()
        self.root.after(config.UPDATE_INTERVAL_MS, self._tick)

    def _refresh_values(self, metrics):
        for key, (label, suffix) in self.values.items():
            value = metrics.get(key)
            if value is None:
                label.config(text=config.PLACEHOLDER + suffix,
                             fg=config.COLOR_UNAVAILABLE)
                continue
            color = (config.color_for_load(value) if key in _LOAD_KEYS
                     else config.color_for_temp(value))
            label.config(text="%d%s" % (round(value), suffix), fg=color)

    def run(self):
        self.root.mainloop()

    def close(self):
        try:
            if self.tray:
                self.tray.stop()
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass
