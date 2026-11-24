"""Стан сцени криволінійного контуру (без tkinter)."""

from contours.contour import Contour
from contours.presets import TARGET_FACTORIES, make_duck_contour
from core.matrix import Matrix3x3
from core.point import Point


class ContourScene:
    def __init__(self, initial: Contour | None = None):
        self.default_contour = initial.copy() if initial is not None else make_duck_contour()
        self.base_contour = self.default_contour.copy()
        self.target_name = "Трикутник"
        self.target_contour = TARGET_FACTORIES[self.target_name](len(self.base_contour.segments))

        self.morph_alpha = 0.0          # 0.0 -- початковий контур, 1.0 -- цільова фігура
        self.weld_endpoints = True      # синхронний рух суміжних вершин A/D

        self.selected_seg = 2           # вибраний сегмент (за замовчуванням «3. Голова (верх)»)
        self.selected_pt = 1            # вибрана точка (0=A, 1=B, 2=C, 3=D)

        self.local = Matrix3x3.identity()
        self.center = (0.0, 0.0)        # центр C для обертання

    # ------------------------------------------------------------------
    # Поточний контур (з урахуванням морфінгу)
    # ------------------------------------------------------------------
    def active_contour(self) -> Contour:
        if self.morph_alpha <= 1e-9:
            return self.base_contour
        if self.morph_alpha >= 1.0 - 1e-9:
            return self.target_contour
        return self.base_contour.morphed(self.target_contour, self.morph_alpha)

    def current_segment(self):
        return self.active_contour().segments[self.selected_seg]

    # ------------------------------------------------------------------
    # Редагування реперних точок та ваг
    # ------------------------------------------------------------------
    def select(self, seg_idx: int, pt_idx: int):
        self.selected_seg = max(0, min(len(self.base_contour.segments) - 1, seg_idx))
        self.selected_pt = max(0, min(3, pt_idx))

    def move_control_point(self, seg_idx: int, pt_idx: int, x: float, y: float):
        """Змінює положення реперної точки в локальній СК контуру."""
        if self.morph_alpha > 1e-9:
            self.base_contour = self.active_contour()
            self.morph_alpha = 0.0
        self.base_contour.move_point(seg_idx, pt_idx, x, y, weld=self.weld_endpoints)

    def set_segment_weights(self, seg_idx: int, weights: list[float]):
        if self.morph_alpha > 1e-9:
            self.base_contour = self.active_contour()
            self.morph_alpha = 0.0
        self.base_contour.set_weights(seg_idx, weights)

    def reset_weights(self):
        self.base_contour.reset_all_weights(1.0)

    def reset_contour(self):
        """Повертає контур, ваги та морфінг до початкового стану."""
        self.base_contour = self.default_contour.copy()
        self.morph_alpha = 0.0

    # ------------------------------------------------------------------
    # Морфінг
    # ------------------------------------------------------------------
    def set_target(self, name: str):
        if name in TARGET_FACTORIES:
            self.target_name = name
            self.target_contour = TARGET_FACTORIES[name](len(self.base_contour.segments))

    def set_morph(self, alpha: float):
        self.morph_alpha = max(0.0, min(1.0, float(alpha)))

    # ------------------------------------------------------------------
    # Евклідові перетворення
    # ------------------------------------------------------------------
    def set_center(self, x: float, y: float):
        self.center = (float(x), float(y))

    def shift(self, dx: float, dy: float):
        self.local = self.local.multiply(Matrix3x3.translation(dx, dy))

    def rotate(self, px: float, py: float, angle_deg: float):
        self.local = self.local.multiply(Matrix3x3.rotation_around_point(px, py, angle_deg))

    def reset_transform(self):
        self.local = Matrix3x3.identity()

    def apply(self, p: Point) -> Point:
        """Локальна точка контуру -> світові координати після перетворень."""
        return self.local.transform_point(p)

    def world_to_local(self, p: Point) -> Point:
        """Світові координати -> локальна СК контуру (для перетягування мишею)."""
        return self.local.inverse_euclidean().transform_point(p)
