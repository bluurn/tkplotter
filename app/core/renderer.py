from typing import Protocol
from ..config import Config
from .types import Range

class Pen(Protocol):
    def clear(self) -> None: ...
    def rect(self, x1,y1,x2,y2, outline, dash=None) -> None: ...
    def line(self, x1,y1,x2,y2, fill) -> None: ...
    def text(self, x,y, text, anchor, fill) -> None: ...

class PlotRenderer:
    def __init__(self, transformer, axes_layout):
        self.t = transformer
        self.axes = axes_layout

    def render(self, pen: Pen, expr_label: str, xr: Range, yr: Range, points, jump_threshold_ratio: float):
        # frame
        pen.rect(*self.t.frame_rect(), outline="#ddd")

        # grid & labels
        grid = self.axes.make_grid(xr, yr)
        ml, mr, mt, mb = self.t.margins
        iw, ih = self.t.inner_size()
        x1, y1, x2, y2 = self.t.frame_rect()
        # verticals + x labels
        for i, xv in enumerate(grid.x_ticks):
            x = x1 + i * iw / (self.axes.div)
            pen.line(x, y1, x, y2, fill="#eee")
            pen.text(x, y2 + Config.LABEL_OFFSET_X, text=f"{xv:.2g}", anchor="n", fill="#666")
        # horizontals + y labels
        for i, yv in enumerate(grid.y_ticks):
            y = y1 + i * ih / (self.axes.div)
            pen.line(x1, y, x2, y, fill="#eee")
            pen.text(x1 - Config.LABEL_PADDING, y, text=f"{yv:.2g}", anchor="e", fill="#666")

        # axes
        if yr.min < 0 < yr.max:
            xL, y0 = self.t.data_to_screen(xr.min, 0, xr, yr)
            xR, _  = self.t.data_to_screen(xr.max, 0, xr, yr)
            pen.line(xL, y0, xR, y0, fill="black")
        if xr.min < 0 < xr.max:
            x0, yB = self.t.data_to_screen(0, yr.min, xr, yr)
            _,  yT = self.t.data_to_screen(0, yr.max, xr, yr)
            pen.line(x0, yB, x0, yT, fill="black")

        # plot lines
        jump_threshold = jump_threshold_ratio * (yr.max - yr.min)
        last = None
        for x, y in points:
            if y is None:
                last = None
                continue
            sx, sy = self.t.data_to_screen(x, y, xr, yr)
            if last is not None:
                lx, ly, lyv = last
                if abs(y - lyv) <= jump_threshold:
                    pen.line(lx, ly, sx, sy, fill="blue")
            last = (sx, sy, y)

        # formula label
        x1, y1, x2, y2 = self.t.frame_rect()
        pen.text(x2, y1 - 6, text=expr_label, anchor="ne", fill="#333")