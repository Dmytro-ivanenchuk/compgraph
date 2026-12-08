"""Полотно: перетягування точок ЛКМ, перемикання вузол/злам 2×ЛКМ, центр C, панорама й зум."""

import math
import tkinter as tk

from core.point import Point
from view import theme
from view.grid_renderer import GridRenderer
from view.scene_renderer import SceneRenderer
from view.viewport import Viewport


class CanvasView(tk.Canvas):
    HIT_RADIUS_PX = 12.0

    def __init__(
        self,
        parent,
        scene,
        options,
        on_pick_center,
        on_select_point,
        on_drag_point,
        on_toggle_joint,
        on_hover,
    ):
        super().__init__(parent, bg=theme.BG, highlightthickness=0)
        self.scene = scene
        self.options = options
        self.on_pick_center = on_pick_center
        self.on_select_point = on_select_point
        self.on_drag_point = on_drag_point
        self.on_toggle_joint = on_toggle_joint
        self.on_hover = on_hover

        self.viewport = Viewport()
        self.grid_renderer = GridRenderer(self)
        self.scene_renderer = SceneRenderer(self)
        self._pending = False
        self._pan = None
        self._drag_target = None

        self.bind("<Configure>", self._on_configure)
        self.bind("<ButtonPress-1>", self._on_left_press)
        self.bind("<Double-Button-1>", self._on_left_double)
        self.bind("<B1-Motion>", self._on_left_drag)
        self.bind("<ButtonRelease-1>", self._on_left_release)
        self.bind("<Motion>", self._on_motion)

        for b in ("2", "3"):
            self.bind(f"<ButtonPress-{b}>", self._pan_start)
            self.bind(f"<B{b}-Motion>", self._pan_move)
            self.bind(f"<ButtonRelease-{b}>", self._pan_end)
        self.bind("<MouseWheel>", self._on_wheel)
        self.bind("<Button-4>", self._on_wheel)
        self.bind("<Button-5>", self._on_wheel)

    def request_redraw(self):
        if not self._pending:
            self._pending = True
            self.after_idle(self._redraw)

    def _redraw(self):
        self._pending = False
        vp = self.viewport
        if vp.width < 10 or vp.height < 10:
            return
        self.grid_renderer.draw(vp, visible=self.options.grid)
        self.scene_renderer.draw(self.scene, vp, self.options)

    def _hit_test_point(self, sx: float, sy: float):
        if not self.options.polygon:
            return None
        full = self.scene.local.multiply(self.viewport.matrix())
        contour = self.scene.active_contour()
        best = None
        best_d = self.HIT_RADIUS_PX
        for s_idx, seg in enumerate(contour.segments):
            for p_idx, pt in enumerate(seg.points):
                sp = full.transform_point(pt)
                d = math.hypot(sp.x - sx, sp.y - sy)
                if d <= best_d:
                    best_d = d
                    best = (s_idx, p_idx)
        return best

    def _on_configure(self, e):
        self.viewport.resize(e.width, e.height)
        self.request_redraw()

    def _on_left_press(self, e):
        hit = self._hit_test_point(e.x, e.y)
        if hit is not None:
            self._drag_target = hit
            self.on_select_point(*hit)
            self.config(cursor="hand2")
        else:
            self._drag_target = None
            self.on_pick_center(*self.viewport.to_world(e.x, e.y))

    def _on_left_double(self, e):
        hit = self._hit_test_point(e.x, e.y)
        self._drag_target = None
        self.config(cursor="")
        if hit is not None:
            self.on_toggle_joint(*hit)

    def _on_left_drag(self, e):
        if self._drag_target is None:
            return
        wx, wy = self.viewport.to_world(e.x, e.y)
        local_pt = self.scene.world_to_local(Point(wx, wy))
        self.on_drag_point(self._drag_target[0], self._drag_target[1], local_pt.x, local_pt.y)

    def _on_left_release(self, _e):
        self._drag_target = None
        self.config(cursor="")

    def _on_motion(self, e):
        self.on_hover(*self.viewport.to_world(e.x, e.y))

    def _pan_start(self, e):
        vp = self.viewport
        self._pan = (e.x, e.y, vp.ox, vp.oy)
        self.config(cursor="fleur")

    def _pan_move(self, e):
        if self._pan is None:
            return
        x0, y0, ox, oy = self._pan
        self.viewport.ox = ox + (e.x - x0)
        self.viewport.oy = oy + (e.y - y0)
        self.request_redraw()

    def _pan_end(self, _e):
        self._pan = None
        self.config(cursor="")

    def _on_wheel(self, e):
        if e.num == 4 or e.delta > 0:
            factor = 1.1
        elif e.num == 5 or e.delta < 0:
            factor = 1 / 1.1
        else:
            return
        self.viewport.zoom_at(factor, e.x, e.y)
        self.request_redraw()
