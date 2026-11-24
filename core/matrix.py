"""
Матриця перетворень 3x3 та операції над точками (угода вектор-рядка: P' = P * M).

    [x', y', w] = [x, y, 1] * M
    x* = x' / w,   y* = y' / w
"""

import math

from core.point import Point


class Matrix3x3:
    def __init__(self, rows=None):
        self.rows = rows if rows is not None else [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]

    @staticmethod
    def identity() -> "Matrix3x3":
        """Одинична матриця."""
        return Matrix3x3()

    def multiply(self, other: "Matrix3x3") -> "Matrix3x3":
        """Композиція перетворень: спочатку self, потім other (P * self * other)."""
        a, b = self.rows, other.rows
        result = [[0.0, 0.0, 0.0] for _ in range(3)]
        for i in range(3):
            for j in range(3):
                result[i][j] = sum(a[i][k] * b[k][j] for k in range(3))
        return Matrix3x3(result)

    def transform_point(self, point: Point) -> Point:
        x, y, w = point.as_row_vector()
        m = self.rows
        xr = x * m[0][0] + y * m[1][0] + w * m[2][0]
        yr = x * m[0][1] + y * m[1][1] + w * m[2][1]
        wr = x * m[0][2] + y * m[1][2] + w * m[2][2]
        eps = 1e-10
        if abs(wr) < eps:
            wr = (1.0 if wr >= 0 else -1.0) * eps
        return Point(xr / wr, yr / wr)

    def transform_points(self, points):
        """Перетворення списку точок однією матрицею."""
        return [self.transform_point(p) for p in points]

    @staticmethod
    def translation(dx: float, dy: float) -> "Matrix3x3":
        """Матриця паралельного перенесення (зсуву) на вектор (dx, dy)."""
        return Matrix3x3([
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [dx,  dy,  1.0],
        ])

    @staticmethod
    def rotation(angle_deg: float) -> "Matrix3x3":
        """Матриця обертання навколо початку координат на кут angle_deg (проти год. стрілки)."""
        a = math.radians(angle_deg)
        c, s = math.cos(a), math.sin(a)
        return Matrix3x3([
            [c,  s, 0.0],
            [-s, c, 0.0],
            [0.0, 0.0, 1.0],
        ])

    @staticmethod
    def rotation_around_point(px: float, py: float, angle_deg: float) -> "Matrix3x3":
        """
        Обертання навколо довільної точки C(px, py):
        композиція T(-px, -py) * R(angle) * T(px, py).
        """
        to_origin = Matrix3x3.translation(-px, -py)
        rot = Matrix3x3.rotation(angle_deg)
        back = Matrix3x3.translation(px, py)
        return to_origin.multiply(rot).multiply(back)

    def inverse_euclidean(self) -> "Matrix3x3":
        """
        Точна зворотна матриця для евклідового перетворення (зсув + обертання).
        Потрібна для переведення координат курсора назад у локальну СК контуру.
        """
        m = self.rows
        r00, r01 = m[0][0], m[0][1]
        r10, r11 = m[1][0], m[1][1]
        tx, ty = m[2][0], m[2][1]
        # R^T = [[r00, r10], [r01, r11]]; -t * R^T
        itx = -(tx * r00 + ty * r01)
        ity = -(tx * r10 + ty * r11)
        return Matrix3x3([
            [r00, r10, 0.0],
            [r01, r11, 0.0],
            [itx, ity, 1.0],
        ])

    def __repr__(self):
        return "\n".join(" ".join(f"{v:8.3f}" for v in row) for row in self.rows)
