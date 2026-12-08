"""Криволінійний контур як композиція послідовних сегментів із керуванням гладкістю 1-го порядку."""

import math

from contours.joint import ContourJoint, PointKind, SmoothnessMode
from contours.segment import EngineeringCubicSegment


class Contour:
    """
    Зберігає список сегментів контуру, топологію стиків (вузлових точок і точок зламу)
    та виконує операції редагування з підтриманням гладкості 1-го порядку (G¹/C¹).
    """

    JOINT_EPS = 1e-4
    DIR_EPS = 1e-9

    def __init__(
        self,
        title: str,
        segments: list[EngineeringCubicSegment],
        joints: list[ContourJoint] | None = None,
        default_smooth: bool = True,
        smooth_overrides: dict[tuple[int, int], bool] | None = None,
        enforce_initial: bool = False,
        initial_mode: SmoothnessMode = SmoothnessMode.G1,
    ):
        self.title = title
        self.segments = [seg.copy() for seg in segments]
        if joints is not None:
            self.joints = [j.copy() for j in joints]
        else:
            self.joints = self._detect_joints(default_smooth, smooth_overrides or {})

        if enforce_initial:
            for j_idx, j in enumerate(self.joints):
                if j.smooth:
                    self.enforce_joint_smoothness(j_idx, j.seg_a, j.end_a, mode=initial_mode)

    def _detect_joints(
        self,
        default_smooth: bool,
        smooth_overrides: dict[tuple[int, int], bool],
    ) -> list[ContourJoint]:
        joints: list[ContourJoint] = []
        used: set[tuple[int, int]] = set()
        n = len(self.segments)
        for i in range(n):
            for end_a in (3, 0):
                if (i, end_a) in used:
                    continue
                pa = self.segments[i].points[end_a]
                for k in range(i + 1, n):
                    matched = False
                    for end_b in (0, 3):
                        if (k, end_b) in used:
                            continue
                        pb = self.segments[k].points[end_b]
                        if math.hypot(pa.x - pb.x, pa.y - pb.y) < self.JOINT_EPS:
                            smooth = smooth_overrides.get(
                                (i, k),
                                smooth_overrides.get((k, i), default_smooth),
                            )
                            joints.append(ContourJoint(i, end_a, k, end_b, smooth=smooth))
                            used.add((i, end_a))
                            used.add((k, end_b))
                            matched = True
                            break
                    if matched:
                        break
        return joints

    def copy(self) -> "Contour":
        return Contour(self.title, self.segments, joints=self.joints, enforce_initial=False)

    def find_joint_at_endpoint(self, seg_idx: int, pt_idx: int) -> int | None:
        if pt_idx not in (0, 3):
            return None
        for idx, j in enumerate(self.joints):
            if j.involves_endpoint(seg_idx, pt_idx):
                return idx
        return None

    def find_joint_for_handle(self, seg_idx: int, pt_idx: int) -> int | None:
        if pt_idx not in (1, 2):
            return None
        for idx, j in enumerate(self.joints):
            if j.involves_handle(seg_idx, pt_idx):
                return idx
        return None

    def point_kind(self, seg_idx: int, pt_idx: int) -> PointKind:
        if pt_idx in (1, 2):
            return PointKind.HANDLE
        j_idx = self.find_joint_at_endpoint(seg_idx, pt_idx)
        if j_idx is None:
            return PointKind.FREE_ENDPOINT
        return PointKind.KNOT_SMOOTH if self.joints[j_idx].smooth else PointKind.KNOT_BREAK

    def enforce_joint_smoothness(
        self,
        joint_idx: int,
        driver_seg: int,
        driver_end: int,
        mode: SmoothnessMode = SmoothnessMode.G1,
    ):
        joint = self.joints[joint_idx]
        if not joint.smooth:
            return

        if driver_seg == joint.seg_a and driver_end == joint.end_a:
            drv = (joint.seg_a, joint.end_a, joint.handle_a)
            opp = (joint.seg_b, joint.end_b, joint.handle_b)
        elif driver_seg == joint.seg_b and driver_end == joint.end_b:
            drv = (joint.seg_b, joint.end_b, joint.handle_b)
            opp = (joint.seg_a, joint.end_a, joint.handle_a)
        else:
            return

        s_drv, e_drv, h_drv = drv
        s_opp, e_opp, h_opp = opp

        seg_drv = self.segments[s_drv]
        seg_opp = self.segments[s_opp]

        knot = seg_drv.points[e_drv]
        p_drv = seg_drv.points[h_drv]
        p_opp = seg_opp.points[h_opp]

        dx = knot.x - p_drv.x
        dy = knot.y - p_drv.y
        len_drv = math.hypot(dx, dy)

        if mode == SmoothnessMode.C1:
            k_drv = seg_drv.weights[h_drv] / max(seg_drv.weights[e_drv], 1e-12)
            k_opp = seg_opp.weights[h_opp] / max(seg_opp.weights[e_opp], 1e-12)
            ratio = k_drv / max(k_opp, 1e-12)
            p_opp.x = knot.x + ratio * dx
            p_opp.y = knot.y + ratio * dy
        else:
            if len_drv < self.DIR_EPS:
                return
            len_opp = math.hypot(p_opp.x - knot.x, p_opp.y - knot.y)
            if len_opp < self.DIR_EPS:
                len_opp = len_drv
            scale = len_opp / len_drv
            p_opp.x = knot.x + dx * scale
            p_opp.y = knot.y + dy * scale

    def set_joint_smooth(
        self,
        joint_idx: int,
        smooth: bool,
        mode: SmoothnessMode = SmoothnessMode.G1,
    ):
        j = self.joints[joint_idx]
        j.smooth = bool(smooth)
        if j.smooth:
            self.enforce_joint_smoothness(joint_idx, j.seg_a, j.end_a, mode=mode)

    def set_all_joints_smooth(self, smooth: bool, mode: SmoothnessMode = SmoothnessMode.G1):
        for idx in range(len(self.joints)):
            self.set_joint_smooth(idx, smooth, mode=mode)

    def enforce_all_smooth(self, mode: SmoothnessMode = SmoothnessMode.G1):
        for idx, j in enumerate(self.joints):
            if j.smooth:
                self.enforce_joint_smoothness(idx, j.seg_a, j.end_a, mode=mode)

    def joint_tangent_diagnostics(
        self, joint_idx: int
    ) -> tuple[tuple[float, float], tuple[float, float], float]:
        j = self.joints[joint_idx]
        seg_a, seg_b = self.segments[j.seg_a], self.segments[j.seg_b]
        ja, ha = seg_a.points[j.end_a], seg_a.points[j.handle_a]
        jb, hb = seg_b.points[j.end_b], seg_b.points[j.handle_b]

        ka = 3.0 * seg_a.weights[j.handle_a] / max(seg_a.weights[j.end_a], 1e-12)
        kb = 3.0 * seg_b.weights[j.handle_b] / max(seg_b.weights[j.end_b], 1e-12)

        t_in = (ka * (ja.x - ha.x), ka * (ja.y - ha.y))
        t_out = (kb * (hb.x - jb.x), kb * (hb.y - jb.y))

        na = math.hypot(*t_in)
        nb = math.hypot(*t_out)
        if na < self.DIR_EPS or nb < self.DIR_EPS:
            return t_in, t_out, 0.0
        cos_val = (t_in[0] * t_out[0] + t_in[1] * t_out[1]) / (na * nb)
        cos_val = max(-1.0, min(1.0, cos_val))
        return t_in, t_out, math.degrees(math.acos(cos_val))

    def move_point(
        self,
        seg_idx: int,
        pt_idx: int,
        x: float,
        y: float,
        weld: bool = True,
        smoothness_mode: SmoothnessMode = SmoothnessMode.G1,
    ):
        target_pt = self.segments[seg_idx].points[pt_idx]
        old_x, old_y = target_pt.x, target_pt.y
        nx, ny = float(x), float(y)
        dx, dy = nx - old_x, ny - old_y

        if pt_idx in (1, 2):
            target_pt.x, target_pt.y = nx, ny
            j_idx = self.find_joint_for_handle(seg_idx, pt_idx)
            if j_idx is not None and self.joints[j_idx].smooth:
                sides = self.joints[j_idx].sides_for_handle(seg_idx, pt_idx)
                if sides is not None:
                    (drv_seg, drv_end, _), _ = sides
                    self.enforce_joint_smoothness(j_idx, drv_seg, drv_end, mode=smoothness_mode)
            return

        j_idx = self.find_joint_at_endpoint(seg_idx, pt_idx)
        if weld:
            for seg in self.segments:
                for idx in (0, 3):
                    p = seg.points[idx]
                    if math.hypot(p.x - old_x, p.y - old_y) < self.JOINT_EPS:
                        p.x, p.y = nx, ny
            if j_idx is not None:
                j = self.joints[j_idx]
                self.segments[j.seg_a].points[j.end_a].x = nx
                self.segments[j.seg_a].points[j.end_a].y = ny
                self.segments[j.seg_b].points[j.end_b].x = nx
                self.segments[j.seg_b].points[j.end_b].y = ny
                if j.smooth:
                    ha = self.segments[j.seg_a].points[j.handle_a]
                    hb = self.segments[j.seg_b].points[j.handle_b]
                    ha.x += dx
                    ha.y += dy
                    hb.x += dx
                    hb.y += dy
        else:
            target_pt.x, target_pt.y = nx, ny

    def set_weights(
        self,
        seg_idx: int,
        weights: list[float],
        smoothness_mode: SmoothnessMode = SmoothnessMode.G1,
    ):
        self.segments[seg_idx].weights = [float(w) for w in weights]
        if smoothness_mode == SmoothnessMode.C1:
            for j_idx, j in enumerate(self.joints):
                if j.smooth:
                    sides = j.sides_for_segment(seg_idx)
                    if sides is not None:
                        (drv_seg, drv_end, _), _ = sides
                        self.enforce_joint_smoothness(j_idx, drv_seg, drv_end, mode=smoothness_mode)

    def reset_all_weights(
        self,
        value: float = 1.0,
        smoothness_mode: SmoothnessMode = SmoothnessMode.G1,
    ):
        for seg in self.segments:
            seg.weights = [value, value, value, value]
        if smoothness_mode == SmoothnessMode.C1:
            self.enforce_all_smooth(mode=smoothness_mode)

    def morphed(self, target: "Contour", alpha: float) -> "Contour":
        segs = [
            s1.interpolate(s2, alpha)
            for s1, s2 in zip(self.segments, target.segments)
        ]
        return Contour(self.title, segs, joints=self.joints, enforce_initial=False)
