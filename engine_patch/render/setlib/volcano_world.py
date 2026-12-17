"""volcano_world: a town built on the slopes of a smoking volcano (saved set; Lumo 2026-12-18).

Dark ash ground with glowing lava cracks, stone houses behind the actors (-y); the middle house glows red (the
house the volcano 'picked'); the volcano itself towers behind the town with a lava-bright crater and lava rivers."""
import math
import os
import sys

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shapes import sphere, cyl  # noqa: E402

RED_HOUSE = (0.0, -20.0)


def build(rng, lk):
    ash = _noise_mat("vw_ash", "#3a3230", "#5a4d48", scale=12.0, rough=0.95, bump=0.35, detail=6, speck="#241e1c")
    plane("vw_ash", -900, -900, 900, 900, 0.0, ash)
    lava = emit_mat("vw_lava", "#ff5a1f", 4.0)
    lava2 = emit_mat("vw_lava2", "#ffb02e", 6.0)
    road = _noise_mat("vw_road", "#6b5e57", "#7d6f67", scale=30.0, rough=0.9, bump=0.1)
    G = Batch("vw_ground")
    G.box((0, 0.5, 0.03), (120.0, 9.0, 0.06), road)
    G.build()
    C = Batch("vw_cracks")
    for k in range(22):                                               # thin glowing cracks in the ground, off stage
        x, y = rng.uniform(-80, 80), rng.uniform(-70, 40)
        if abs(x) < 24 and -8 < y < 10:
            continue
        C.box((x, y, 0.02), (rng.uniform(3, 9), 0.25, 0.04), lava, yaw=rng.uniform(0, 180))
    C.build()
    stone, roof, door = mat("vw_stone", "#7a6f6a", 0.9), mat("vw_roof", "#3b2f2b", 0.85), mat("vw_door", "#2a1f1a", 0.9)
    win = emit_mat("vw_window", "#ffc46b", 2.2)
    red = emit_mat("vw_red", "#ff2a12", 5.0)
    H = Batch("vw_houses")
    houses = [(-18.0, -16.0), RED_HOUSE, (18.0, -17.0), (-36.0, -28.0), (36.0, -30.0), (-12.0, -40.0), (14.0, -44.0), (-52.0, -12.0), (54.0, -14.0)]
    for (x, y) in houses:
        w, d, h = rng.uniform(8, 10), rng.uniform(7, 9), rng.uniform(5.5, 7)
        picked = (x, y) == RED_HOUSE
        H.box((x, y, h / 2), (w, d, h), stone)
        H.box((x, y, h + 0.5), (w + 1.0, d + 1.0, 1.0), roof)
        H.box((x, y + d / 2 + 0.05, 1.8), (1.8, 0.1, 3.4), door)
        for s in (-1, 1):
            H.box((x + s * w * 0.3, y + d / 2 + 0.06, 3.4), (1.6, 0.1, 1.4), red if picked else win)
        if picked:
            H.box((x, y + d / 2 + 0.12, h - 0.4), (w, 0.12, 0.35), red)     # glowing trim: the picked house
    H.build()
    S.point((RED_HOUSE[0], RED_HOUSE[1] + 7.0, 4.0), "#ff3a1a", energy=2500.0, radius=2.0)
    # the volcano: a huge cone with a glowing crater and lava rivers down the side facing town
    rock = mat("vw_rock", "#4a3b35", 0.95)
    V = Batch("vw_volcano")
    V.cone((0.0, -330.0, 0.0), 260.0, 46.0, 170.0, rock, sides=28)
    V.build()
    cyl("vw_crater", (0.0, -330.0, 170.2), 40.0, 0.6, lava2, verts=32)
    L = Batch("vw_rivers")
    for k, ox in enumerate((-30.0, 6.0, 34.0)):
        for j in range(48):                                           # small overlapping blocks hugging the slope
            u = j / 48.0
            z = 168.0 * (1 - u)
            r = 260.0 - 214.0 * z / 170.0                             # cone radius at this height
            L.box((ox * (r / 260.0), -330.0 + r - 1.5, z), (3.0 + u * 4, 8.0, 6.0), lava, yaw=0)
    L.build()
    S.point((0.0, -300.0, 190.0), "#ff6a2a", energy=400000.0, radius=30.0)
    # smoke column
    smoke = mat("vw_smoke", "#4a4544", 1.0)
    for k in range(7):
        sphere("vw_smoke%d" % k, (rng.uniform(-14, 14) + k * 4, -330.0 + rng.uniform(-10, 10), 200.0 + k * 26), 26.0 + k * 6, smoke, seg=16, ring=8)
