"""Рендеринг 3D-сцени: фонова сітка, проєкція осей XYZ, каркас тіла, центр C та легенда."""

import math

from core.point import Point3D
from view import theme
from view.drawing import draw_clipped_line


class SceneRenderer:
    TAG = "dyn"

    def __init__(self, canvas):
        self.canvas = canvas

    def draw(self, scene, vp, options):
        self.canvas.delete(self.TAG)
        w, h = vp.width, vp.height
        rect = (-40.0, -40.0, w + 40.0, h + 40.0)

        if options.grid:
            self._draw_background_grid(vp)

        proj_m = scene.projection_matrix()
        full_m = scene.full_matrix()

        if options.axes:
            self._draw_axes(scene.axis_length, proj_m, vp, rect)

        self._draw_polyhedron(scene.mesh, full_m, vp, rect, options)

        if options.pivot:
            self._draw_pivot(scene, proj_m, vp)

        self._draw_legend(scene, options)

    def _draw_background_grid(self, vp):
        c = self.canvas
        step_px = 40.0
        x = vp.ox % step_px
        while x < vp.width:
            c.create_line(x, 0, x, vp.height, fill=theme.GRID_MINOR, tags=self.TAG)
            x += step_px
        y = vp.oy % step_px
        while y < vp.height:
            c.create_line(0, y, vp.width, y, fill=theme.GRID_MINOR, tags=self.TAG)
            y += step_px

    def _draw_axes(self, length: float, proj_m, vp, rect):
        c = self.canvas
        o = vp.to_screen(proj_m.project_to_2d(Point3D(0.0, 0.0, 0.0)))
        axes = [
            (Point3D(length, 0.0, 0.0), theme.AXIS_X, "X"),
            (Point3D(0.0, length, 0.0), theme.AXIS_Y, "Y"),
            (Point3D(0.0, 0.0, length), theme.AXIS_Z, "Z"),
        ]
        for end_pt, color, label in axes:
            p = vp.to_screen(proj_m.project_to_2d(end_pt))
            if math.hypot(p.x - o.x, p.y - o.y) < 3.0:
                continue
            draw_clipped_line(
                c, o.x, o.y, p.x, p.y, rect,
                fill=color, width=2.2, arrow="last", arrowshape=(9, 11, 4), tags=self.TAG,
            )
            if 10 <= p.x <= vp.width - 10 and 10 <= p.y <= vp.height - 10:
                c.create_text(
                    p.x + 10, p.y - 8, text=label,
                    fill=color, font=theme.FONT_AXIS, tags=self.TAG,
                )

    def _draw_polyhedron(self, mesh, full_m, vp, rect, options):
        c = self.canvas
        screen_pts = [vp.to_screen(full_m.project_to_2d(v)) for v in mesh.vertices]

        for edge in mesh.edges:
            a, b = screen_pts[edge.u], screen_pts[edge.v]
            if options.color_ref_edges and edge.role == "ref_a":
                color, width = theme.EDGE_REF_A, 2.4
            elif options.color_ref_edges and edge.role == "ref_b":
                color, width = theme.EDGE_REF_B, 2.4
            else:
                color, width = theme.EDGE_NORMAL, 1.7
            draw_clipped_line(
                c, a.x, a.y, b.x, b.y, rect,
                fill=color, width=width, capstyle="round", tags=self.TAG,
            )

        if options.vertices:
            r = 3.2
            for p in screen_pts:
                if -10 <= p.x <= vp.width + 10 and -10 <= p.y <= vp.height + 10:
                    c.create_oval(
                        p.x - r, p.y - r, p.x + r, p.y + r,
                        fill=theme.VERTEX, outline="white", width=0.8, tags=self.TAG,
                    )

    def _draw_pivot(self, scene, proj_m, vp):
        c = self.canvas
        pw = scene.pivot_world()
        sp = vp.to_screen(proj_m.project_to_2d(pw))
        r = 5.0
        c.create_oval(sp.x - r, sp.y - r, sp.x + r, sp.y + r, outline=theme.PIVOT, width=2, tags=self.TAG)
        c.create_line(sp.x - 9, sp.y, sp.x + 9, sp.y, fill=theme.PIVOT, width=1.4, tags=self.TAG)
        c.create_line(sp.x, sp.y - 9, sp.x, sp.y + 9, fill=theme.PIVOT, width=1.4, tags=self.TAG)
        c.create_text(sp.x + 11, sp.y - 9, text="C", fill=theme.PIVOT, font=theme.FONT_AXIS, tags=self.TAG)

    def _draw_legend(self, scene, options):
        c = self.canvas
        entries = [
            ("грановане тіло (каркас)", theme.EDGE_NORMAL),
            ("вісь Ox / опорне ребро 1", theme.AXIS_X),
            ("вісь Oy", theme.AXIS_Y),
            ("вісь Oz / опорне ребро 2", theme.AXIS_Z),
        ]
        if options.pivot:
            entries.append(("власний центр обертання C", theme.PIVOT))

        y = 14
        for label, color in entries:
            c.create_line(12, y, 34, y, fill=color, width=2.6, tags=self.TAG)
            c.create_text(42, y, text=label, anchor="w", font=theme.FONT, fill=theme.TEXT, tags=self.TAG)
            y += 16
