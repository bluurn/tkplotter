import math
from ..config import Config
from ..safemath import safe_eval

class PlotSampler:
    def __init__(self, max_points=Config.MAX_POINTS, zero_hole_ratio=Config.ZERO_HOLE_RATIO, hard_y_cap=Config.HARD_Y_CAP):
        self.max_points = max_points
        self.zero_hole_ratio = zero_hole_ratio
        self.hard_y_cap = hard_y_cap

    def sample(self, expr: str, x_min: float, x_max: float, step_hint: float):
        span_x = x_max - x_min
        step = max(step_hint, span_x / self.max_points)
        xs = []
        x = x_min
        count = 0
        zero_hole = min(self.zero_hole_ratio * span_x, 10 * step)
        while x <= x_max and count < self.max_points:
            try:
                if abs(x) < zero_hole:
                    y = None
                else:
                    y = safe_eval(expr, x)
                    if not (isinstance(y, (int, float)) and math.isfinite(y)):
                        y = None
                    elif abs(y) > self.hard_y_cap:
                        y = None
            except Exception:
                y = None
            xs.append((x, y))
            x += step
            count += 1
        return xs