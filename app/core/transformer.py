from ..config import Config
from .types import Range

class Transformer:
    def __init__(self, margins, get_size):
        self.margins = margins
        self._get_size = get_size  # callable -> (w,h)

    def inner_size(self):
        w, h = self._get_size()
        ml, mr, mt, mb = self.margins
        return max(1, w - ml - mr), max(1, h - mt - mb)

    def data_to_screen(self, x, y, xr: Range, yr: Range):
        w, h = self._get_size()
        ml, mr, mt, mb = self.margins
        iw, ih = self.inner_size()
        sx = ml + (x - xr.min) / (xr.max - xr.min) * iw
        sy = h - mb - (y - yr.min) / (yr.max - yr.min) * ih
        return sx, sy

    def screen_to_data(self, px, py, xr: Range, yr: Range):
        w, h = self._get_size()
        ml, mr, mt, mb = self.margins
        iw, ih = self.inner_size()
        px = min(max(px, ml), w - mr)
        py = min(max(py, mt), h - mb)
        x = xr.min + (px - ml) / iw * (xr.max - xr.min)
        y = yr.max - (py - mt) / ih * (yr.max - yr.min)
        return x, y

    def frame_rect(self):
        w, h = self._get_size()
        ml, mr, mt, mb = self.margins
        return (ml, mt, w - mr, h - mb)