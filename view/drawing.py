"""Відсікання відрізків (алгоритм Ліанга–Барські)."""

import math


def clip_segment(x0, y0, x1, y1, xmin, ymin, xmax, ymax):
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x0 - xmin), (dx, xmax - x0), (-dy, y0 - ymin), (dy, ymax - y0)):
        if p == 0:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return None
                t0 = max(t0, r)
            else:
                if r < t0:
                    return None
                t1 = min(t1, r)
    return x0 + t0 * dx, y0 + t0 * dy, x0 + t1 * dx, y0 + t1 * dy


def draw_clipped_line(canvas, x0, y0, x1, y1, rect, **kw):
    if not math.isfinite(x0 + y0 + x1 + y1):
        return
    seg = clip_segment(x0, y0, x1, y1, *rect)
    if seg is not None:
        canvas.create_line(*seg, **kw)
