"""Текстова панель параметрів контуру та матриці перетворень (без tkinter)."""

from contours.segment import POINT_NAMES

SEP = "─" * 44


class ContourReport:
    def __init__(self, scene):
        self.scene = scene

    def text(self) -> str:
        s = self.scene
        seg = s.current_segment()
        lines = [
            "Варіант 5: Контур №26 (Качка)",
            "Метод 4: крива 3-го порядку (інж. вигляд)",
            "r(u) = Σ Bᵢ(u)·wᵢ·rᵢ / Σ Bᵢ(u)·wᵢ, u∈[0,1]",
            SEP,
            f"Сегмент: {seg.name}  ({s.selected_seg + 1}/{len(s.base_contour.segments)})",
            f"Вибрана точка: {POINT_NAMES[s.selected_pt]}",
        ]
        for idx, (name, pt, w) in enumerate(zip(POINT_NAMES, seg.points, seg.weights)):
            mark = "►" if idx == s.selected_pt else " "
            tp = s.apply(pt)
            lines.append(f"{mark} {name} = ({tp.x:6.2f}; {tp.y:6.2f})   w{name} = {w:.2f}")
        lines += [
            SEP,
            f"Морфінг → {s.target_name}: α = {s.morph_alpha:.2f}",
            SEP,
            "Матриця перетворення:",
            repr(s.local),
        ]
        return "\n".join(lines)
