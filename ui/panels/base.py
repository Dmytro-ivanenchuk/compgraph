"""Базова панель керування."""

from dataclasses import dataclass
from tkinter import ttk
from typing import Callable

from services.errors import ValidationError


@dataclass
class Callbacks:
    refresh: Callable[[], None]
    redraw: Callable[[], None]
    status: Callable[[str], None]
    reset_view: Callable[[], None]


class Panel(ttk.Frame):
    def __init__(self, parent, scene, callbacks: Callbacks):
        super().__init__(parent, padding=6)
        self.scene = scene
        self.cb = callbacks

    def guarded(self, fn):
        def run():
            try:
                fn()
            except ValidationError as e:
                self.cb.status(str(e))
            except ValueError:
                self.cb.status("Помилка: введіть коректні числові значення")
        return run
