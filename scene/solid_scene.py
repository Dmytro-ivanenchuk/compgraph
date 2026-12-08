"""Стан 3D-сцени: параметри гранованого тіла, евклідові перетворення та проєкція (без tkinter)."""

from core.matrix import Matrix4x4
from core.point import Point3D
from core.projection import IsometricProjection
from geometry.mesh import Polyhedron3D
from geometry.star_prism import StarPrismParams, build_star_prism


class SolidScene:
    """
    Керує геометрією гранованого тіла, його евклідовими перетвореннями навколо
    власної внутрішньої точки (центру мас) та параметрами ізометричної проєкції на z = 0.
    """

    def __init__(self):
        self.default_params = StarPrismParams()
        self.params = self.default_params.copy()
        self.mesh: Polyhedron3D = build_star_prism(self.params)

        # Накопичені евклідові перетворення тіла
        self.tx = 0.0
        self.ty = 0.0
        self.tz = 0.0
        self.rot_matrix = Matrix4x4.identity()
        self.rot_angles_total = [0.0, 0.0, 0.0]  # сумарні кути для довідки

        # Метод 9: Ізометрія на площину z = 0
        self.projection = IsometricProjection()
        self.axis_length = 230.0

    # ------------------------------------------------------------------
    # Геометричні параметри тіла
    # ------------------------------------------------------------------
    def rebuild_mesh(self):
        self.mesh = build_star_prism(self.params)

    def set_params(
        self,
        outer_radius: float | None = None,
        inner_radius: float | None = None,
        height: float | None = None,
        top_scale: float | None = None,
        rays: int | None = None,
    ):
        if outer_radius is not None:
            self.params.outer_radius = float(outer_radius)
        if inner_radius is not None:
            self.params.inner_radius = float(inner_radius)
        if height is not None:
            self.params.height = float(height)
        if top_scale is not None:
            self.params.top_scale = float(top_scale)
        if rays is not None:
            self.params.rays = int(rays)
        self.rebuild_mesh()

    # ------------------------------------------------------------------
    # Евклідові перетворення (зсув + обертання навколо власного центру)
    # ------------------------------------------------------------------
    def apply_euclidean(
        self,
        dx: float = 0.0,
        dy: float = 0.0,
        dz: float = 0.0,
        rx_deg: float = 0.0,
        ry_deg: float = 0.0,
        rz_deg: float = 0.0,
    ):
        """
        Застосовує зсув на (dx, dy, dz) та обертання на (rx, ry, rz) навколо
        власної внутрішньої точки (центру мас) фігури.
        """
        self.tx += float(dx)
        self.ty += float(dy)
        self.tz += float(dz)

        if abs(rx_deg) > 1e-12 or abs(ry_deg) > 1e-12 or abs(rz_deg) > 1e-12:
            d_rot = Matrix4x4.rotation_xyz(rx_deg, ry_deg, rz_deg)
            self.rot_matrix = self.rot_matrix.multiply(d_rot)
            self.rot_angles_total[0] = (self.rot_angles_total[0] + rx_deg) % 360.0
            self.rot_angles_total[1] = (self.rot_angles_total[1] + ry_deg) % 360.0
            self.rot_angles_total[2] = (self.rot_angles_total[2] + rz_deg) % 360.0

    def model_matrix(self) -> Matrix4x4:
        """
        Матриця евклідового перетворення тіла:
            M_model = T(-cx, -cy, -cz) * R_orient * T(cx + tx, cy + ty, cz + tz)
        Гарантує обертання строго навколо внутрішнього центру фігури pivot.
        """
        cx, cy, cz = self.mesh.pivot.x, self.mesh.pivot.y, self.mesh.pivot.z
        to_pivot = Matrix4x4.translation(-cx, -cy, -cz)
        back_and_shift = Matrix4x4.translation(cx + self.tx, cy + self.ty, cz + self.tz)
        return to_pivot.multiply(self.rot_matrix).multiply(back_and_shift)

    def projection_matrix(self) -> Matrix4x4:
        return self.projection.matrix()

    def full_matrix(self) -> Matrix4x4:
        """Повна матриця конвеєра: локальні координати -> світ -> проєкція на z = 0."""
        return self.model_matrix().multiply(self.projection_matrix())

    def pivot_world(self) -> Point3D:
        """Світові координати внутрішньої точки обертання фігури."""
        return self.model_matrix().transform_point(self.mesh.pivot)

    # ------------------------------------------------------------------
    # Скидання стану
    # ------------------------------------------------------------------
    def reset_transform(self):
        self.tx = 0.0
        self.ty = 0.0
        self.tz = 0.0
        self.rot_matrix = Matrix4x4.identity()
        self.rot_angles_total = [0.0, 0.0, 0.0]

    def reset_all(self):
        self.params = self.default_params.copy()
        self.rebuild_mesh()
        self.reset_transform()
        self.projection.reset_isometric()
