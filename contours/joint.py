"""Топологічні зв'язки (стики) між суміжними сегментами та класифікація точок контуру."""

from dataclasses import dataclass
from enum import Enum


class SmoothnessMode(str, Enum):
    """Режим забезпечення гладкості 1-го порядку у вузлових точках."""

    G1 = "G1"  # Геометрична гладкість: колінеарність дотичних зі збереженням довжини плеча
    C1 = "C1"  # Параметрична гладкість: рівність перших похідних r1'(1) = r2'(0) з урахуванням ваг


class PointKind(str, Enum):
    """Класифікація точок криволінійного контуру відповідно до постановки ЛР №4."""

    KNOT_SMOOTH = "knot_smooth"      # Вузлова точка (забезпечується гладкість 1-го порядку)
    KNOT_BREAK = "knot_break"        # Точка зламу (лише C0, без обмеження гладкості)
    HANDLE = "handle"                # Реперна точка характеристичного багатокутника (B або C)
    FREE_ENDPOINT = "free_endpoint"  # Вільна кінцева вершина розімкненого підконтуру


POINT_KIND_LABELS = {
    PointKind.KNOT_SMOOTH: "Вузлова точка (гладка)",
    PointKind.KNOT_BREAK: "Точка зламу (C0)",
    PointKind.HANDLE: "Реперна точка (B/C)",
    PointKind.FREE_ENDPOINT: "Вільна кінцева точка",
}

SMOOTHNESS_LABELS = {
    SmoothnessMode.G1: "G¹ (колінеарність дотичних)",
    SmoothnessMode.C1: "C¹ (рівність похідних)",
}


def adjacent_handle_index(end_idx: int) -> int:
    """Повертає індекс крайньої реперної точки (B=1 або C=2), прилеглої до кінця сегмента."""
    if end_idx == 0:
        return 1
    if end_idx == 3:
        return 2
    raise ValueError(f"Очікується індекс кінцевої точки 0 або 3, отримано {end_idx}")


@dataclass
class ContourJoint:
    """Стикова точка між двома суміжними кубічними сегментами контуру."""

    seg_a: int
    end_a: int
    seg_b: int
    end_b: int
    smooth: bool = True

    @property
    def handle_a(self) -> int:
        return adjacent_handle_index(self.end_a)

    @property
    def handle_b(self) -> int:
        return adjacent_handle_index(self.end_b)

    def involves_endpoint(self, seg_idx: int, pt_idx: int) -> bool:
        return (seg_idx == self.seg_a and pt_idx == self.end_a) or (
            seg_idx == self.seg_b and pt_idx == self.end_b
        )

    def involves_handle(self, seg_idx: int, pt_idx: int) -> bool:
        return (seg_idx == self.seg_a and pt_idx == self.handle_a) or (
            seg_idx == self.seg_b and pt_idx == self.handle_b
        )

    def sides_for_handle(
        self, seg_idx: int, pt_idx: int
    ) -> tuple[tuple[int, int, int], tuple[int, int, int]] | None:
        if seg_idx == self.seg_a and pt_idx == self.handle_a:
            return (self.seg_a, self.end_a, self.handle_a), (self.seg_b, self.end_b, self.handle_b)
        if seg_idx == self.seg_b and pt_idx == self.handle_b:
            return (self.seg_b, self.end_b, self.handle_b), (self.seg_a, self.end_a, self.handle_a)
        return None

    def sides_for_segment(
        self, seg_idx: int
    ) -> tuple[tuple[int, int, int], tuple[int, int, int]] | None:
        if seg_idx == self.seg_a:
            return (self.seg_a, self.end_a, self.handle_a), (self.seg_b, self.end_b, self.handle_b)
        if seg_idx == self.seg_b:
            return (self.seg_b, self.end_b, self.handle_b), (self.seg_a, self.end_a, self.handle_a)
        return None

    def copy(self) -> "ContourJoint":
        return ContourJoint(self.seg_a, self.end_a, self.seg_b, self.end_b, self.smooth)
