"""Вкладка «Фігура / Проєкція»: параметри гранованого тіла та параметри ізометрії на z = 0."""

import tkinter as tk
from tkinter import ttk

from core.projection import ISOMETRIC_OCTANTS, VIEW_PRESETS
from services.errors import ValidationError
from ui.forms import NumberForm, action_button
from ui.panels.base import Panel
from view.options import OPTION_LABELS


class FigurePanel(Panel):
    def __init__(self, parent, scene, options, callbacks):
        super().__init__(parent, scene, callbacks)
        self.options = options
        self._flag_vars = {}
        self._syncing = False
        self._build()

    def _build(self):
        # 1. Параметри гранованого тіла
        lf = ttk.LabelFrame(self, text="Параметри фігури (зіркова призма)", padding=6)
        lf.pack(fill="x")
        p = self.scene.params
        self.fig_form = NumberForm(lf)
        self.fig_form.row(0, "R_зовн / R_внутр", [("r_out", p.outer_radius), ("r_in", p.inner_radius)])
        self.fig_form.row(1, "Висота H / k_верх", [("height", p.height), ("top_scale", p.top_scale)])
        self.fig_form.row(2, "Променів N (3..12)", [("rays", p.rays)])
        action_button(lf, 3, "Застосувати параметри тіла", self.guarded(self._apply_figure), span=3)

        # 2. Параметри проєкціювання (Метод 9: Ізометрія на площину z = 0)
        lf = ttk.LabelFrame(self, text="Проєкція на z = 0 (Метод 9: Ізометрія)", padding=6)
        lf.pack(fill="x", pady=(6, 0))

        ttk.Label(lf, text="Октант").grid(row=0, column=0, sticky="w", pady=2)
        octant_names = [name for name, _, _ in ISOMETRIC_OCTANTS]
        self.octant_combo = ttk.Combobox(lf, values=octant_names, state="readonly", width=26)
        self.octant_combo.current(0)
        self.octant_combo.grid(row=0, column=1, columnspan=2, sticky="ew", pady=2)
        self.octant_combo.bind("<<ComboboxSelected>>", self._on_octant)

        self.proj_form = NumberForm(lf)
        self.proj_form.row(
            1, "Кути α(Ox), β(Oy) °",
            [("alpha", f"{self.scene.projection.alpha_deg:.2f}"), ("beta", f"{self.scene.projection.beta_deg:.2f}")],
        )
        action_button(lf, 2, "Застосувати кути проєкції", self.guarded(self._apply_angles), span=3)

        self._norm_var = tk.BooleanVar(value=self.scene.projection.normalized)
        ttk.Checkbutton(
            lf, text="Приведена ізометрія (масштаб √(3/2), f = 1)",
            variable=self._norm_var, command=self._on_normalized,
        ).grid(row=3, column=0, columnspan=3, sticky="w", pady=(0, 4))

        presets_frame = ttk.Frame(lf)
        presets_frame.grid(row=4, column=0, columnspan=3, sticky="ew")
        for i, name in enumerate(VIEW_PRESETS.keys()):
            ttk.Button(
                presets_frame, text=name, width=10,
                command=lambda n=name: self._apply_preset(n),
            ).grid(row=i // 2, column=i % 2, sticky="ew", padx=2, pady=2)
        presets_frame.columnconfigure(0, weight=1)
        presets_frame.columnconfigure(1, weight=1)

        # 3. Відображення та скидання
        lf = ttk.LabelFrame(self, text="Відображення", padding=5)
        lf.pack(fill="x", pady=(6, 0))
        for i, (field, label) in enumerate(OPTION_LABELS):
            var = tk.BooleanVar(value=getattr(self.options, field))
            self._flag_vars[field] = var
            ttk.Checkbutton(lf, text=label, variable=var, command=self._on_toggle).grid(
                row=i // 2, column=i % 2, sticky="w", padx=(0, 8)
            )

        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=(6, 0))
        ttk.Button(btns, text="Центрувати камеру", command=self.cb.reset_view).pack(
            side="left", expand=True, fill="x", padx=(0, 3)
        )
        ttk.Button(btns, text="Скинути все", command=self._reset_all).pack(
            side="left", expand=True, fill="x", padx=(3, 0)
        )

    def sync_from_scene(self):
        self._syncing = True
        try:
            p = self.scene.params
            self.fig_form.set("r_out", f"{p.outer_radius:.1f}")
            self.fig_form.set("r_in", f"{p.inner_radius:.1f}")
            self.fig_form.set("height", f"{p.height:.1f}")
            self.fig_form.set("top_scale", f"{p.top_scale:.2f}")
            self.fig_form.set("rays", str(p.rays))

            proj = self.scene.projection
            self.proj_form.set("alpha", f"{proj.alpha_deg:.2f}")
            self.proj_form.set("beta", f"{proj.beta_deg:.2f}")
            self._norm_var.set(proj.normalized)
        finally:
            self._syncing = False

    def _apply_figure(self):
        r_out, r_in, height, top_scale = self.fig_form.get_all("r_out", "r_in", "height", "top_scale")
        rays = self.fig_form.get_int("rays")
        if not (10.0 <= r_out <= 300.0):
            raise ValidationError("R_зовн має бути в межах [10; 300]")
        if not (5.0 <= r_in < r_out):
            raise ValidationError("R_внутр має задовольняти 5 <= R_внутр < R_зовн")
        if not (5.0 <= height <= 400.0):
            raise ValidationError("Висота H має бути в межах [5; 400]")
        if not (0.05 <= top_scale <= 2.5):
            raise ValidationError("Верхній масштаб k_верх має бути в межах [0.05; 2.5]")
        if not (3 <= rays <= 12):
            raise ValidationError("Кількість променів N має бути в межах [3; 12]")
        self.scene.set_params(r_out, r_in, height, top_scale, rays)
        self.cb.refresh()

    def _on_octant(self, _event=None):
        if self._syncing:
            return
        self.scene.projection.set_octant(self.octant_combo.current())
        self.cb.refresh()

    def _apply_angles(self):
        alpha, beta = self.proj_form.get_all("alpha", "beta")
        self.scene.projection.set_angles(alpha, beta)
        self.cb.refresh()

    def _on_normalized(self):
        if self._syncing:
            return
        self.scene.projection.normalized = self._norm_var.get()
        self.cb.refresh()

    def _apply_preset(self, name: str):
        a, b = VIEW_PRESETS[name]
        self.scene.projection.set_angles(a, b)
        if name == "Ізометрія":
            self.octant_combo.current(0)
        self.cb.refresh()

    def _on_toggle(self):
        for field, var in self._flag_vars.items():
            setattr(self.options, field, var.get())
        self.cb.redraw()

    def _reset_all(self):
        self.scene.reset_all()
        self.octant_combo.current(0)
        self.cb.reset_view()
        self.cb.refresh()
