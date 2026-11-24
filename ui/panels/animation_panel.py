"""Вкладка «Анімація»: перехід (морфінг) контуру в іншу довільну фігуру."""

import tkinter as tk
from tkinter import ttk

from contours.presets import TARGET_FACTORIES
from services.animator import MorphAnimator
from services.errors import ValidationError
from ui.forms import NumberForm
from ui.panels.base import Panel


class AnimationPanel(Panel):
    ALPHA_RES = 0.01

    def __init__(self, parent, scene, callbacks):
        super().__init__(parent, scene, callbacks)
        self.animator = MorphAnimator()
        self._job = None
        self._interval = 20
        self._syncing = False
        self._build()

    def _build(self):
        lf = ttk.LabelFrame(self, text="Перехід у цільову фігуру", padding=6)
        lf.pack(fill="x")

        ttk.Label(lf, text="Цільова фігура").grid(row=0, column=0, sticky="w", pady=2)
        targets = list(TARGET_FACTORIES.keys())
        self.target_combo = ttk.Combobox(lf, values=targets, state="readonly", width=16)
        self.target_combo.set(self.scene.target_name)
        self.target_combo.grid(row=0, column=1, columnspan=2, sticky="ew", pady=2)
        self.target_combo.bind("<<ComboboxSelected>>", self._on_target)

        ttk.Label(lf, text="Прогрес α").grid(row=1, column=0, sticky="sw")
        self.alpha_scale = tk.Scale(
            lf, from_=0.0, to=1.0, resolution=self.ALPHA_RES,
            orient="horizontal", length=180, command=self._on_alpha,
        )
        self.alpha_scale.set(self.scene.morph_alpha)
        self.alpha_scale.grid(row=1, column=1, columnspan=2, sticky="ew")

        self.form = NumberForm(lf)
        self.form.row(2, "Крок α", [("step", 0.02)])
        self.form.row(3, "Кадр, мс", [("ms", 20)])

        self.button = ttk.Button(lf, text="▶ Старт", command=self.guarded(self.toggle))
        self.button.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(6, 0))

    @property
    def running(self) -> bool:
        return self._job is not None

    def sync_from_scene(self):
        self._syncing = True
        try:
            if abs(self.alpha_scale.get() - self.scene.morph_alpha) > self.ALPHA_RES / 2 + 1e-9:
                self.alpha_scale.set(self.scene.morph_alpha)
        finally:
            self._syncing = False

    def _on_target(self, _event=None):
        self.scene.set_target(self.target_combo.get())
        self.cb.refresh()

    def _on_alpha(self, value):
        if self._syncing:
            return
        self.scene.set_morph(float(value))
        self.cb.refresh()

    def toggle(self):
        if self.running:
            self.stop()
        else:
            self.start()

    def start(self):
        step, ms = self.form.get_all("step", "ms")
        if ms < 5:
            raise ValidationError("Анімація: кадр має бути не менше 5 мс")
        self.animator.configure(step)
        self._interval = int(ms)
        self.button.config(text="■ Стоп")
        self._job = self.after(self._interval, self._tick)

    def stop(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        self.button.config(text="▶ Старт")

    def _tick(self):
        if self._job is None:
            return
        self.animator.advance(self.scene)
        self.cb.refresh()
        self._job = self.after(self._interval, self._tick)
