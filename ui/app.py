"""Головне вікно застосунку ЛР №3 (Варіант 5: Контур №26, Метод 4)."""

import tkinter as tk
from tkinter import ttk

from scene.contour_scene import ContourScene
from services.report import ContourReport
from ui.canvas_view import CanvasView
from ui.panels.animation_panel import AnimationPanel
from ui.panels.base import Callbacks
from ui.panels.contour_panel import ContourPanel
from ui.panels.info_panel import InfoPanel
from ui.panels.transform_panel import TransformPanel
from view.options import DisplayOptions

HINT = "ЛКМ на точці — тягнути   |   ЛКМ на полі — центр C   |   ПКМ — рух   |   колесо — масштаб"


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Лабораторна робота №3 — Варіант 5 (Контур №26, Метод 4)")
        root.geometry("1280x820")
        root.minsize(920, 640)

        self.scene = ContourScene()
        self.options = DisplayOptions()
        self.report = ContourReport(self.scene)

        left = ttk.Frame(root, padding=6)
        left.pack(side="left", fill="y")
        right = ttk.Frame(root)
        right.pack(side="left", fill="both", expand=True)

        self.canvas = CanvasView(
            right, self.scene, self.options,
            on_pick_center=self._on_pick_center,
            on_select_point=self._on_select_point,
            on_drag_point=self._on_drag_point,
            on_hover=self._on_hover,
        )
        self.canvas.pack(fill="both", expand=True)
        self.status = ttk.Label(right, anchor="w", padding=(8, 3))
        self.status.pack(fill="x")

        cb = Callbacks(refresh=self.refresh, redraw=self.canvas.request_redraw, status=self.set_status)
        nb = ttk.Notebook(left)
        nb.pack(fill="x")
        self.contour_panel = ContourPanel(nb, self.scene, self.options, cb)
        self.transform_panel = TransformPanel(nb, self.scene, cb)
        self.animation_panel = AnimationPanel(nb, self.scene, cb)
        nb.add(self.contour_panel, text="Контур")
        nb.add(self.transform_panel, text="Перетворення")
        nb.add(self.animation_panel, text="Анімація")

        self.info_panel = InfoPanel(left)
        self.info_panel.pack(fill="both", expand=True, pady=(8, 0))

        self.set_status()
        self.refresh()

    def refresh(self):
        self.contour_panel.sync_from_scene()
        self.animation_panel.sync_from_scene()
        self.info_panel.show(self.report.text())
        self.canvas.request_redraw()

    def set_status(self, text=None):
        self.status.config(text=f"{text}     {HINT}" if text else HINT)

    def _on_pick_center(self, x, y):
        self.scene.set_center(x, y)
        self.transform_panel.load_center()
        self.canvas.request_redraw()

    def _on_select_point(self, seg_idx, pt_idx):
        self.scene.select(seg_idx, pt_idx)
        self.refresh()

    def _on_drag_point(self, seg_idx, pt_idx, lx, ly):
        self.scene.move_control_point(seg_idx, pt_idx, lx, ly)
        self.refresh()

    def _on_hover(self, x, y):
        self.set_status(f"x = {x:.2f},  y = {y:.2f}")
