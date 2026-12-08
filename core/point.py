"""Двовимірні та тривимірні точки в однорідних координатах."""


class Point2D:
    __slots__ = ("x", "y")

    def __init__(self, x: float = 0.0, y: float = 0.0):
        self.x = float(x)
        self.y = float(y)

    def copy(self) -> "Point2D":
        return Point2D(self.x, self.y)

    def __repr__(self):
        return f"Point2D({self.x:.2f}, {self.y:.2f})"


class Point3D:
    """Точка у 3D-просторі; вектор-рядок для множення на Matrix4x4: [x, y, z, 1]."""

    __slots__ = ("x", "y", "z")

    def __init__(self, x: float = 0.0, y: float = 0.0, z: float = 0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def as_row_vector(self) -> tuple[float, float, float, float]:
        return (self.x, self.y, self.z, 1.0)

    def copy(self) -> "Point3D":
        return Point3D(self.x, self.y, self.z)

    def __repr__(self):
        return f"Point3D({self.x:.2f}, {self.y:.2f}, {self.z:.2f})"
