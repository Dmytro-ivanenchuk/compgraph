"""Текстова панель параметрів тіла, ізометрії та матриць 4x4 (без tkinter)."""

SEP = "─" * 44


class SolidReport:
    def __init__(self, scene):
        self.scene = scene

    def text(self) -> str:
        s = self.scene
        p = s.params
        proj = s.projection
        fx, fy, fz = proj.foreshortening_factors()
        iso_mark = "ТАК (ізометрія)" if proj.is_isometric() else "НІ (загальна аксонометрія)"
        piv = s.pivot_world()

        lines = [
            "ЛР №5 — Варіант 5: Метод 9 (Ізометрія z=0)",
            f"Тіло: {s.mesh.name}",
            f"Вершин: {len(s.mesh.vertices)}, ребер: {len(s.mesh.edges)}",
            SEP,
            f"R_зовн = {p.outer_radius:.1f},  R_внутр = {p.inner_radius:.1f}",
            f"Висота H = {p.height:.1f},  k_верх = {p.top_scale:.2f}",
            f"Центр обертання C = ({piv.x:.1f}; {piv.y:.1f}; {piv.z:.1f})",
            f"Зсув t = ({s.tx:.1f}; {s.ty:.1f}; {s.tz:.1f})",
            SEP,
            f"Проєкція: α(Ox) = {proj.alpha_deg:.2f}°, β(Oy) = {proj.beta_deg:.2f}°",
            f"Спотворення: fx={fx:.3f}, fy={fy:.3f}, fz={fz:.3f}",
            f"Умова ізометрії: {iso_mark}",
            SEP,
            "Матриця проєкції M_proj (4x4):",
            repr(s.projection_matrix()),
            SEP,
            "Матриця перетворення тіла M_model (4x4):",
            repr(s.model_matrix()),
        ]
        return "\n".join(lines)
