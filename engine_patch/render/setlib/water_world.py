"""water_world: a town of boats tied together on an endless sea (saved set; Lumo 2026-12-18).

The actors stand on a wide wooden deck (top at z 0) that floats on the sea; houseboats tied in a long line behind
them (-y) and to the sides, ropes between them, open water to the horizon."""
import math
import os
import sys

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shapes import sphere, cyl  # noqa: E402


def build(rng, lk):
    sea = _noise_mat("ww_sea", "#1f6fa8", "#3a9fd0", scale=6.0, rough=0.12, bump=0.5, detail=4)
    plane("ww_sea", -1200, -1200, 1200, 1200, -0.9, sea)
    deck, plank, dark = mat("ww_deck", "#a0703f", 0.75), mat("ww_plank", "#7a522b", 0.8), mat("ww_dark", "#4a3018", 0.85)
    D = Batch("ww_deck")
    D.box((0, 0, -0.45), (46.0, 16.0, 0.9), deck)                    # the deck the actors stand on
    for k in range(-22, 23, 2):
        D.box((k, 0, 0.005), (0.08, 16.0, 0.02), plank)               # plank seams
    for sx in (-23.2, 23.2):
        D.box((sx, 0, 0.3), (0.4, 16.0, 0.6), dark)                   # rails
    D.box((0, -8.2, 0.3), (46.0, 0.4, 0.6), dark)
    D.build()
    hulls = [mat("ww_hull%d" % k, c, 0.6) for k, c in enumerate(("#c0392b", "#2e86ab", "#f2c14e", "#27ae60", "#8e44ad", "#e67e22"))]
    wall, roof = mat("ww_wall", "#f4ecd8", 0.8), mat("ww_roof", "#6d4c41", 0.8)
    glow = emit_mat("ww_window", "#ffcf7a", 2.0)
    rope = mat("ww_rope", "#d9c08a", 0.9)
    H = Batch("ww_boats")
    boats = []
    for k in range(-5, 6):                                            # the line of houseboats behind the deck
        boats.append((k * 15.0, -20.0 - (k % 2) * 2.0, 0))
    for k in range(-3, 4):
        boats.append((k * 18.0 + 6, -44.0, 0))
    for x in (-40.0, 40.0):
        boats.append((x, 2.0, 90))
    for k, (x, y, yaw) in enumerate(boats):
        w, d = (12.0, 7.0) if yaw == 0 else (7.0, 12.0)
        H.box((x, y, -0.4), (w, d, 2.2), hulls[k % len(hulls)])
        H.box((x, y, 2.4), (w * 0.6, d * 0.6, 3.6), wall)
        H.box((x, y, 4.6), (w * 0.7, d * 0.7, 0.6), roof)
        H.box((x + (w * 0.3 + 0.05 if yaw else 0), y + (0 if yaw else d * 0.3 + 0.05), 2.6), (1.3 if not yaw else 0.1, 0.1 if not yaw else 1.3, 1.2), glow)
    for k in range(-5, 5):                                            # ropes between neighbours
        x0, x1 = k * 15.0 + 6, (k + 1) * 15.0 - 6
        H.box(((x0 + x1) / 2, -20.0, 0.9), (x1 - x0, 0.15, 0.15), rope)
    for x in (-8.0, 8.0):                                             # deck tied to the line
        H.box((x, -14.0, 0.5), (0.15, 12.0, 0.15), rope)
    H.build()
    # a few far boats on the horizon
    F = Batch("ww_far")
    for k in range(14):
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(120, 300)
        x, y = d * math.cos(a), d * math.sin(a)
        if y > 0 and abs(x) < 40 + 0.4 * y:
            continue
        F.box((x, y, 0.2), (10.0, 5.0, 2.0), hulls[k % len(hulls)])
        F.box((x, y, 2.4), (5.0, 3.0, 3.0), wall)
    F.build()
