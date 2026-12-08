import math

from contours.contour import Contour
from contours.joint import SmoothnessMode
from contours.segment import EngineeringCubicSegment
from core.point import Point


def _seg(name: str, coords, weights=None) -> EngineeringCubicSegment:
    return EngineeringCubicSegment(name, [Point(x, y) for x, y in coords], weights)


def _line_seg(name: str, p0: tuple[float, float], p3: tuple[float, float]) -> EngineeringCubicSegment:
    p1 = (p0[0] + (p3[0] - p0[0]) / 3.0, p0[1] + (p3[1] - p0[1]) / 3.0)
    p2 = (p0[0] + 2.0 * (p3[0] - p0[0]) / 3.0, p0[1] + 2.0 * (p3[1] - p0[1]) / 3.0)
    return _seg(name, [p0, p1, p2, p3])


def _corner_seg(
    name: str, p0: tuple[float, float], corner: tuple[float, float], p3: tuple[float, float], w_corner: float = 10.0
) -> EngineeringCubicSegment:
    return _seg(name, [p0, corner, corner, p3], [1.0, w_corner, w_corner, 1.0])


def make_duck_contour() -> Contour:
    segments = [
        _seg("1. Спина (ліво)",
             [(-4.60, -1.65), (-3.80, -1.55), (-2.90, -1.75), (-2.30, -2.55)],
             [1.0, 1.0, 1.0, 1.0]),
        _seg("2. Потилиця і тім'я голови",
             [(-3.25, -1.65), (-3.75, 2.55), (-0.45, 4.15), (1.20, 1.95)],
             [1.0, 1.15, 1.25, 1.0]),
        _seg("3. Верхній край дзьоба",
             [(1.20, 1.95), (1.85, 0.95), (3.10, 0.72), (4.35, 0.35)],
             [1.0, 1.20, 1.10, 1.0]),
        _seg("4. Кінчик і низ дзьоба",
             [(4.35, 0.35), (5.05, -0.32), (2.20, -0.25), (0.55, 0.05)],
             [1.0, 1.65, 1.15, 1.0]),
        _seg("5. Шия (спереду)",
             [(0.55, 0.05), (1.05, -0.85), (1.75, -2.05), (2.15, -3.55)],
             [1.0, 1.0, 1.10, 1.0]),
        _seg("6. Щока, брова і перенісся",
             [(-2.35, 1.30), (-1.15, 2.30), (0.15, 1.85), (1.22, 1.35)],
             [1.0, 1.15, 1.10, 1.0]),
        _seg("7. Нижня повіка",
             [(-0.25, 1.78), (-0.05, 1.54), (0.30, 1.56), (0.48, 1.74)],
             [1.0, 1.10, 1.10, 1.0]),
    ]
    smooth_overrides = {
        (1, 2): True,   # Вузлова точка (гладкий перехід лоба в дзьоб)
        (2, 3): False,  # Точка зламу (гострий кінчик дзьоба)
        (3, 4): False,  # Точка зламу (злам під дзьобом)
    }
    return Contour(
        "Контур №26 — Качка",
        segments,
        default_smooth=False,
        smooth_overrides=smooth_overrides,
        enforce_initial=True,
        initial_mode=SmoothnessMode.G1,
    )


def _polygon_contour(title: str, vertices: list[tuple[float, float]], n_segments: int) -> Contour:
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
        segs.append(_line_seg(f"Сегмент {i + 1}", point_at(s0), point_at(s1)))
    return Contour(title, segs, default_smooth=False)


def make_triangle_target(n_segments: int) -> Contour:
    verts = [(0.0, 3.6), (4.2, -2.8), (-4.2, -2.8)]
    return _polygon_contour("Трикутник", verts, n_segments)


def make_circle_target(n_segments: int, radius: float = 3.2) -> Contour:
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
        p1 = (p0[0] + k * radius * s0, p0[1] - k * radius * c0)
        p2 = (p3[0] - k * radius * s1, p3[1] + k * radius * c1)
        segs.append(_seg(f"Дуга {i + 1}", [p0, p1, p2, p3]))
    return Contour("Коло", segs, default_smooth=True)


def make_star_target(n_segments: int) -> Contour:
    r_out, r_in = 3.8, 1.5
    tips, valleys = [], []
    for i in range(5):
        a_tip = math.pi / 2.0 - i * 2.0 * math.pi / 5.0
        a_val = a_tip - math.pi / 5.0
        tips.append((r_out * math.cos(a_tip), r_out * math.sin(a_tip)))
        valleys.append((r_in * math.cos(a_val), r_in * math.sin(a_val)))

    segs = [
        _line_seg("Промінь 1 (ліво)", valleys[4], tips[0]),
        _line_seg("Промінь 1 (право)", tips[0], valleys[0]),
        _line_seg("Промінь 2 (верх)", valleys[0], tips[1]),
        _corner_seg("Западина 2–3", tips[1], valleys[1], tips[2]),
        _corner_seg("Западина 3–4", tips[2], valleys[2], tips[3]),
        _corner_seg("Западина 4–5", tips[3], valleys[3], tips[4]),
        _line_seg("Промінь 5 (верх)", tips[4], valleys[4]),
    ]
    if n_segments == len(segs):
        return Contour("Зірка", segs, default_smooth=False)
    verts = [pt for pair in zip(tips, valleys) for pt in pair]
    return _polygon_contour("Зірка", verts, n_segments)


TARGET_FACTORIES = {
    "Трикутник": make_triangle_target,
    "Коло": make_circle_target,
    "Зірка": make_star_target,
}
