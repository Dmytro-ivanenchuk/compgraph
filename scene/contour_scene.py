"""Стан сцени криволінійного контуру (без tkinter)."""

from contours.contour import Contour
from contours.joint import SmoothnessMode
from contours.presets import TARGET_FACTORIES, make_duck_contour
from core.matrix import Matrix3x3
from core.point import Point


class ContourScene:
    def __init__(self, initial: Contour | None = None):
        self.default_contour = initial.copy() if initial is not None else make_duck_contour()
        self.base_contour = self.default_contour.copy()
        self.target_name = "Трикутник"
        self.target_contour = TARGET_FACTORIES[self.target_name](len(self.base_contour.segments))

        self.morph_alpha = 0.0
        self.weld_endpoints = True
        self.smoothness_mode = SmoothnessMode.G1

        self.selected_seg = 2
        self.selected_pt = 1

        self.local = Matrix3x3.identity()
        self.center = (0.0, 0.0)

    def _commit_morph_if_needed(self):
        if self.morph_alpha > 1e-9:
            self.base_contour = self.active_contour().copy()
            self.morph_alpha = 0.0

    def active_contour(self) -> Contour:
        if self.morph_alpha <= 1e-9:
            return self.base_contour
        if self.morph_alpha >= 1.0 - 1e-9:
            return self.target_contour
        return self.base_contour.morphed(self.target_contour, self.morph_alpha)

    def current_segment(self):
        return self.active_contour().segments[self.selected_seg]

    def active_joint_index(self) -> int | None:
        contour = self.active_contour()
        j_idx = contour.find_joint_at_endpoint(self.selected_seg, self.selected_pt)
        if j_idx is not None:
            return j_idx
        return contour.find_joint_for_handle(self.selected_seg, self.selected_pt)

    def select(self, seg_idx: int, pt_idx: int):
        self.selected_seg = max(0, min(len(self.base_contour.segments) - 1, seg_idx))
        self.selected_pt = max(0, min(3, pt_idx))

    def move_control_point(self, seg_idx: int, pt_idx: int, x: float, y: float):
        self._commit_morph_if_needed()
        self.base_contour.move_point(
            seg_idx,
            pt_idx,
            x,
            y,
            weld=self.weld_endpoints,
            smoothness_mode=self.smoothness_mode,
        )

    def set_smoothness_mode(self, mode: SmoothnessMode):
        self._commit_morph_if_needed()
        self.smoothness_mode = mode
        self.base_contour.enforce_all_smooth(mode=mode)

    def set_joint_smooth(self, joint_idx: int, smooth: bool):
        self._commit_morph_if_needed()
        if 0 <= joint_idx < len(self.base_contour.joints):
            self.base_contour.set_joint_smooth(joint_idx, smooth, mode=self.smoothness_mode)

    def toggle_joint_at(self, seg_idx: int, pt_idx: int) -> bool | None:
        self._commit_morph_if_needed()
        j_idx = self.base_contour.find_joint_at_endpoint(seg_idx, pt_idx)
        if j_idx is None:
            return None
        new_state = not self.base_contour.joints[j_idx].smooth
        self.base_contour.set_joint_smooth(j_idx, new_state, mode=self.smoothness_mode)
        return new_state

    def set_all_joints_smooth(self, smooth: bool):
        self._commit_morph_if_needed()
        self.base_contour.set_all_joints_smooth(smooth, mode=self.smoothness_mode)

    def set_segment_weights(self, seg_idx: int, weights: list[float]):
        self._commit_morph_if_needed()
        self.base_contour.set_weights(seg_idx, weights, smoothness_mode=self.smoothness_mode)

    def reset_weights(self):
        self._commit_morph_if_needed()
        self.base_contour.reset_all_weights(1.0, smoothness_mode=self.smoothness_mode)

    def reset_contour(self):
        self.base_contour = self.default_contour.copy()
        self.morph_alpha = 0.0
        self.base_contour.enforce_all_smooth(mode=self.smoothness_mode)

    def set_target(self, name: str):
        if name in TARGET_FACTORIES:
            self.target_name = name
            self.target_contour = TARGET_FACTORIES[name](len(self.base_contour.segments))

    def set_morph(self, alpha: float):
        self.morph_alpha = max(0.0, min(1.0, float(alpha)))

    def set_center(self, x: float, y: float):
        self.center = (float(x), float(y))

    def shift(self, dx: float, dy: float):
        self.local = self.local.multiply(Matrix3x3.translation(dx, dy))

    def rotate(self, px: float, py: float, angle_deg: float):
        self.local = self.local.multiply(Matrix3x3.rotation_around_point(px, py, angle_deg))

    def reset_transform(self):
        self.local = Matrix3x3.identity()

    def apply(self, p: Point) -> Point:
        return self.local.transform_point(p)

    def world_to_local(self, p: Point) -> Point:
        return self.local.inverse_euclidean().transform_point(p)
