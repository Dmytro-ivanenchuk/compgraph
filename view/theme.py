"""Кольори, шрифти та кроки сітки."""

BG = "#ffffff"
GRID_MINOR = "#efefef"
GRID_MAJOR = "#d2d2d2"
AXIS = "#202020"
TEXT = "#555555"

CURVE = "#1565c0"
CURVE_ACTIVE = "#0d47a1"
POLYGON = "#9e9e9e"
POLYGON_ACTIVE = "#ef6c00"

KNOT_SMOOTH = "#d32f2f"     # Вузлова точка (гладкість 1-го порядку)
KNOT_BREAK = "#ff8f00"      # Точка зламу (без гладкості, ромб)
HANDLE = "#2e7d32"          # Реперні точки B, C
ENDPOINT = "#111111"        # Вільні кінцеві точки A, D
TANGENT = "#e57373"         # Лінія спільної дотичної у вузловій точці
SELECTED_RING = "#1565c0"   # Зовнішнє кільце активної точки
CENTER = "#d32f2f"

FONT = ("Arial", 9)
FONT_AXIS = ("Arial", 12, "bold")
FONT_POINT = ("Arial", 8, "bold")

NICE_STEPS = (0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000)
