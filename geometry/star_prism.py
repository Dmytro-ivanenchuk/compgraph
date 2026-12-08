"""
Параметрична генерація гранованого тіла: N-променева зіркова призма / зрізана піраміда.

Параметри, що змінюються користувачем:
  - outer_radius (R_зовн): зовнішній радіус променів основи;
  - inner_radius (R_внутр): внутрішній радіус западин;
  - height (H): висота тіла вздовж осі Oy;
  - top_scale (k_верх): коефіцієнт масштабування верхньої основи (1.0 = призма, <1.0 = зрізана піраміда);
  - rays (N): кількість променів зірки (5..10).
"""

from dataclasses import dataclass
import math

from core.point import Point3D
from geometry.mesh import Edge, Polyhedron3D


@dataclass
class StarPrismParams:
    outer_radius: float = 95.0
    inner_radius: float = 42.0
    height: float = 100.0
    top_scale: float = 1.0
    rays: int = 5

    def copy(self) -> "StarPrismParams":
        return StarPrismParams(
            outer_radius=self.outer_radius,
            inner_radius=self.inner_radius,
            height=self.height,
            top_scale=self.top_scale,
            rays=self.rays,
        )


def build_star_prism(params: StarPrismParams) -> Polyhedron3D:
    """
    Будує каркас зіркової призми / зрізаної піраміди у площині XZ (основа y=0, верх y=H).
    Кількість вершин: 4*N, ребер: 6*N, граней: 2*N + 2. Складність: O(N).
    """
    n_rays = max(3, int(params.rays))
    n_ring = 2 * n_rays
    h = float(params.height)
    r_out = float(params.outer_radius)
    r_in = float(params.inner_radius)
    k_top = float(params.top_scale)

    bottom_verts: list[Point3D] = []
    top_verts: list[Point3D] = []

    for i in range(n_ring):
        # Кут починається з -pi/2, щоб перший промінь орієнтувався симетрично
        angle = -math.pi / 2.0 + i * math.pi / n_rays
        r = r_out if i % 2 == 0 else r_in
        x = r * math.cos(angle)
        z = r * math.sin(angle)
        bottom_verts.append(Point3D(x, 0.0, z))
        top_verts.append(Point3D(x * k_top, h, z * k_top))

    vertices = bottom_verts + top_verts
    edges: list[Edge] = []

    # Ребра нижньої основи (y = 0)
    for i in range(n_ring):
        edges.append(Edge(i, (i + 1) % n_ring, role="normal"))

    # Ребра верхньої основи (y = H)
    for i in range(n_ring):
        edges.append(Edge(n_ring + i, n_ring + (i + 1) % n_ring, role="normal"))

    # Бічні ребра (два опорні ребра виділено кольорами для наочності обертання)
    for i in range(n_ring):
        if i == 0:
            role = "ref_a"
        elif i == 2:
            role = "ref_b"
        else:
            role = "normal"
        edges.append(Edge(i, n_ring + i, role=role))

    pivot = Point3D(0.0, h / 2.0, 0.0)
    title = f"{n_rays}-променева зіркова призма"
    return Polyhedron3D(title, vertices, edges, pivot)
