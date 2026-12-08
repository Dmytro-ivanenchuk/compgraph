"""Вкладка «Контур»: відображення, гладкість 1-го порядку (вузол/злам), координати та ваги wA..wD."""

import tkinter as tk
from tkinter import ttk

from contours.joint import SMOOTHNESS_LABELS, SmoothnessMode
from contours.segment import POINT_NAMES, WEIGHT_RANGE
from services.errors import ValidationError
from ui.forms import NumberForm, action_button
from ui.panels.base import Panel
from view.options import OPTION_LABELS


class ContourPanel(Panel):
    W_RESOLUTION = 0.05

    def __init__(self, parent, scene, options, callbacks):
        super().__init__(parent, scene, callbacks)
        self.options = options
        self._flag_vars = {}
        self._w_scales = []
        self._syncing = False
        self._mode_order = [SmoothnessMode.G1, SmoothnessMode.C1]
        self._build()

    def _build(self):
        lf = ttk.LabelFrame(self, text="Відображення", padding=5)
        lf.pack(fill="x")
        for i, (field, label) in enumerate(OPTION_LABELS):
            var = tk.BooleanVar(value=getattr(self.options, field))
            self._flag_vars[field] = var
            ttk.Checkbutton(lf, text=label, variable=var, command=self._on_toggle).grid(
                row=i // 2, column=i % 2, sticky="w", padx=(0, 8)
            )

        self._weld_var = tk.BooleanVar(value=self.scene.weld_endpoints)
        ttk.Checkbutton(
            lf, text="Склеювати суміжні вершини A/D",
            variable=self._weld_var, command=self._on_weld,
        ).grid(row=(len(OPTION_LABELS) + 1) // 2, column=0, columnspan=2, sticky="w", pady=(2, 0))

        lf = ttk.LabelFrame(self, text="Гладкість 1-го порядку (2×ЛКМ на стику)", padding=5)
        lf.pack(fill="x", pady=(6, 0))

        ttk.Label(lf, text="Умова").grid(row=0, column=0, sticky="w")
        mode_labels = [SMOOTHNESS_LABELS[m] for m in self._mode_order]
        self.mode_combo = ttk.Combobox(lf, values=mode_labels, state="readonly", width=24)
        self.mode_combo.current(self._mode_order.index(self.scene.smoothness_mode))
        self.mode_combo.grid(row=0, column=1, sticky="ew", pady=1)
        self.mode_combo.bind("<<ComboboxSelected>>", self._on_mode_change)

        ttk.Label(lf, text="Стик").grid(row=1, column=0, sticky="w")
        self.joint_combo = ttk.Combobox(lf, values=[], state="readonly", width=24)
        self.joint_combo.grid(row=1, column=1, sticky="ew", pady=1)
        self.joint_combo.bind("<<ComboboxSelected>>", self._on_joint_select)

        self._joint_smooth_var = tk.BooleanVar(value=True)
        self.joint_smooth_chk = ttk.Checkbutton(
            lf,
            text="Вузлова точка (інакше — точка зламу)",
            variable=self._joint_smooth_var,
            command=self._on_joint_smooth_toggle,
        )
        self.joint_smooth_chk.grid(row=2, column=0, columnspan=2, sticky="w", pady=(2, 2))

        j_btns = ttk.Frame(lf)
        j_btns.grid(row=3, column=0, columnspan=2, sticky="ew")
        ttk.Button(j_btns, text="Усі вузлові", command=lambda: self._set_all_joints(True)).pack(
            side="left", expand=True, fill="x", padx=(0, 3)
        )
        ttk.Button(j_btns, text="Усі злами", command=lambda: self._set_all_joints(False)).pack(
            side="left", expand=True, fill="x", padx=(3, 0)
        )

        lf = ttk.LabelFrame(self, text="Точка сегмента (або тягніть ЛКМ)", padding=5)
        lf.pack(fill="x", pady=(6, 0))
        ttk.Label(lf, text="Сегмент").grid(row=0, column=0, sticky="w")
        names = [seg.name for seg in self.scene.base_contour.segments]
        self.seg_combo = ttk.Combobox(lf, values=names, state="readonly", width=22)
        self.seg_combo.current(self.scene.selected_seg)
        self.seg_combo.grid(row=0, column=1, columnspan=2, sticky="ew", pady=1)
        self.seg_combo.bind("<<ComboboxSelected>>", self._on_seg_change)

        ttk.Label(lf, text="Точка").grid(row=1, column=0, sticky="w")
        self.pt_combo = ttk.Combobox(lf, values=list(POINT_NAMES), state="readonly", width=8)
        self.pt_combo.current(self.scene.selected_pt)
        self.pt_combo.grid(row=1, column=1, sticky="w", pady=1)
        self.pt_combo.bind("<<ComboboxSelected>>", self._on_pt_change)

        self.pt_form = NumberForm(lf)
        self.pt_form.row(2, "Коорд. (x, y)", [("px", 0.0), ("py", 0.0)])
        action_button(lf, 3, "Застосувати координати", self.guarded(self._apply_point), span=3)

        lf = ttk.LabelFrame(self, text="Ваги сегмента (wA, wB, wC, wD)", padding=5)
        lf.pack(fill="x", pady=(6, 0))
        w_min, w_max = WEIGHT_RANGE
        for idx, pname in enumerate(POINT_NAMES):
            ttk.Label(lf, text=f"w{pname}").grid(row=idx, column=0, sticky="sw")
            sc = tk.Scale(
                lf, from_=w_min, to=w_max, resolution=self.W_RESOLUTION,
                orient="horizontal", length=210, width=10,
                command=lambda val, i=idx: self._on_weight(i, val),
            )
            sc.grid(row=idx, column=1, sticky="ew")
            self._w_scales.append(sc)

        row_btns = ttk.Frame(self)
        row_btns.pack(fill="x", pady=(6, 0))
        ttk.Button(row_btns, text="Ваги = 1 (Безьє)", command=self._reset_weights).pack(
            side="left", expand=True, fill="x", padx=(0, 3)
        )
        ttk.Button(row_btns, text="Скинути контур", command=self._reset_contour).pack(
            side="left", expand=True, fill="x", padx=(3, 0)
        )

    def _joint_labels(self, contour) -> list[str]:
        labels = []
        for idx, j in enumerate(contour.joints):
            tag = "Вузол" if j.smooth else "Злам"
            labels.append(
                f"#{idx + 1}: С{j.seg_a + 1}({POINT_NAMES[j.end_a]})↔"
                f"С{j.seg_b + 1}({POINT_NAMES[j.end_b]}) [{tag}]"
            )
        return labels

    def sync_from_scene(self):
        self._syncing = True
        try:
            contour = self.scene.active_contour()
            self.seg_combo.current(self.scene.selected_seg)
            self.pt_combo.current(self.scene.selected_pt)
            self.mode_combo.current(self._mode_order.index(self.scene.smoothness_mode))

            j_labels = self._joint_labels(contour)
            self.joint_combo["values"] = j_labels
            if j_labels:
                active_j = self.scene.active_joint_index()
                if active_j is None:
                    cur = self.joint_combo.current()
                    active_j = cur if 0 <= cur < len(j_labels) else 0
                self.joint_combo.current(active_j)
                self._joint_smooth_var.set(contour.joints[active_j].smooth)
                self.joint_smooth_chk.state(["!disabled"])
            else:
                self.joint_combo.set("")
                self.joint_smooth_chk.state(["disabled"])

            seg = self.scene.current_segment()
            pt = seg.points[self.scene.selected_pt]
            self.pt_form.set("px", f"{pt.x:.2f}")
            self.pt_form.set("py", f"{pt.y:.2f}")
            for sc, w in zip(self._w_scales, seg.weights):
                if abs(sc.get() - w) > self.W_RESOLUTION / 2 + 1e-9:
                    sc.set(w)
        finally:
            self._syncing = False

    def _on_toggle(self):
        for field, var in self._flag_vars.items():
            setattr(self.options, field, var.get())
        self.cb.redraw()

    def _on_weld(self):
        self.scene.weld_endpoints = self._weld_var.get()

    def _on_mode_change(self, _event=None):
        if self._syncing:
            return
        idx = self.mode_combo.current()
        if 0 <= idx < len(self._mode_order):
            self.scene.set_smoothness_mode(self._mode_order[idx])
            self.cb.refresh()

    def _on_joint_select(self, _event=None):
        if self._syncing:
            return
        j_idx = self.joint_combo.current()
        contour = self.scene.active_contour()
        if 0 <= j_idx < len(contour.joints):
            j = contour.joints[j_idx]
            self.scene.select(j.seg_a, j.end_a)
            self.cb.refresh()

    def _on_joint_smooth_toggle(self):
        if self._syncing:
            return
        j_idx = self.joint_combo.current()
        if j_idx >= 0:
            self.scene.set_joint_smooth(j_idx, self._joint_smooth_var.get())
            self.cb.refresh()

    def _set_all_joints(self, smooth: bool):
        self.scene.set_all_joints_smooth(smooth)
        self.cb.refresh()

    def _on_seg_change(self, _event=None):
        self.scene.select(self.seg_combo.current(), self.scene.selected_pt)
        self.cb.refresh()

    def _on_pt_change(self, _event=None):
        self.scene.select(self.scene.selected_seg, self.pt_combo.current())
        self.cb.refresh()

    def _apply_point(self):
        x, y = self.pt_form.get_all("px", "py")
        self.scene.move_control_point(self.scene.selected_seg, self.scene.selected_pt, x, y)
        self.cb.refresh()

    def _on_weight(self, idx: int, value):
        if self._syncing:
            return
        w = float(value)
        w_min, w_max = WEIGHT_RANGE
        if not (w_min <= w <= w_max):
            raise ValidationError(f"Вага має бути в межах [{w_min}; {w_max}]")
        weights = list(self.scene.current_segment().weights)
        weights[idx] = w
        self.scene.set_segment_weights(self.scene.selected_seg, weights)
        self.cb.refresh()

    def _reset_weights(self):
        self.scene.reset_weights()
        self.cb.refresh()

    def _reset_contour(self):
        self.scene.reset_contour()
        self.cb.refresh()
