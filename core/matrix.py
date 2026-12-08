"""
Матриця 4x4 для 3D-перетворень та аксонометричного проєкціювання (угода вектор-рядка: P' = P * M).

    [x', y', z', w] = [x, y, z, 1] * M
    (x*, y*, z*) = (x'/w, y'/w, z'/w)
"""

import math

from core.point import Point2D, Point3D


class Matrix4x4:
    def __init__(self, rows: list[list[float]] | None = None):
        if rows is None:
            self.rows = [
                [1.0, 0.0, 0.0, 0.0],
                [0.0, 1.0, 0.0, 0.0],
                [0.0, 0.0, 1.0, 0.0],
                [0.0, 0.0, 0.0, 1.0],
            ]
        else:
            self.rows = [[float(v) for v in row] for row in rows]

    @staticmethod
    def identity() -> "Matrix4x4":
        return Matrix4x4()

    def copy(self) -> "Matrix4x4":
        return Matrix4x4([row[:] for row in self.rows])

    def multiply(self, other: "Matrix4x4") -> "Matrix4x4":
        """Композиція перетворень: спочатку self, потім other (P * self * other). Складність: O(1)."""
        a, b = self.rows, other.rows
        res = [[0.0] * 4 for _ in range(4)]
        for i in range(4):
            for j in range(4):
                res[i][j] = (
                    a[i][0] * b[0][j]
                    + a[i][1] * b[1][j]
                    + a[i][2] * b[2][j]
                    + a[i][3] * b[3][j]
                )
        return Matrix4x4(res)

    def transform_point(self, p: Point3D) -> Point3D:
        """Множення вектора-рядка [x, y, z, 1] на матрицю 4x4."""
        x, y, z, w = p.as_row_vector()
        m = self.rows
        xr = x * m[0][0] + y * m[1][0] + z * m[2][0] + w * m[3][0]
        yr = x * m[0][1] + y * m[1][1] + z * m[2][1] + w * m[3][1]
        zr = x * m[0][2] + y * m[1][2] + z * m[2][2] + w * m[3][2]
        wr = x * m[0][3] + y * m[1][3] + z * m[2][3] + w * m[3][3]
        if abs(wr) < 1e-10:
            wr = 1e-10 if wr >= 0 else -1e-10
        return Point3D(xr / wr, yr / wr, zr / wr)

    def project_to_2d(self, p: Point3D) -> Point2D:
        """Перетворює 3D-точку та повертає її (x', y') на площині проєкції z = 0."""
        q = self.transform_point(p)
        return Point2D(q.x, q.y)

    @staticmethod
    def translation(dx: float, dy: float, dz: float) -> "Matrix4x4":
        return Matrix4x4([
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [dx,  dy,  dz,  1.0],
        ])

    @staticmethod
    def scale(sx: float, sy: float, sz: float) -> "Matrix4x4":
        return Matrix4x4([
            [sx,  0.0, 0.0, 0.0],
            [0.0, sy,  0.0, 0.0],
            [0.0, 0.0, sz,  0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def rotation_x(angle_deg: float) -> "Matrix4x4":
        """Обертання навколо осі Ox на кут angle_deg (угода вектор-рядка)."""
        a = math.radians(angle_deg)
        c, s = math.cos(a), math.sin(a)
        return Matrix4x4([
            [1.0, 0.0, 0.0, 0.0],
            [0.0, c,   s,   0.0],
            [0.0, -s,  c,   0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def rotation_y(angle_deg: float) -> "Matrix4x4":
        """Обертання навколо осі Oy на кут angle_deg (угода вектор-рядка)."""
        a = math.radians(angle_deg)
        c, s = math.cos(a), math.sin(a)
        return Matrix4x4([
            [c,   0.0, -s,  0.0],
            [0.0, 1.0, 0.0, 0.0],
            [s,   0.0, c,   0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def rotation_z(angle_deg: float) -> "Matrix4x4":
        """Обертання навколо осі Oz на кут angle_deg (угода вектор-рядка)."""
        a = math.radians(angle_deg)
        c, s = math.cos(a), math.sin(a)
        return Matrix4x4([
            [c,   s,   0.0, 0.0],
            [-s,  c,   0.0, 0.0],
            [0.0, 0.0, 1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def rotation_xyz(rx_deg: float, ry_deg: float, rz_deg: float) -> "Matrix4x4":
        """Композиція обертань R_x(rx) * R_y(ry) * R_z(rz)."""
        return (
            Matrix4x4.rotation_x(rx_deg)
            .multiply(Matrix4x4.rotation_y(ry_deg))
            .multiply(Matrix4x4.rotation_z(rz_deg))
        )

    @staticmethod
    def ortho_z0() -> "Matrix4x4":
        """Ортографічне проєкціювання на площину z = 0."""
        return Matrix4x4([
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ])

    @staticmethod
    def axonometric_z0(alpha_deg: float, beta_deg: float, scale_factor: float = 1.0) -> "Matrix4x4":
        """
        Матриця аксонометричного (зокрема ізометричного) проєкціювання на площину z = 0:
            M = R_y(beta) * R_x(alpha) * P_{z=0} * S(scale_factor)

        Parameters
        ----------
        alpha_deg : float
            Кут обертання навколо осі Ox (для ізометрії: +-35.2643897°).
        beta_deg : float
            Кут обертання навколо осі Oy (для ізометрії: +-45° або +-135°).
        scale_factor : float
            Коефіцієнт масштабування проєкції (1.0 — стандартна ізометрія f = sqrt(2/3);
            sqrt(3/2) — приведена ізометрія f = 1.0).
        """
        a = math.radians(alpha_deg)
        b = math.radians(beta_deg)
        sa, ca = math.sin(a), math.cos(a)
        sb, cb = math.sin(b), math.cos(b)
        s = float(scale_factor)
        return Matrix4x4([
            [s * cb,  s * sb * sa,   0.0, 0.0],
            [0.0,     s * ca,        0.0, 0.0],
            [s * sb, -s * sa * cb,   0.0, 0.0],
            [0.0,     0.0,           0.0, 1.0],
        ])

    def __repr__(self):
        return "\n".join(" ".join(f"{v:7.3f}" for v in row) for row in self.rows)
