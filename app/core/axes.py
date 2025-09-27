from .types import Range, GridSpec
from ..config import Config

class AxesLayout:
    def __init__(self, divisions: int = Config.GRID_DIVISIONS):
        self.div = divisions

    def make_grid(self, xr: Range, yr: Range) -> GridSpec:
        xs = [xr.min + i * (xr.max - xr.min) / self.div for i in range(self.div + 1)]
        ys = [yr.max - i * (yr.max - yr.min) / self.div for i in range(self.div + 1)]
        return GridSpec(x_ticks=xs, y_ticks=ys)