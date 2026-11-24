"""Параметри відображення сцени."""

from dataclasses import dataclass


@dataclass
class DisplayOptions:
    polygon: bool = True        # характеристичний багатокутник і реперні точки
    highlight_seg: bool = True  # підсвітити вибраний сегмент
    labels: bool = True         # підписи точок A, B, C, D вибраного сегмента
    grid: bool = True           # координатна сітка та осі


OPTION_LABELS = (
    ("polygon", "Характеристичний полігон"),
    ("highlight_seg", "Підсвітити сегмент"),
    ("labels", "Підписи A, B, C, D"),
    ("grid", "Сітка та осі"),
)
