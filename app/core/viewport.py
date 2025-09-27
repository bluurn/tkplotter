from .types import Range, ViewState
from ..config import Config

class Viewport:
    def __init__(self, x_range: Range, y_range: Range|None = None):
        self.state = ViewState(x=x_range, y=y_range)

    def set_box(self, x_min, x_max, y_min, y_max):
        self.state.x = Range(x_min, x_max)
        self.state.y = Range(y_min, y_max)

    def reset_y_auto(self):
        self.state.y = None

    def zoom_x(self, anchor_x: float, factor: float):
        x0, x1 = self.state.x.min, self.state.x.max
        span = max(Config.MIN_SPAN, x1 - x0)
        new_span = min(max(span * factor, Config.MIN_SPAN), Config.MAX_X_SPAN)
        # anchor_x в [0..1]
        cx = x0 + anchor_x * span
        new_min = cx - anchor_x * new_span
        new_max = new_min + new_span
        self.state.x = Range(new_min, new_max)

    def zoom_y(self, anchor_y: float, factor: float, y_range: Range):
        y0, y1 = y_range.min, y_range.max
        span = max(Config.MIN_SPAN, y1 - y0)
        new_span = min(max(span * factor, Config.MIN_SPAN), Config.MAX_Y_SPAN)
        cy = y0 + anchor_y * span
        new_min = cy - anchor_y * new_span
        new_max = new_min + new_span
        self.state.y = Range(new_min, new_max)

    def pan(self, dx_frac: float, dy_frac: float, y_range: Range, lock_x=False):
        # dx_frac, dy_frac — смещения в долях текущей области
        x0, x1 = self.state.x.min, self.state.x.max
        span_x = x1 - x0
        if not lock_x:
            self.state.x = Range(x0 + dx_frac * span_x, x1 + dx_frac * span_x)
        y0, y1 = y_range.min, y_range.max
        span_y = y1 - y0
        self.state.y = Range(y0 + dy_frac * span_y, y1 + dy_frac * span_y)