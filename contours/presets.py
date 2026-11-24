"""
Індивідуальний контур (Варіант 5 -> Контур №26: Качка)
та цільові фігури для анімації морфінгу з однаковою кількістю сегментів.
"""

import math

from contours.contour import Contour
from contours.segment import EngineeringCubicSegment
from core.point import Point


def _seg(name: str, coords, weights=None) -> EngineeringCubicSegment:
    return EngineeringCubicSegment(name, [Point(x, y) for x, y in coords], weights)


def make_duck_contour() -> Contour:
    """
    Контур №26 (таблиця 1.2 методички): голова та шия качки.
    Побудовано з 11 кубічних сегментів в інженерному вигляді (метод 4).
    """
    segments = [
        _seg("1. Спина (ліво)",
             [(-4.60, -1.65), (-3.80, -1.55), (-2.90, -1.75), (-2.30, -2.55)],
             [1.0, 1.0, 1.0, 1.0]),
        _seg("2. Потилиця",
             [(-3.25, -1.65), (-3.40, -0.25), (-3.25, 1.35), (-2.15, 2.50)],
             [1.0, 1.1, 1.1, 1.0]),
        _seg("3. Голова (верх)",
             [(-2.15, 2.50), (-1.10, 3.45), (0.35, 3.25), (1.25, 1.85)],
             [1.0, 1.2, 1.15, 1.0]),
        _seg("4. Дзьоб (верх)",
             [(1.25, 1.85), (1.75, 1.05), (2.95, 0.70), (4.25, 0.35)],
             [1.0, 1.1, 1.1, 1.0]),
        _seg("5. Кінчик дзьоба",
             [(4.25, 0.35), (4.70, 0.22), (4.55, -0.20), (3.75, -0.22)],
             [1.0, 1.4, 1.4, 1.0]),
        _seg("6. Дзьоб (низ)",
             [(3.75, -0.22), (2.75, -0.22), (1.75, 0.20), (0.55, 0.05)],
             [1.0, 1.0, 1.0, 1.0]),
        _seg("7. Шия (спереду)",
             [(0.55, 0.05), (1.05, -0.85), (1.75, -2.05), (2.15, -3.55)],
             [1.0, 1.0, 1.1, 1.0]),
        _seg("8. Лінія щоки",
             [(-2.35, 1.30), (-1.70, 1.85), (-0.85, 1.98), (-0.25, 1.78)],
             [1.0, 1.1, 1.1, 1.0]),
        _seg("9. Око (верх)",
             [(-0.25, 1.78), (0.15, 2.02), (0.55, 1.72), (1.25, 1.35)],
             [1.0, 1.2, 1.1, 1.0]),
        _seg("10. Око (низ)",
             [(-0.25, 1.78), (-0.05, 1.56), (0.30, 1.58), (0.45, 1.72)],
             [1.0, 1.1, 1.1, 1.0]),
        _seg("11. Основа дзьоба",
             [(1.25, 1.85), (1.05, 1.25), (0.85, 0.65), (0.55, 0.05)],
             [1.0, 1.0, 1.0, 1.0]),
    ]
    return Contour("Контур №26 — Качка", segments)


def _polygon_contour(title: str, vertices: list[tuple[float, float]], n_segments: int) -> Contour:
    """Розбиває замкнений многокутник на n_segments прямолінійних кубічних сегментів."""
    # Обчислюємо кумулятивні довжини сторін
    edges = []
    total = 0.0
    for i in range(len(vertices)):
        p1 = vertices[i]
        p2 = vertices[(i + 1) % len(vertices)]
        d = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        edges.append((p1, p2, d))
        total += d

    def point_at(s: float) -> tuple[float, float]:
        rem = s % total
        for p1, p2, d in edges:
            if rem <= d or d == 0:
                t = rem / d if d > 0 else 0.0
                return p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t
            rem -= d
        return vertices[0]

    segs = []
    for i in range(n_segments):
        s0 = total * i / n_segments
        s1 = total * (i + 1) / n_segments
        p0 = point_at(s0)
        p3 = point_at(s1)
        p1 = (p0[0] + (p3[0] - p0[0]) / 3.0, p0[1] + (p3[1] - p0[1]) / 3.0)
        p2 = (p0[0] + 2.0 * (p3[0] - p0[0]) / 3.0, p0[1] + 2.0 * (p3[1] - p0[1]) / 3.0)
        segs.append(_seg(f"Сегмент {i + 1}", [p0, p1, p2, p3]))
    return Contour(title, segs)


def make_triangle_target(n_segments: int) -> Contour:
    """Рівнобедрений трикутник (як на Рис. 1.7 методички)."""
    verts = [(0.0, 3.6), (4.2, -2.8), (-4.2, -2.8)]
    return _polygon_contour("Трикутник", verts, n_segments)


def make_circle_target(n_segments: int, radius: float = 3.2) -> Contour:
    """Коло, апроксимоване n_segments кубічними дугами."""
    segs = []
    dtheta = 2.0 * math.pi / n_segments
    k = (4.0 / 3.0) * math.tan(dtheta / 4.0)
    for i in range(n_segments):
        a0 = math.pi / 2.0 - i * dtheta
        a1 = a0 - dtheta
        c0, s0 = math.cos(a0), math.sin(a0)
        c1, s1 = math.cos(a1), math.sin(a1)
        p0 = (radius * c0, radius * s0)
        p3 = (radius * c1, radius * s1)
        # Дотична у напрямку зменшення кута: (sin a, -cos a)
        p1 = (p0[0] + k * radius * s0, p0[1] - k * radius * c0)
        p2 = (p3[0] - k * radius * s1, p3[1] + k * radius * c1)
        segs.append(_seg(f"Дуга {i + 1}", [p0, p1, p2, p3]))
    return Contour("Коло", segs)


def make_star_target(n_segments: int) -> Contour:
    """П'ятипроменева зірка."""
    verts = []
    for i in range(10):
        ang = math.pi / 2.0 - i * math.pi / 5.0
        r = 3.8 if i % 2 == 0 else 1.6
        verts.append((r * math.cos(ang), r * math.sin(ang)))
    return _polygon_contour("Зірка", verts, n_segments)


TARGET_FACTORIES = {
    "Трикутник": make_triangle_target,
    "Коло": make_circle_target,
    "Зірка": make_star_target,
}
