from dataclasses import dataclass
from typing import Optional


@dataclass
class Range:
    min: float
    max: float
    def span(self) -> float:
        return self.max - self.min


@dataclass
class ViewState:
    x: Range
    y: Optional[Range] # None => auto Y


@dataclass
class GridSpec:
    x_ticks: list
    y_ticks: list