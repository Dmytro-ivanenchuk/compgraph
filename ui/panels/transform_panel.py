"""Вкладка «Перетворення»: зсув та обертання гранованого тіла навколо власної осі XYZ."""

from tkinter import ttk

from ui.forms import NumberForm, action_button
from ui.panels.base import Panel


class TransformPanel(Panel):
    def __init__(self, parent, scene, callbacks):
        super().__init__(parent, scene, callbacks)
        self._build()

    def _build(self):
        lf = ttk.LabelFrame(self, text="Зсув тіла (Translation offset)", padding=6)
        lf.pack(fill="x")
        self.t_form = NumberForm(lf)
        self.t_form.row(0, "Ox (dx)", [("dx", 0.0)], width=12)
        self.t_form.row(1, "Oy (dy)", [("dy", 0.0)], width=12)
        self.t_form.row(2, "Oz (dz)", [("dz", 0.0)], width=12)

        lf = ttk.LabelFrame(self, text="Обертання навколо власного центру C (°)", padding=6)
        lf.pack(fill="x", pady=(6, 0))
        self.r_form = NumberForm(lf)
        self.r_form.row(0, "Ox (rx)", [("rx", 0.0)], width=12)
        self.r_form.row(1, "Oy (ry)", [("ry", 0.0)], width=12)
        self.r_form.row(2, "Oz (rz)", [("rz", 0.0)], width=12)

        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=(8, 0))
        ttk.Button(btns, text="Застосувати (Apply)", command=self.guarded(self.apply)).pack(fill="x", pady=2)
        ttk.Button(
            btns, text="Тест: зсув (100, 100, 0) + обертання Oy 90°",
            command=self.apply_demo,
        ).pack(fill="x", pady=2)
        ttk.Button(btns, text="Скинути перетворення (Default)", command=self.reset).pack(fill="x", pady=2)

    def apply(self):
        dx, dy, dz = self.t_form.get_all("dx", "dy", "dz")
        rx, ry, rz = self.r_form.get_all("rx", "ry", "rz")
        self.scene.apply_euclidean(dx, dy, dz, rx, ry, rz)
        self.cb.refresh()

    def apply_demo(self):
        self.t_form.set("dx", "100")
        self.t_form.set("dy", "100")
        self.t_form.set("dz", "0")
        self.r_form.set("rx", "0")
        self.r_form.set("ry", "90")
        self.r_form.set("rz", "0")
        self.scene.reset_transform()
        self.scene.apply_euclidean(100.0, 100.0, 0.0, 0.0, 90.0, 0.0)
        self.cb.refresh()

    def reset(self):
        self.scene.reset_transform()
        self.cb.refresh()
