"""Текстова панель параметрів контуру, діагностики гладкості та матриці перетворень."""

import math

from contours.joint import POINT_KIND_LABELS, SMOOTHNESS_LABELS
from contours.segment import POINT_NAMES

SEP = "─" * 44


class ContourReport:
    def __init__(self, scene):
        self.scene = scene

    def text(self) -> str:
        s = self.scene
        contour = s.active_contour()
        seg = s.current_segment()
        kind = contour.point_kind(s.selected_seg, s.selected_pt)

        lines = [
            "ЛР №4 — Варіант 5: Контур №26 (Качка)",
            "Метод 4: раціональна крива 3-го порядку",
            f"Режим гладкості: {SMOOTHNESS_LABELS[s.smoothness_mode]}",
            SEP,
            f"Сегмент: {seg.name} ({s.selected_seg + 1}/{len(contour.segments)})",
            f"Точка {POINT_NAMES[s.selected_pt]}: {POINT_KIND_LABELS[kind]}",
        ]
        for idx, (name, pt, w) in enumerate(zip(POINT_NAMES, seg.points, seg.weights)):
            mark = "►" if idx == s.selected_pt else " "
            tp = s.apply(pt)
            lines.append(f"{mark} {name} = ({tp.x:6.2f}; {tp.y:6.2f})   w{name} = {w:.2f}")

        j_idx = s.active_joint_index()
        if j_idx is not None:
            j = contour.joints[j_idx]
            t_in, t_out, angle_deg = contour.joint_tangent_diagnostics(j_idx)
            status = "ВУЗЛОВА (гладка)" if j.smooth else "ТОЧКА ЗЛАМУ"
            lines += [
                SEP,
                f"Стик #{j_idx + 1}: С{j.seg_a + 1}({POINT_NAMES[j.end_a]}) ↔ "
                f"С{j.seg_b + 1}({POINT_NAMES[j.end_b]}) [{status}]",
                f"  r₁' = ({t_in[0]:6.2f}; {t_in[1]:6.2f}), |r₁'|={math.hypot(*t_in):.2f}",
                f"  r₂' = ({t_out[0]:6.2f}; {t_out[1]:6.2f}), |r₂'|={math.hypot(*t_out):.2f}",
                f"  Кут між дотичними Δθ = {angle_deg:.2f}°",
            ]

        lines += [
            SEP,
            f"Морфінг → {s.target_name}: α = {s.morph_alpha:.2f}",
            SEP,
            "Матриця перетворення:",
            repr(s.local),
        ]
        return "\n".join(lines)
