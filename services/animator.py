"""Анімація морфінгу: плавний перехід початкового контуру в іншу фігуру (без tkinter)."""

from services.errors import ValidationError


class MorphAnimator:
    def __init__(self):
        self.step = 0.02
        self._dir = 1

    def configure(self, step: float):
        if not (0.002 <= step <= 0.25):
            raise ValidationError("Анімація: крок α має бути в межах [0.002; 0.25]")
        self.step = step

    def advance(self, scene):
        """Один кадр: змінює параметр морфінгу α у межах [0; 1] туди й назад."""
        alpha = scene.morph_alpha + self._dir * self.step
        if alpha >= 1.0:
            alpha, self._dir = 1.0, -1
        elif alpha <= 0.0:
            alpha, self._dir = 0.0, 1
        scene.set_morph(alpha)
