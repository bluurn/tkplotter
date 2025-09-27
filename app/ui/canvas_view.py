import tkinter as tk

class PlotCanvasView(tk.Canvas):
    def __init__(self, master, **kw):
        super().__init__(master, **kw)

    # Pen API
    def clear(self):
        self.delete("all")
    def rect(self, *a, **kw):
        self.create_rectangle(*a, **kw)
    def line(self, *a, **kw):
        self.create_line(*a, **kw)
    def text(self, *a, **kw):
        self.create_text(*a, **kw)

    def size(self):
        return self.winfo_width(), self.winfo_height()
