"""Криволінійний контур як композиція послідовних сегментів."""

import math

from contours.segment import EngineeringCubicSegment
from core.point import Point


class Contour:
    """Зберігає список сегментів контуру та виконує операції редагування й морфінгу."""

    def __init__(self, title: str, segments: list[EngineeringCubicSegment]):
        self.title = title
        self.segments = [seg.copy() for seg in segments]

    def copy(self) -> "Contour":
        return Contour(self.title, self.segments)

    def move_point(self, seg_idx: int, pt_idx: int, x: float, y: float, weld: bool = True):
        """
        Переміщує реперну точку (seg_idx, pt_idx) у (x, y).
        Якщо weld=True і рухається кінцева вершина A (0) або D (3),
        синхронно зміщуються суміжні кінцеві вершини інших сегментів,
        що зберігає неперервність C0 контуру.
        """
        target_pt = self.segments[seg_idx].points[pt_idx]
        old_x, old_y = target_pt.x, target_pt.y

        if weld and pt_idx in (0, 3):
            for seg in self.segments:
                for idx in (0, 3):
                    p = seg.points[idx]
                    if math.hypot(p.x - old_x, p.y - old_y) < 1e-4:
                        p.x, p.y = float(x), float(y)
        else:
            target_pt.x, target_pt.y = float(x), float(y)

    def set_weights(self, seg_idx: int, weights: list[float]):
        self.segments[seg_idx].weights = [float(w) for w in weights]

    def reset_all_weights(self, value: float = 1.0):
        for seg in self.segments:
            seg.weights = [value, value, value, value]

    def morphed(self, target: "Contour", alpha: float) -> "Contour":
        """Повертає проміжний контур між self (alpha=0) і target (alpha=1)."""
        segs = [
            s1.interpolate(s2, alpha)
            for s1, s2 in zip(self.segments, target.segments)
        ]
        return Contour(self.title, segs)
