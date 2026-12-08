"""
Сегмент криволінійного контуру.

Варіант 5 (Метод 4): крива третього порядку в інженерному вигляді (раціональна крива Безьє):

    r(u) = [rA*wA*(1-u)^3 + 3*rB*wB*u*(1-u)^2 + 3*rC*wC*u^2*(1-u) + rD*wD*u^3] /
           [   wA*(1-u)^3 + 3*wB*u*(1-u)^2    + 3*wC*u^2*(1-u)    + wD*u^3   ],   0 <= u <= 1
"""

from abc import ABC, abstractmethod

from core.point import Point

POINT_NAMES = ("A", "B", "C", "D")
WEIGHT_RANGE = (0.1, 10.0)


class ContourSegment(ABC):
    """Абстрактний базовий клас сегмента криволінійного контуру."""

    def __init__(self, name: str, points: list[Point], weights: list[float]):
        self.name = name
        self.points = [p.copy() for p in points]
        self.weights = [float(w) for w in weights]

    @abstractmethod
    def evaluate(self, u: float) -> Point:
        """Обчислює точку кривої при значенні параметра u in [0, 1]."""

    def sample(self, steps: int = 36) -> list[Point]:
        """Дискретизує сегмент на steps відрізків для побудови ламаної."""
        return [self.evaluate(i / steps) for i in range(steps + 1)]

    def copy(self) -> "ContourSegment":
        return type(self)(self.name, self.points, self.weights)


class EngineeringCubicSegment(ContourSegment):
    """
    Крива третього порядку в інженерному вигляді:
    4 реперні точки A, B, C, D характеристичної ламаної та 4 ваги wA, wB, wC, wD.
    """

    def __init__(self, name: str, points: list[Point], weights: list[float] | None = None):
        if len(points) != 4:
            raise ValueError("Сегмент 3-го порядку потребує рівно 4 реперні точки (A, B, C, D)")
        w = [1.0, 1.0, 1.0, 1.0] if weights is None else list(weights)
        if len(w) != 4:
            raise ValueError("Сегмент 3-го порядку потребує рівно 4 ваги (wA, wB, wC, wD)")
        super().__init__(name, points, w)

    def evaluate(self, u: float) -> Point:
        """Обчислення r(u) за раціональною формулою. Складність: O(1)."""
        om = 1.0 - u
        b0 = (om ** 3) * self.weights[0]
        b1 = 3.0 * u * (om ** 2) * self.weights[1]
        b2 = 3.0 * (u ** 2) * om * self.weights[2]
        b3 = (u ** 3) * self.weights[3]
        denom = b0 + b1 + b2 + b3
        if abs(denom) < 1e-12:
            return self.points[0].copy()

        p0, p1, p2, p3 = self.points
        x = (b0 * p0.x + b1 * p1.x + b2 * p2.x + b3 * p3.x) / denom
        y = (b0 * p0.y + b1 * p1.y + b2 * p2.y + b3 * p3.y) / denom
        return Point(x, y)

    def endpoint_derivative(self, end_idx: int) -> tuple[float, float]:
        """Обчислює точну першу похідну раціональної кубічної кривої Безьє на кінцях."""
        if end_idx == 0:
            scale = 3.0 * self.weights[1] / max(self.weights[0], 1e-12)
            p0, p1 = self.points[0], self.points[1]
            return scale * (p1.x - p0.x), scale * (p1.y - p0.y)
        if end_idx == 3:
            scale = 3.0 * self.weights[2] / max(self.weights[3], 1e-12)
            p2, p3 = self.points[2], self.points[3]
            return scale * (p3.x - p2.x), scale * (p3.y - p2.y)
        raise ValueError(f"end_idx має дорівнювати 0 або 3, отримано {end_idx}")

    def interpolate(self, target: "EngineeringCubicSegment", alpha: float) -> "EngineeringCubicSegment":
        """Лінійна інтерполяція реперних точок та ваг до цільового сегмента (морфінг)."""
        k = 1.0 - alpha
        pts = [
            Point(k * a.x + alpha * b.x, k * a.y + alpha * b.y)
            for a, b in zip(self.points, target.points)
        ]
        ws = [k * wa + alpha * wb for wa, wb in zip(self.weights, target.weights)]
        return EngineeringCubicSegment(self.name, pts, ws)
