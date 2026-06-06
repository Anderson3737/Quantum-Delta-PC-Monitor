"""settings.py - Visual settings panel. Right-click the overlay bar to open."""

import tkinter as tk
from tkinter import colorchooser
from utils import config

_BG  = "#1f1f24"
_FG  = "#e0e0e0"
_BTN = "#515357"
_RED = "#c2a526"
_DIM = "#8a8a99"


class SettingsWindow:
    def __init__(self, overlay):
        self.overlay = overlay
        self.win = tk.Toplevel(overlay.root)
        self.win.title("PCPerfMonitor - Settings")
        self.win.configure(bg=_BG)
        self.win.resizable(False, False)
        self.win.attributes("-topmost", True)
        self.win.geometry("380x560")

        self._vars       = {}
        self._color_vars = {}
        self._color_btns = {}
        self._color_lbls = {}
        self._tab_btns   = {}
        self._tab_frames = {}

        self._init_vars()
        self._build_ui()

        self.win.update_idletasks()
        sw, sh = self.win.winfo_screenwidth(), self.win.winfo_screenheight()
        self.win.geometry("+%d+%d" % ((sw-380)//2, (sh-560)//2))

    def _init_vars(self):
        self._vars = {
            "WINDOW_ALPHA":       tk.DoubleVar(value=config.WINDOW_ALPHA),
            "TASKBAR_ANCHOR":     tk.StringVar(value=config.TASKBAR_ANCHOR),
            "OFFSET_X":           tk.IntVar(value=config.OFFSET_X),
            "OFFSET_Y":           tk.IntVar(value=config.OFFSET_Y),
            "FONT_FAMILY":        tk.StringVar(value=config.FONT_FAMILY),
            "FONT_SIZE":          tk.IntVar(value=config.FONT_SIZE),
            "FONT_BOLD":          tk.BooleanVar(value=config.FONT_WEIGHT == "bold"),
            "LOAD_WARN":          tk.IntVar(value=config.LOAD_WARN),
            "LOAD_CRIT":          tk.IntVar(value=config.LOAD_CRIT),
            "TEMP_WARN":          tk.IntVar(value=config.TEMP_WARN),
            "TEMP_CRIT":          tk.IntVar(value=config.TEMP_CRIT),
            "UPDATE_INTERVAL_MS": tk.IntVar(value=config.UPDATE_INTERVAL_MS),
            "BAR_RADIUS":         tk.IntVar(value=config.BAR_RADIUS),
            "BAR_BORDER":         tk.StringVar(value=config.BAR_BORDER),
            "BAR_BORDER_WIDTH":   tk.IntVar(value=config.BAR_BORDER_WIDTH),
        }
        self._color_vars = {
            "COLOR_NORMAL":      config.COLOR_NORMAL,
            "COLOR_WARNING":     config.COLOR_WARNING,
            "COLOR_CRITICAL":    config.COLOR_CRITICAL,
            "COLOR_LABEL":       config.COLOR_LABEL,
            "WINDOW_BG":         config.WINDOW_BG,
            "COLOR_CPU":         config.COLOR_CPU,
            "COLOR_GPU":         config.COLOR_GPU,
            "COLOR_RAM":         config.COLOR_RAM,
            "BAR_BORDER_COLOR":  config.BAR_BORDER_COLOR,
        }

    def _build_ui(self):
        tk.Label(self.win, text="Quantum Delta Performance Settings",
                 bg=_BG, fg=_RED, font=("Consolas", 12, "bold"),
                 anchor="center", justify="center").pack(pady=(10,6), fill="x")

        tab_bar = tk.Frame(self.win, bg=_BG)
        tab_bar.pack(pady=4)

        self._content = tk.Frame(self.win, bg=_BG)
        self._content.pack(fill="both", expand=True, padx=10, pady=2)

        tab_names = ["Colors", "Font", "Style", "Position", "Thresholds"]
        for name in tab_names:
            f = tk.Frame(self._content, bg=_BG)
            self._tab_frames[name] = f
            b = tk.Button(tab_bar, text=name, bg=_BTN, fg=_FG,
                          font=("Consolas", 9), relief="flat",
                          padx=8, pady=4, cursor="hand2",
                          activebackground=_RED, activeforeground=_FG,
                          command=lambda n=name: self._show_tab(n))
            b.pack(side="left", padx=2)
            self._tab_btns[name] = b

        self._fill_colors(self._tab_frames["Colors"])
        self._fill_font(self._tab_frames["Font"])
        self._fill_style(self._tab_frames["Style"])
        self._fill_position(self._tab_frames["Position"])
        self._fill_thresholds(self._tab_frames["Thresholds"])

        sep = tk.Frame(self.win, bg="#2a2a3e", height=1)
        sep.pack(fill="x", padx=10, pady=(4,0))

        btn_row = tk.Frame(self.win, bg=_BG)
        btn_row.pack(pady=8)
        kw = dict(bg=_BTN, fg=_FG, font=("Consolas", 9, "bold"),
                  relief="flat", padx=14, pady=5, cursor="hand2",
                  activebackground=_RED, activeforeground=_FG)
        tk.Button(btn_row, text="Apply",  command=self._apply,      **kw).pack(side="left", padx=5)
        tk.Button(btn_row, text="Save",   command=self._save,       **kw).pack(side="left", padx=5)
        tk.Button(btn_row, text="Cancel", command=self.win.destroy, **kw).pack(side="left", padx=5)

        self._show_tab("Colors")

    def _show_tab(self, name):
        for n, f in self._tab_frames.items():
            f.pack_forget()
            self._tab_btns[n].configure(bg=_BTN)
        self._tab_frames[name].pack(fill="both", expand=True)
        self._tab_btns[name].configure(bg=_RED)

    # ---- Colors tab ------------------------------------------------------
    def _fill_colors(self, p):
        self._lbl(p, "── Value colors ──────────────────")
        for txt, key in [
            ("Normal (low)",  "COLOR_NORMAL"),
            ("Warning",       "COLOR_WARNING"),
            ("Critical",      "COLOR_CRITICAL"),
        ]:
            self._color_row(p, txt, key)

        self._lbl(p, "── Label colors ──────────────────")
        for txt, key in [
            ("CPU label",  "COLOR_CPU"),
            ("GPU label",  "COLOR_GPU"),
            ("RAM label",  "COLOR_RAM"),
            ("Separators", "COLOR_LABEL"),
        ]:
            self._color_row(p, txt, key)

        self._lbl(p, "── Bar background ────────────────")
        self._color_row(p, "Background color", "WINDOW_BG")

    # ---- Font tab --------------------------------------------------------
    def _fill_font(self, p):
        self._lbl(p, "Font family")
        ff = tk.Frame(p, bg=_BG)
        ff.pack(padx=8, pady=3, fill="x")
        for f in ["Consolas","Courier New","Lucida Console","Cascadia Code","Arial"]:
            tk.Radiobutton(ff, text=f, variable=self._vars["FONT_FAMILY"], value=f,
                           bg=_BG, fg=_FG, selectcolor=_BTN,
                           activebackground=_BG, font=("Consolas",9)).pack(anchor="w")
        self._lbl(p, "Size")
        self._slider(p, "FONT_SIZE", 7, 20)
        tk.Checkbutton(p, text="Bold", variable=self._vars["FONT_BOLD"],
                       bg=_BG, fg=_FG, selectcolor=_BTN,
                       activebackground=_BG, font=("Consolas",9)).pack(padx=8, pady=4, anchor="w")

    # ---- Style tab -------------------------------------------------------
    def _fill_style(self, p):
        self._lbl(p, "Bar transparency  (0=invisible  1=opaque)")
        self._slider(p, "WINDOW_ALPHA", 0.1, 1.0, is_float=True)

        self._lbl(p, "Corner radius  (0=rectangular → 20=oval)")
        self._slider(p, "BAR_RADIUS", 0, 20)

        self._lbl(p, "Border style")
        bf = tk.Frame(p, bg=_BG)
        bf.pack(padx=8, pady=3, fill="x")
        for val, txt in [("none","None"), ("solid","Solid"), ("3d","3D raised")]:
            tk.Radiobutton(bf, text=txt, variable=self._vars["BAR_BORDER"], value=val,
                           bg=_BG, fg=_FG, selectcolor=_BTN,
                           activebackground=_BG, font=("Consolas",9)).pack(side="left", padx=8)

        self._lbl(p, "Border color  (used for Solid)")
        self._color_row(p, "Border color", "BAR_BORDER_COLOR")

        self._lbl(p, "Border width")
        self._slider(p, "BAR_BORDER_WIDTH", 1, 4)

    # ---- Position tab ----------------------------------------------------
    def _fill_position(self, p):
        self._lbl(p, "── Libre (arrastrar con mouse) ───")
        ff = tk.Frame(p, bg=_BG)
        ff.pack(padx=8, pady=3, fill="x")
        tk.Radiobutton(ff, text="free", variable=self._vars["TASKBAR_ANCHOR"], value="free",
                       bg=_BG, fg=_FG, selectcolor=_BTN,
                       activebackground=_BG, font=("Consolas",9)).pack(side="left", padx=5)

        self._lbl(p, "── Top of screen ─────────────────")
        tf = tk.Frame(p, bg=_BG)
        tf.pack(padx=8, pady=3, fill="x")
        for val in ["top-left", "top-center", "top-right"]:
            tk.Radiobutton(tf, text=val, variable=self._vars["TASKBAR_ANCHOR"], value=val,
                           bg=_BG, fg=_FG, selectcolor=_BTN,
                           activebackground=_BG, font=("Consolas",9)).pack(side="left", padx=5)

        self._lbl(p, "── Bottom (taskbar) ──────────────")
        bf = tk.Frame(p, bg=_BG)
        bf.pack(padx=8, pady=3, fill="x")
        for val in ["left", "center", "right"]:
            tk.Radiobutton(bf, text=val, variable=self._vars["TASKBAR_ANCHOR"], value=val,
                           bg=_BG, fg=_FG, selectcolor=_BTN,
                           activebackground=_BG, font=("Consolas",9)).pack(side="left", padx=8)

        self._lbl(p, "Offset X  (horizontal px)")
        self._slider(p, "OFFSET_X", 0, 600)
        self._lbl(p, "Offset Y  (px from edge)")
        self._slider(p, "OFFSET_Y", -150, 300)
        self._lbl(p, "Refresh interval (ms)")
        self._slider(p, "UPDATE_INTERVAL_MS", 250, 5000)

    # ---- Thresholds tab --------------------------------------------------
    def _fill_thresholds(self, p):
        self._lbl(p, "Load (%)  ->  warning (yellow)")
        self._slider(p, "LOAD_WARN", 10, 95)
        self._lbl(p, "Load (%)  ->  critical (red)")
        self._slider(p, "LOAD_CRIT", 10, 100)
        self._lbl(p, "Temperature (C)  ->  warning (yellow)")
        self._slider(p, "TEMP_WARN", 40, 100)
        self._lbl(p, "Temperature (C)  ->  critical (red)")
        self._slider(p, "TEMP_CRIT", 50, 110)

    # ---- UI helpers ------------------------------------------------------
    def _lbl(self, p, text):
        tk.Label(p, text=text, bg=_BG, fg=_DIM,
                 font=("Consolas",8)).pack(padx=8, pady=(8,0), anchor="w")

    def _slider(self, p, key, lo, hi, is_float=False):
        row = tk.Frame(p, bg=_BG)
        row.pack(padx=8, pady=2, fill="x")
        var = self._vars[key]
        tk.Scale(row, variable=var, from_=lo, to=hi,
                 orient="horizontal", resolution=0.05 if is_float else 1,
                 length=230, width=14,
                 bg="#4a4a72", fg=_FG,
                 troughcolor="#2a3a6e",
                 highlightthickness=1,
                 highlightcolor="#6868aa",
                 highlightbackground="#38385a",
                 sliderrelief="raised", sliderlength=18,
                 activebackground=_RED).pack(side="left")

        fmt = (lambda v: "%.2f" % v) if is_float else (lambda v: "%d" % int(v))
        entry_var = tk.StringVar(value=fmt(var.get()))
        entry = tk.Entry(row, textvariable=entry_var, width=5, bg="#2a2a3e", fg=_FG,
                         font=("Consolas", 9), relief="flat", insertbackground=_FG,
                         justify="center")
        entry.pack(side="left", padx=(6, 0))

        def _sync_entry(*_):
            if str(entry.focus_get()) != str(entry):
                entry_var.set(fmt(var.get()))

        def _apply_entry(event=None):
            try:
                raw = float(entry_var.get()) if is_float else int(entry_var.get())
                clamped = max(lo, min(hi, raw))
                var.set(round(clamped, 2) if is_float else int(clamped))
            except ValueError:
                entry_var.set(fmt(var.get()))

        var.trace_add("write", _sync_entry)
        entry.bind("<Return>", _apply_entry)
        entry.bind("<FocusOut>", _apply_entry)

    def _color_row(self, p, label_text, key):
        row = tk.Frame(p, bg=_BG)
        row.pack(padx=8, pady=3, fill="x")
        tk.Label(row, text=label_text, bg=_BG, fg=_FG,
                 font=("Consolas",9), width=16, anchor="w").pack(side="left")
        btn = tk.Button(row, bg=self._color_vars[key], width=3,
                        relief="flat", cursor="hand2",
                        activebackground=self._color_vars[key],
                        command=lambda k=key: self._pick(k))
        btn.pack(side="left", padx=6)
        lbl = tk.Label(row, text=self._color_vars[key],
                       bg=_BG, fg=_FG, font=("Consolas",9))
        lbl.pack(side="left")
        self._color_btns[key] = btn
        self._color_lbls[key] = lbl

    def _pick(self, key):
        r = colorchooser.askcolor(color=self._color_vars[key],
                                  title="Pick color", parent=self.win)
        if r and r[1]:
            c = r[1]
            self._color_vars[key] = c
            self._color_btns[key].configure(bg=c, activebackground=c)
            self._color_lbls[key].configure(text=c)

    # ---- Collect / Apply / Save ------------------------------------------
    def _collect(self):
        d = dict(self._color_vars)
        d["WINDOW_ALPHA"]       = round(self._vars["WINDOW_ALPHA"].get(), 2)
        anchor = self._vars["TASKBAR_ANCHOR"].get()
        d["TASKBAR_ANCHOR"] = anchor
        if anchor == "free":
            d["OFFSET_X"] = self.overlay.root.winfo_x()
            d["OFFSET_Y"] = self.overlay.root.winfo_y()
        else:
            d["OFFSET_X"] = int(self._vars["OFFSET_X"].get())
            d["OFFSET_Y"] = int(self._vars["OFFSET_Y"].get())
        d["FONT_FAMILY"]        = self._vars["FONT_FAMILY"].get()
        d["FONT_SIZE"]          = int(self._vars["FONT_SIZE"].get())
        d["FONT_WEIGHT"]        = "bold" if self._vars["FONT_BOLD"].get() else "normal"
        d["LOAD_WARN"]          = int(self._vars["LOAD_WARN"].get())
        d["LOAD_CRIT"]          = int(self._vars["LOAD_CRIT"].get())
        d["TEMP_WARN"]          = int(self._vars["TEMP_WARN"].get())
        d["TEMP_CRIT"]          = int(self._vars["TEMP_CRIT"].get())
        d["UPDATE_INTERVAL_MS"] = int(self._vars["UPDATE_INTERVAL_MS"].get())
        d["BAR_RADIUS"]         = int(self._vars["BAR_RADIUS"].get())
        d["BAR_BORDER"]         = self._vars["BAR_BORDER"].get()
        d["BAR_BORDER_WIDTH"]   = int(self._vars["BAR_BORDER_WIDTH"].get())
        return d

    def _apply(self):
        config.update_from_dict(self._collect())
        self.overlay.refresh_style()

    def _save(self):
        self._apply()
        config.save()
        self.win.title("PCPerfMonitor - Settings  [Saved]")
        self.win.after(800, self.win.destroy)
