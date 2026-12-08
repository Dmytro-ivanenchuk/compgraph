"""
Метод 9 (Варіант 5): Ізометричне проєкціювання на площину z = 0.

Умова ізометрії для аксонометричної матриці M(alpha, beta) = R_y(beta) * R_x(alpha) * P_{z=0}:
    f_x = f_y = f_z = sqrt(2/3) ≈ 0.8165
виконується при:
    beta  ∈ { -45°, +45°, -135°, +135° }
    alpha = ±arcsin(1 / sqrt(3)) ≈ ±35.2643897°
"""

import math

from core.matrix import Matrix4x4

ISO_ALPHA_DEG = math.degrees(math.asin(1.0 / math.sqrt(3.0)))  # 35.264389682754654°
ISO_NORMALIZED_SCALE = math.sqrt(1.5)                          # sqrt(3/2) ≈ 1.22474487

ISOMETRIC_OCTANTS: list[tuple[str, float, float]] = [
    ("Октант I (+X, +Y, +Z) [канонічна]",  ISO_ALPHA_DEG,  -45.0),
    ("Октант II (-X, +Y, +Z)",             ISO_ALPHA_DEG,   45.0),
    ("Октант III (-X, +Y, -Z)",            ISO_ALPHA_DEG,  135.0),
    ("Октант IV (+X, +Y, -Z)",             ISO_ALPHA_DEG, -135.0),
    ("Октант V (+X, -Y, +Z)",             -ISO_ALPHA_DEG,  -45.0),
    ("Октант VI (-X, -Y, +Z)",            -ISO_ALPHA_DEG,   45.0),
    ("Октант VII (-X, -Y, -Z)",           -ISO_ALPHA_DEG,  135.0),
    ("Октант VIII (+X, -Y, -Z)",          -ISO_ALPHA_DEG, -135.0),
]

VIEW_PRESETS: dict[str, tuple[float, float]] = {
    "Ізометрія": (ISO_ALPHA_DEG, -45.0),
    "Спереду (XY)": (0.0, 0.0),
    "Зверху (XZ)": (90.0, 0.0),
    "Збоку (ZY)": (0.0, -90.0),
}


class IsometricProjection:
    """Параметризована проєкція на площину z = 0 із базовим режимом ізометрії (Метод 9)."""

    def __init__(
        self,
        alpha_deg: float = ISO_ALPHA_DEG,
        beta_deg: float = -45.0,
        normalized: bool = False,
    ):
        self.alpha_deg = float(alpha_deg)
        self.beta_deg = float(beta_deg)
        self.normalized = bool(normalized)

    @property
    def scale_factor(self) -> float:
        return ISO_NORMALIZED_SCALE if self.normalized else 1.0

    def matrix(self) -> Matrix4x4:
        return Matrix4x4.axonometric_z0(self.alpha_deg, self.beta_deg, self.scale_factor)

    def foreshortening_factors(self) -> tuple[float, float, float]:
        """Обчислює коефіцієнти спотворення (f_x, f_y, f_z) уздовж осей X, Y, Z."""
        m = self.matrix().rows
        fx = math.hypot(m[0][0], m[0][1])
        fy = math.hypot(m[1][0], m[1][1])
        fz = math.hypot(m[2][0], m[2][1])
        return fx, fy, fz

    def is_isometric(self, tol: float = 1e-2) -> bool:
        """Перевіряє виконання умови ізометрії f_x = f_y = f_z > 0."""
        fx, fy, fz = self.foreshortening_factors()
        return abs(fx - fy) < tol and abs(fy - fz) < tol and fx > 0.1

    def set_octant(self, idx: int):
        if 0 <= idx < len(ISOMETRIC_OCTANTS):
            _, a, b = ISOMETRIC_OCTANTS[idx]
            self.alpha_deg = a
            self.beta_deg = b

    def set_angles(self, alpha_deg: float, beta_deg: float):
        self.alpha_deg = float(alpha_deg)
        self.beta_deg = float(beta_deg)

    def reset_isometric(self):
        self.alpha_deg = ISO_ALPHA_DEG
        self.beta_deg = -45.0
        self.normalized = False
