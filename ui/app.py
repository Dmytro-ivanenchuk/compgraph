"""Головне вікно застосунку ЛР №5 (Варіант 5: Ізометрія на площину z = 0)."""

import tkinter as tk
from tkinter import ttk

from scene.solid_scene import SolidScene
from services.report import SolidReport
from ui.canvas_view import CanvasView
from ui.panels.animation_panel import AnimationPanel
from ui.panels.base import Callbacks
from ui.panels.figure_panel import FigurePanel
from ui.panels.info_panel import InfoPanel
from ui.panels.transform_panel import TransformPanel
from view.options import DisplayOptions

HINT = "ПКМ + рух — панорама   |   колесо миші — масштаб   |   Метод 9: Ізометрія на площину z = 0"


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Лабораторна робота №5 — Варіант 5 (Метод 9: Ізометрія на площину z = 0)")
        root.geometry("1300x880")
        root.minsize(980, 720)

        self.scene = SolidScene()
        self.options = DisplayOptions()
        self.report = SolidReport(self.scene)

        left = ttk.Frame(root, padding=6)
        left.pack(side="left", fill="y")
        right = ttk.Frame(root)
        right.pack(side="left", fill="both", expand=True)

        self.canvas = CanvasView(right, self.scene, self.options, on_hover=self._on_hover)
        self.canvas.pack(fill="both", expand=True)
        self.status = ttk.Label(right, anchor="w", padding=(8, 3))
        self.status.pack(fill="x")

        cb = Callbacks(
            refresh=self.refresh,
            redraw=self.canvas.request_redraw,
            status=self.set_status,
            reset_view=self.canvas.reset_view,
        )
        nb = ttk.Notebook(left)
        nb.pack(fill="x")

        self.figure_panel = FigurePanel(nb, self.scene, self.options, cb)
        self.transform_panel = TransformPanel(nb, self.scene, cb)
        self.animation_panel = AnimationPanel(nb, self.scene, cb)

        nb.add(self.figure_panel, text="Фігура / Проєкція")
        nb.add(self.transform_panel, text="Перетворення")
        nb.add(self.animation_panel, text="Анімація")

        self.info_panel = InfoPanel(left)
        self.info_panel.pack(fill="both", expand=True, pady=(6, 0))

        self.set_status()
        self.refresh()

    def refresh(self):
        self.figure_panel.sync_from_scene()
        self.info_panel.show(self.report.text())
        self.canvas.request_redraw()

    def set_status(self, text=None):
        self.status.config(text=f"{text}     {HINT}" if text else HINT)

    def _on_hover(self, x, y):
        self.set_status(f"x' = {x:.1f},  y' = {y:.1f}")
