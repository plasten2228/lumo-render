"""cloud_world: families live on clouds high in the sky (saved set; Lumo 2026-12-18).

The actors stand on a soft white cloud whose top is z 0. Around it float other clouds: big ones with big houses
(the rich, behind the actors), tiny ones with little huts. Far below (z -260) green land with rivers is visible."""
import math
import os
import sys

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shapes import sphere, cyl  # noqa: E402


def _cloud(tag, x, y, r, m, rng, n=9):
    """A puffy cloud whose top sits at z 0: a flat-topped core plus puffs around the rim and underneath."""
    sphere(tag + "_core", (x, y, -r * 0.32), r, m, seg=24, ring=12, scale=(1.0, 0.8, 0.32))
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
        pr = r * rng.uniform(0.28, 0.42)
        sphere("%s_p%d" % (tag, k), (x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.68, -pr * 0.55), pr, m, seg=16, ring=8)
    for k in range(4):
        pr = r * rng.uniform(0.35, 0.5)
        sphere("%s_u%d" % (tag, k), (x + rng.uniform(-0.5, 0.5) * r, y + rng.uniform(-0.4, 0.4) * r, -r * 0.42), pr, m, seg=16, ring=8)


def build(rng, lk):
    puff = mat("cw_cloud", "#ffffff", 0.95)
    top = _noise_mat("cw_top", "#eef3fb", "#ffffff", scale=8.0, rough=0.95, bump=0.25)
    # the actors' cloud: a flat walkable top + puffs
    sphere("cw_stage", (0.0, 0.0, -0.02), 26.0, top, seg=48, ring=12, scale=(1.0, 0.55, 0.002))
    _cloud("cw_home", 0.0, 0.0, 26.0, puff, rng, n=14)
    # big clouds of the rich behind, with big houses
    wall, roof, gold = mat("cw_wall", "#f6f1e7", 0.6), mat("cw_roof", "#3f6fb5", 0.6), mat("cw_gold", "#f2c14e", 0.4)
    glow = emit_mat("cw_window", "#ffd27a", 2.2)
    H = Batch("cw_houses")
    for k, (x, y, r) in enumerate([(-34.0, -46.0, 22.0), (30.0, -54.0, 26.0), (0.0, -90.0, 30.0)]):
        _cloud("cw_rich%d" % k, x, y, r, puff, rng)
        H.box((x, y, 4.0), (12.0, 9.0, 8.0), wall)
        H.box((x, y, 8.6), (13.0, 10.0, 1.2), roof)
        H.box((x, y + 4.55, 4.5), (2.0, 0.1, 2.0), glow)
        H.box((x + 5, y + 4.55, 7.0), (0.6, 0.1, 0.6), gold)
    for k, (x, y, r) in enumerate([(-46.0, 4.0, 5.0), (48.0, 0.0, 4.5), (-30.0, 24.0, 4.0), (36.0, 26.0, 3.5), (-60.0, -18.0, 6.0), (62.0, -22.0, 5.5)]):
        _cloud("cw_poor%d" % k, x, y, r, puff, rng, n=6)
        H.box((x, y, 1.2), (2.6, 2.2, 2.4), mat("cw_hut", "#b08968", 0.9))
    H.build()
    # far scattered clouds at many heights
    for k in range(26):
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(90, 320)
        x, y = d * math.cos(a), d * math.sin(a)
        sphere("cw_far%d" % k, (x, y, rng.uniform(-60, 30)), rng.uniform(8, 22), puff, seg=16, ring=8, scale=(1.6, 1.0, 0.5))
    # the ground, far below: grass with rivers and patches of trees
    land = _noise_mat("cw_land", "#3f8f3a", "#7cc05a", scale=3.0, rough=0.9, detail=6, speck="#2a6b2d")
    plane("cw_land", -3000, -3000, 3000, 3000, -260.0, land)
    river = mat("cw_river", "#3a8fd8", 0.2)
    R = Batch("cw_rivers")
    for k in range(6):
        R.box((rng.uniform(-600, 600), rng.uniform(-900, 200), -259.6), (rng.uniform(600, 1500), 18.0, 0.4), river, yaw=rng.uniform(-40, 40))
    R.build()
