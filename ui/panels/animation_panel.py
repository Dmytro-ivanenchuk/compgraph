"""Вкладка «Анімація»: зміна параметра тіла у [Min, Max] + зсув/обертання на кожному кадрі."""

from tkinter import ttk

from services.animator import ANIMATABLE_PARAMS, SolidAnimator
from services.errors import ValidationError
from ui.forms import NumberForm
from ui.panels.base import Panel


class AnimationPanel(Panel):
    def __init__(self, parent, scene, callbacks):
        super().__init__(parent, scene, callbacks)
        self.animator = SolidAnimator()
        self._param_keys = list(ANIMATABLE_PARAMS.keys())
        self._job = None
        self._interval = 25
        self._build()

    def _build(self):
        lf = ttk.LabelFrame(self, text="Параметр гранованого тіла", padding=6)
        lf.pack(fill="x")

        ttk.Label(lf, text="Параметр").grid(row=0, column=0, sticky="w", pady=2)
        labels = [ANIMATABLE_PARAMS[k][0] for k in self._param_keys]
        self.param_combo = ttk.Combobox(lf, values=labels, state="readonly", width=22)
        self.param_combo.current(0)
        self.param_combo.grid(row=0, column=1, columnspan=2, sticky="ew", pady=2)
        self.param_combo.bind("<<ComboboxSelected>>", self._on_param_select)

        self.p_form = NumberForm(lf)
        self.p_form.row(1, "Min / Max", [("min_v", 40.0), ("max_v", 190.0)])
        self.p_form.row(2, "Крок / Кадр(мс)", [("step", 3.0), ("ms", 25)])

        lf = ttk.LabelFrame(self, text="Зсув та обертання за 1 кадр", padding=6)
        lf.pack(fill="x", pady=(6, 0))
        self.m_form = NumberForm(lf)
        self.m_form.row(0, "dX / dY / dZ", [("dx", 0.0), ("dy", 0.0), ("dz", 0.0)], width=6)
        self.m_form.row(1, "rX / rY / rZ (°)", [("rx", 0.0), ("ry", 2.5), ("rz", 0.0)], width=6)

        self.button = ttk.Button(self, text="▶ Старт анімації", command=self.guarded(self.toggle))
        self.button.pack(fill="x", pady=(8, 0))

    @property
    def running(self) -> bool:
        return self._job is not None

    def _on_param_select(self, _event=None):
        key = self._param_keys[self.param_combo.current()]
        defaults = {
            "height": (40.0, 190.0, 3.0),
            "outer_radius": (60.0, 135.0, 1.5),
            "inner_radius": (20.0, 65.0, 1.0),
            "top_scale": (0.35, 1.30, 0.02),
        }
        mn, mx, st = defaults[key]
        self.p_form.set("min_v", mn)
        self.p_form.set("max_v", mx)
        self.p_form.set("step", st)

    def toggle(self):
        if self.running:
            self.stop()
        else:
            self.start()

    def start(self):
        key = self._param_keys[self.param_combo.current()]
        min_v, max_v, step, ms = self.p_form.get_all("min_v", "max_v", "step", "ms")
        dx, dy, dz, rx, ry, rz = self.m_form.get_all("dx", "dy", "dz", "rx", "ry", "rz")
        if ms < 10:
            raise ValidationError("Інтервал кадру має бути не менше 10 мс")
        self.animator.configure(key, min_v, max_v, step, dx, dy, dz, rx, ry, rz)
        self._interval = int(ms)
        self.button.config(text="■ Стоп анімації")
        self._job = self.after(self._interval, self._tick)

    def stop(self):
        if self._job is not None:
            self.after_cancel(self._job)
            self._job = None
        self.button.config(text="▶ Старт анімації")

    def _tick(self):
        if self._job is None:
            return
        self.animator.advance(self.scene)
        self.cb.refresh()
        self._job = self.after(self._interval, self._tick)
