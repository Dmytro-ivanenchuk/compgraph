"""Вікно перегляду: переведення спроєктованих координат (x', y') у пікселі екрана."""

from core.point import Point2D


class Viewport:
    MIN_ZOOM = 0.25
    MAX_ZOOM = 20.0

    def __init__(self):
        self.zoom = 1.4
        self.ox = 0.0
        self.oy = 0.0
        self.width = 0
        self.height = 0

    def resize(self, width: int, height: int):
        if self.width == 0:
            self.width, self.height = width, height
            self.fit()
        else:
            self.ox += (width - self.width) / 2.0
            self.oy += (height - self.height) / 2.0
            self.width, self.height = width, height

    def fit(self, half_range: float = 280.0):
        self.zoom = max(0.3, min(self.width, self.height) / (2.0 * half_range))
        self.ox = self.width / 2.0
        self.oy = self.height / 2.0

    def zoom_at(self, factor: float, sx: float, sy: float):
        new_z = max(self.MIN_ZOOM, min(self.MAX_ZOOM, self.zoom * factor))
        f = new_z / self.zoom
        self.ox = sx - (sx - self.ox) * f
        self.oy = sy - (sy - self.oy) * f
        self.zoom = new_z

    def to_screen(self, p: Point2D) -> Point2D:
        return Point2D(self.ox + p.x * self.zoom, self.oy - p.y * self.zoom)

    def to_proj(self, sx: float, sy: float) -> tuple[float, float]:
        return (sx - self.ox) / self.zoom, (self.oy - sy) / self.zoom
