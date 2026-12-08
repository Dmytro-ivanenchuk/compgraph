"""Полотно 3D-сцени: панорамування ПКМ, масштабування колесом, відображення координат."""

import tkinter as tk

from view import theme
from view.scene_renderer import SceneRenderer
from view.viewport import Viewport


class CanvasView(tk.Canvas):
    def __init__(self, parent, scene, options, on_hover):
        super().__init__(parent, bg=theme.BG, highlightthickness=0)
        self.scene = scene
        self.options = options
        self.on_hover = on_hover

        self.viewport = Viewport()
        self.scene_renderer = SceneRenderer(self)
        self._pending = False
        self._pan = None

        self.bind("<Configure>", self._on_configure)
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

    def reset_view(self):
        self.viewport.fit()
        self.request_redraw()

    def _redraw(self):
        self._pending = False
        if self.viewport.width < 10 or self.viewport.height < 10:
            return
        self.scene_renderer.draw(self.scene, self.viewport, self.options)

    def _on_configure(self, e):
        self.viewport.resize(e.width, e.height)
        self.request_redraw()

    def _on_motion(self, e):
        self.on_hover(*self.viewport.to_proj(e.x, e.y))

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
            factor = 1.12
        elif e.num == 5 or e.delta < 0:
            factor = 1.0 / 1.12
        else:
            return
        self.viewport.zoom_at(factor, e.x, e.y)
        self.request_redraw()
