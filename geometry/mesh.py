"""Каркасне представлення 3D гранованого тіла (вершини, ребра, опорний центр)."""

from dataclasses import dataclass

from core.point import Point3D


@dataclass(frozen=True)
class Edge:
    u: int
    v: int
    role: str = "normal"  # "normal", "ref_a" (червоне ребро), "ref_b" (синє ребро)


class Polyhedron3D:
    """Зберігає геометричну модель тривимірного гранованого тіла в локальній СК."""

    def __init__(
        self,
        name: str,
        vertices: list[Point3D],
        edges: list[Edge],
        pivot: Point3D,
    ):
        self.name = name
        self.vertices = [v.copy() for v in vertices]
        self.edges = list(edges)
        self.pivot = pivot.copy()
