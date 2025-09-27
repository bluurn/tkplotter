import tkinter as tk
import tkinter.ttk as ttk
from ..config import Config, Lang

class HotkeysPanel(tk.Frame):
    def __init__(self, master, collapsed=True):
        super().__init__(master)
        # header
        ttk.Separator(master, orient="horizontal").pack(fill="x", padx=8, pady=(0,4))
        hdr = tk.Frame(master)
        hdr.pack(fill="x", padx=8, pady=(0,4))
        self._collapsed = True
        self._toggle_btn = ttk.Button(hdr, text=Lang.HOTKEYS_HEADER_CLOSED, command=self.toggle, width=24)
        self._toggle_btn.pack(side='left')

        # container: canvas + scrollbar + inner
        self.container = tk.Frame(master)
        self.canvas = tk.Canvas(self.container, height=Config.HOTKEYS_MIN_HEIGHT, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.container, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas, style='HK.TFrame')
        self.inner_id = self.canvas.create_window((0,0), window=self.inner, anchor='nw')
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.inner.bind("<Configure>", lambda e: self._update_scroll())
        self.canvas.bind("<Configure>", lambda e: self._resize_inner())

        self._build()
        if not collapsed:
            self.toggle()

        # auto-resize with window
        master.bind("<Configure>", lambda e: self._on_root_resize())

    def _auto_height(self):
        try:
            h = int(max(Config.HOTKEYS_MIN_HEIGHT,
                        min(self.winfo_toplevel().winfo_height() * 0.28, Config.HOTKEYS_MAX_HEIGHT)))
        except Exception:
            h = Config.HOTKEYS_MIN_HEIGHT
        return h

    def _build(self):
        for w in self.inner.winfo_children():
            w.destroy()
        items = [
            ("[MW]",      Lang.HK_WHEEL),
            ("Shift+MW",  Lang.HK_SHIFT_WHEEL),
            ("[BOX]",     Lang.HK_BOX),
            ("Esc",       Lang.HK_ESC),
            ("RMB",       Lang.HK_RMB),
            ("MMB",       Lang.HK_MMB),
            ("Enter",     Lang.HK_ENTER),
            ("R",         Lang.HK_R),
        ]
        cols = 4
        for c in range(cols):
            self.inner.grid_columnconfigure(c, weight=1)
        for i, (ico, txt) in enumerate(items):
            r, c = divmod(i, cols)
            cell = ttk.Frame(self.inner, style='HK.TFrame')
            cell.grid(row=r, column=c, sticky="we", padx=6, pady=2)
            ttk.Label(cell, text=ico, style='Key.TLabel').pack(side="left")
            ttk.Label(cell, text=" " + txt, wraplength=220, justify="left").pack(side="left", padx=(6,0))

    def toggle(self):
        if self._collapsed:
            self.container.pack(fill='x', padx=8, pady=(0,8))
            self.canvas.configure(height=self._auto_height())
            self.canvas.pack(side='left', fill='both', expand=True)
            self.scrollbar.pack(side='right', fill='y')
            self._resize_inner(); self._update_scroll()
            self._toggle_btn.configure(text=Lang.HOTKEYS_HEADER_OPEN)
            self._collapsed = False
        else:
            try:
                self.canvas.pack_forget(); self.scrollbar.pack_forget(); self.container.pack_forget()
            except Exception:
                pass
            self._toggle_btn.configure(text=Lang.HOTKEYS_HEADER_CLOSED)
            self._collapsed = True

    def _update_scroll(self):
        try:
            self.canvas.configure(scrollregion=self.canvas.bbox(self.inner_id))
            needs = self.inner.winfo_reqheight() > self.canvas.winfo_height()
            if needs:
                self.scrollbar.pack(side='right', fill='y')
            else:
                self.scrollbar.pack_forget()
        except Exception:
            pass

    def _resize_inner(self):
        try:
            self.canvas.itemconfigure(self.inner_id, width=self.canvas.winfo_width())
        except Exception:
            pass

    def _on_root_resize(self):
        if not self._collapsed:
            try:
                self.canvas.configure(height=self._auto_height())
            except Exception:
                pass
            self._resize_inner(); self._update_scroll()
