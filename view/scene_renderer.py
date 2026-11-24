"""Малювання сцени: контур, характеристичний багатокутник, реперні точки, центр C, легенда."""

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
        full = scene.local.multiply(view)   # локальні координати контуру -> пікселі
        contour = scene.active_contour()

        # 1. Характеристичні багатокутники (якщо увімкнено)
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

        # 2. Криволінійний контур (дуги 3-го порядку)
        for idx, seg in enumerate(contour.segments):
            is_sel = options.highlight_seg and idx == scene.selected_seg
            curve_pts = full.transform_points(seg.sample(self.SEG_STEPS))
            draw_polyline(
                self.canvas, curve_pts, self._rect, tags=self.TAG,
                fill=theme.CURVE_ACTIVE if is_sel else theme.CURVE,
                width=3.2 if is_sel else 2.2,
                capstyle="round", joinstyle="round",
            )

        # 3. Реперні точки (чорні — вузлові A, D; зелені — керуючі B, C)
        if options.polygon:
            self._draw_control_points(contour, scene, full, options)

        # 4. Центр обертання C та легенда
        self._draw_center(scene, view)
        self._draw_legend(options)

    def _draw_control_points(self, contour, scene, full, options):
        c = self.canvas
        for s_idx, seg in enumerate(contour.segments):
            screen_pts = full.transform_points(seg.points)
            for p_idx, p in enumerate(screen_pts):
                is_active = (s_idx == scene.selected_seg and p_idx == scene.selected_pt)
                is_end = p_idx in (0, 3)
                color = theme.SELECTED if is_active else (theme.ENDPOINT if is_end else theme.HANDLE)
                r = 6 if is_active else (4.5 if is_end else 4)
                c.create_oval(
                    p.x - r, p.y - r, p.x + r, p.y + r,
                    fill=color, outline="white", width=1.2, tags=self.TAG,
                )
                if options.labels and s_idx == scene.selected_seg:
                    c.create_text(
                        p.x + 11, p.y - 10,
                        text=f"{POINT_NAMES[p_idx]}",
                        fill=theme.SELECTED if is_active else theme.TEXT,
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
        entries = [("контур (метод 4)", theme.CURVE)]
        if options.polygon:
            entries += [
                ("характер. полігон", theme.POLYGON),
                ("вузли A, D", theme.ENDPOINT),
                ("керуючі B, C", theme.HANDLE),
            ]
        y = 14
        for label, color in entries:
            c.create_line(12, y, 36, y, fill=color, width=3, tags=self.TAG)
            c.create_text(44, y, text=label, anchor="w", font=theme.FONT, fill=theme.TEXT, tags=self.TAG)
            y += 16
