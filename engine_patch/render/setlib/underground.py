"""underground: a town in a huge cave where nobody has seen the sky (saved set; Lumo 2026-12-18).

Packed-earth floor, rough rock walls left, right and behind (-y), a high rock ceiling (z 34) hung with a grid of
yellow lamps (the 'sky'); a few lamps broken (dark). Stone houses behind the actors. The camera side (+y) is open
(the cave continues into darkness)."""
import math
import os
import sys

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shapes import sphere, cyl  # noqa: E402

CEIL = 34.0


def build(rng, lk):
    dirt = _noise_mat("ug_dirt", "#5a4632", "#7a6046", scale=10.0, rough=0.95, bump=0.35, detail=6, speck="#3a2c1e")
    plane("ug_floor", -400, -400, 400, 400, 0.0, dirt)
    rockm = _noise_mat("ug_rock", "#4a4038", "#6b5d50", scale=6.0, rough=0.95, bump=0.6, detail=6)
    plane("ug_ceiling", -400, -400, 400, 400, CEIL, rockm)
    R = Batch("ug_walls")
    for k in range(70):                                               # rough walls of big boulders
        side = k % 3
        if side == 0:
            x, y = -70.0 + rng.uniform(-6, 6), rng.uniform(-90, 60)
        elif side == 1:
            x, y = 70.0 + rng.uniform(-6, 6), rng.uniform(-90, 60)
        else:
            x, y = rng.uniform(-75, 75), -90.0 + rng.uniform(-6, 6)
        s = rng.uniform(10, 22)
        R.cone((x, y, 0.0), s, s * 0.8, CEIL + 2, rockm, sides=7, rot=rng.uniform(0, 1))
    for k in range(26):                                               # stalactites
        x, y = rng.uniform(-60, 60), rng.uniform(-80, 40)
        R.cone((x, y, CEIL - 0.01), 0.1, 1.6, -rng.uniform(3, 8), rockm, sides=6)
    R.build()
    lamp = emit_mat("ug_lamp", "#ffd36b", 7.0)
    dead = mat("ug_dead", "#3a3530", 0.6)
    wire = mat("ug_wire", "#222222", 0.8)
    W = Batch("ug_wires")
    k = 0
    for gx in range(-60, 61, 15):
        for gy in range(-80, 41, 15):
            broken = rng.random() < 0.12
            W.box((gx, gy, CEIL - 1.5), (0.08, 0.08, 3.0), wire)
            sphere("ug_lamp%d" % k, (gx, gy, CEIL - 3.4), 1.1, dead if broken else lamp, seg=12, ring=6)
            if not broken and abs(gx) <= 30 and -50 <= gy <= 20:
                S.point((gx, gy, CEIL - 5.0), "#ffcf7a", energy=9000.0, radius=1.5)
            k += 1
    W.build()
    stone, door = mat("ug_house", "#8a7b6c", 0.9), mat("ug_door", "#3a2a1c", 0.9)
    win = emit_mat("ug_window", "#ffc46b", 2.0)
    H = Batch("ug_houses")
    for (x, y) in [(-18.0, -16.0), (0.0, -20.0), (18.0, -17.0), (-36.0, -30.0), (36.0, -32.0), (-12.0, -44.0), (14.0, -48.0)]:
        w, d, h = rng.uniform(8, 10), rng.uniform(7, 9), rng.uniform(6, 8)
        H.box((x, y, h / 2), (w, d, h), stone)
        H.box((x, y + d / 2 + 0.05, 1.8), (1.8, 0.1, 3.4), door)
        for s in (-1, 1):
            H.box((x + s * w * 0.3, y + d / 2 + 0.06, 3.6), (1.6, 0.1, 1.4), win)
    H.build()
