"""Малювання сцени: контур, полігон, дотичні, вузлові точки, точки зламу, реперні точки та легенда."""

from contours.joint import PointKind
from contours.segment import POINT_NAMES
from core.point import Point
from view import theme
from view.drawing import draw_polyline


class SceneRenderer:
    TAG = "dyn"
    SEG_STEPS = 40

    def __init__(self, canvas):
        self.canvas = canvas
        self._rect = (0, 0, 0, 0)

    def draw(self, scene, vp, options):
        self.canvas.delete(self.TAG)
        w, h = vp.width, vp.height
        self._rect = (-60.0, -60.0, w + 60.0, h + 60.0)
        view = vp.matrix()
        full = scene.local.multiply(view)
        contour = scene.active_contour()

        if options.polygon:
            for idx, seg in enumerate(contour.segments):
                is_sel = options.highlight_seg and idx == scene.selected_seg
                poly_pts = full.transform_points(seg.points)
                draw_polyline(
                    self.canvas, poly_pts, self._rect, tags=self.TAG,
                    fill=theme.POLYGON_ACTIVE if is_sel else theme.POLYGON,
                    width=1.5 if is_sel else 1.0,
                    dash=(4, 3),
                )

        if options.polygon and options.tangents:
            self._draw_smooth_tangents(contour, full)

        for idx, seg in enumerate(contour.segments):
            is_sel = options.highlight_seg and idx == scene.selected_seg
            curve_pts = full.transform_points(seg.sample(self.SEG_STEPS))
            draw_polyline(
                self.canvas, curve_pts, self._rect, tags=self.TAG,
                fill=theme.CURVE_ACTIVE if is_sel else theme.CURVE,
                width=3.2 if is_sel else 2.2,
                capstyle="round", joinstyle="round",
            )

        if options.polygon:
            self._draw_control_points(contour, scene, full, options)

        self._draw_center(scene, view)
        self._draw_legend(options)

    def _draw_smooth_tangents(self, contour, full):
        for j in contour.joints:
            if not j.smooth:
                continue
            ha = contour.segments[j.seg_a].points[j.handle_a]
            knot = contour.segments[j.seg_a].points[j.end_a]
            hb = contour.segments[j.seg_b].points[j.handle_b]
            pts = full.transform_points([ha, knot, hb])
            draw_polyline(
                self.canvas, pts, self._rect, tags=self.TAG,
                fill=theme.TANGENT, width=1.6, dash=(6, 3),
            )

    def _draw_marker(self, x: float, y: float, kind: PointKind, is_active: bool):
        c = self.canvas
        if kind == PointKind.KNOT_SMOOTH:
            r = 5.5
            c.create_oval(
                x - r, y - r, x + r, y + r,
                fill=theme.KNOT_SMOOTH, outline="white", width=1.4, tags=self.TAG,
            )
        elif kind == PointKind.KNOT_BREAK:
            r = 6.2
            c.create_polygon(
                x, y - r, x + r, y, x, y + r, x - r, y,
                fill=theme.KNOT_BREAK, outline="white", width=1.4, tags=self.TAG,
            )
        elif kind == PointKind.HANDLE:
            r = 4.2
            c.create_oval(
                x - r, y - r, x + r, y + r,
                fill=theme.HANDLE, outline="white", width=1.2, tags=self.TAG,
            )
        else:
            r = 4.5
            c.create_oval(
                x - r, y - r, x + r, y + r,
                fill=theme.ENDPOINT, outline="white", width=1.2, tags=self.TAG,
            )

        if is_active:
            rr = r + 3.5
            c.create_oval(
                x - rr, y - rr, x + rr, y + rr,
                outline=theme.SELECTED_RING, width=2.0, tags=self.TAG,
            )

    def _draw_control_points(self, contour, scene, full, options):
        c = self.canvas
        drawn_joints: set[int] = set()

        for s_idx, seg in enumerate(contour.segments):
            screen_pts = full.transform_points(seg.points)
            for p_idx, p in enumerate(screen_pts):
                kind = contour.point_kind(s_idx, p_idx)
                j_idx = contour.find_joint_at_endpoint(s_idx, p_idx)

                if j_idx is not None:
                    if j_idx not in drawn_joints:
                        j = contour.joints[j_idx]
                        is_active = j.involves_endpoint(scene.selected_seg, scene.selected_pt)
                        self._draw_marker(p.x, p.y, kind, is_active)
                        drawn_joints.add(j_idx)
                else:
                    is_active = (s_idx == scene.selected_seg and p_idx == scene.selected_pt)
                    self._draw_marker(p.x, p.y, kind, is_active)

                if options.labels and s_idx == scene.selected_seg:
                    is_sel_pt = (p_idx == scene.selected_pt)
                    c.create_text(
                        p.x + 12, p.y - 10,
                        text=f"{POINT_NAMES[p_idx]}",
                        fill=theme.SELECTED_RING if is_sel_pt else theme.TEXT,
                        font=theme.FONT_POINT, tags=self.TAG,
                    )

    def _draw_center(self, scene, view):
        q = view.transform_point(Point(*scene.center))
        c = self.canvas
        c.create_oval(q.x - 5, q.y - 5, q.x + 5, q.y + 5, outline=theme.CENTER, width=2, tags=self.TAG)
        c.create_line(q.x - 10, q.y, q.x + 10, q.y, fill=theme.CENTER, tags=self.TAG)
        c.create_line(q.x, q.y - 10, q.x, q.y + 10, fill=theme.CENTER, tags=self.TAG)
        c.create_text(q.x + 12, q.y - 10, text="C", fill=theme.CENTER,
                      font=("Arial", 10, "bold"), tags=self.TAG)

    def _draw_legend(self, options):
        c = self.canvas
        entries = [("контур (метод 4)", theme.CURVE, "line")]
        if options.polygon:
            entries += [
                ("характер. полігон", theme.POLYGON, "line"),
                ("вузлова точка (гладка)", theme.KNOT_SMOOTH, "circle"),
                ("точка зламу (C⁰)", theme.KNOT_BREAK, "diamond"),
                ("реперні точки B, C", theme.HANDLE, "circle"),
                ("вільні кінці A, D", theme.ENDPOINT, "circle"),
            ]
            if options.tangents:
                entries.append(("дотична у вузлі", theme.TANGENT, "line"))

        y = 14
        for label, color, shape in entries:
            if shape == "line":
                c.create_line(12, y, 36, y, fill=color, width=3, tags=self.TAG)
            elif shape == "circle":
                r = 4.5
                c.create_oval(24 - r, y - r, 24 + r, y + r, fill=color, outline="white", tags=self.TAG)
            elif shape == "diamond":
                r = 5.5
                c.create_polygon(24, y - r, 24 + r, y, 24, y + r, 24 - r, y,
                                 fill=color, outline="white", tags=self.TAG)
            c.create_text(44, y, text=label, anchor="w", font=theme.FONT, fill=theme.TEXT, tags=self.TAG)
            y += 16
