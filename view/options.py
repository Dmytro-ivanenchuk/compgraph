"""Прапорці відображення 3D-сцени."""

from dataclasses import dataclass


@dataclass
class DisplayOptions:
    axes: bool = True            # 3D координатні осі Ox, Oy, Oz
    pivot: bool = True           # внутрішня точка обертання фігури
    vertices: bool = False       # маркери вершин гранованого тіла
    color_ref_edges: bool = True # кольорові опорні ребра для наочності обертання
    grid: bool = True            # фонова 2D-сітка


OPTION_LABELS = (
    ("axes", "Осі X, Y, Z"),
    ("pivot", "Центр фігури C"),
    ("color_ref_edges", "Опорні ребра"),
    ("vertices", "Вершини"),
    ("grid", "Фонова сітка"),
)
