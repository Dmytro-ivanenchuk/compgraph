"""Анімація зміни геометричного параметра гранованого тіла одночасно зі зсувом/обертанням."""

from services.errors import ValidationError

ANIMATABLE_PARAMS: dict[str, tuple[str, float, float]] = {
    "height": ("Висота H", 10.0, 350.0),
    "outer_radius": ("Зовнішній радіус R_зовн", 20.0, 220.0),
    "inner_radius": ("Внутрішній радіус R_внутр", 5.0, 180.0),
    "top_scale": ("Верхній масштаб k_верх", 0.1, 2.0),
}


class SolidAnimator:
    def __init__(self):
        self.param_key = "height"
        self.min_val = 40.0
        self.max_val = 190.0
        self.param_step = 3.0
        self.dx = 0.0
        self.dy = 0.0
        self.dz = 0.0
        self.rx = 0.0
        self.ry = 2.5
        self.rz = 0.0
        self._dir = 1

    def configure(
        self,
        param_key: str,
        min_val: float,
        max_val: float,
        param_step: float,
        dx: float,
        dy: float,
        dz: float,
        rx: float,
        ry: float,
        rz: float,
    ):
        if param_key not in ANIMATABLE_PARAMS:
            raise ValidationError("Невідомий параметр для анімації")
        label, lo, hi = ANIMATABLE_PARAMS[param_key]
        if not (lo <= min_val < max_val <= hi):
            raise ValidationError(f"{label}: очікується {lo} <= Min < Max <= {hi}")
        if param_step <= 0 or param_step > (max_val - min_val):
            raise ValidationError("Крок параметра має бути додатним і не більшим за (Max - Min)")

        self.param_key = param_key
        self.min_val = float(min_val)
        self.max_val = float(max_val)
        self.param_step = float(param_step)
        self.dx, self.dy, self.dz = float(dx), float(dy), float(dz)
        self.rx, self.ry, self.rz = float(rx), float(ry), float(rz)

    def advance(self, scene):
        """Один кадр: осциляція параметра в [min_val, max_val] + просторовий рух/обертання."""
        cur = float(getattr(scene.params, self.param_key))
        nxt = cur + self._dir * self.param_step
        if nxt >= self.max_val:
            nxt, self._dir = self.max_val, -1
        elif nxt <= self.min_val:
            nxt, self._dir = self.min_val, 1

        # Корекція обмеження inner_radius < outer_radius
        setattr(scene.params, self.param_key, nxt)
        if scene.params.inner_radius >= scene.params.outer_radius - 2.0:
            if self.param_key == "outer_radius":
                scene.params.inner_radius = max(5.0, scene.params.outer_radius * 0.45)
            elif self.param_key == "inner_radius":
                scene.params.inner_radius = scene.params.outer_radius - 2.0

        scene.rebuild_mesh()
        scene.apply_euclidean(self.dx, self.dy, self.dz, self.rx, self.ry, self.rz)
