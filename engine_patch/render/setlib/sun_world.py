"""sun_world: a desert market under a giant close sun (saved set; Lumo 2026-12-18).

Hot pale sand, a market street of stalls with striped awnings behind the actors (-y), big shady trees where the rich
live (screen-left and right), and a huge white-gold sun low in the sky behind the town."""
import math

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shapes import sphere, cyl  # noqa: E402


def build(rng, lk):
    sand = _noise_mat("sw_sand", "#c99a63", "#e0b67f", scale=12.0, rough=0.9, bump=0.25, detail=5, speck="#c99a5a")
    plane("sw_sand", -900, -900, 900, 900, 0.0, sand)
    road = _noise_mat("sw_road", "#d4a76a", "#e8c48a", scale=30.0, rough=0.9, bump=0.1)
    G = Batch("sw_ground")
    G.box((0, 0.5, 0.03), (120.0, 9.0, 0.06), road)
    G.build()
    wood = mat("sw_wood", "#8a5a33", 0.8)
    cloths = [mat("sw_cloth%d" % k, c, 0.7) for k, c in enumerate(("#e4572e", "#f2c14e", "#2e86ab", "#76b041", "#ffffff"))]
    B = Batch("sw_stalls")
    for k, x in enumerate(range(-44, 46, 11)):                       # market stalls behind the actors
        y = -12.0 - (k % 2) * 3.0
        B.box((x, y, 1.1), (7.0, 3.2, 2.2), wood)                     # counter
        for sx in (-3.3, 3.3):
            B.box((x + sx, y + 1.4, 2.4), (0.25, 0.25, 4.8), wood)    # posts
        B.box((x, y + 0.6, 5.0), (8.0, 5.0, 0.25), cloths[k % 5], yaw=0)   # awning
        for j in range(3):                                            # jugs of water on the counter
            B.cone((x - 2 + j * 2, y + 0.4, 2.2), 0.45, 0.25, 1.1, cloths[2], sides=10)
    B.build()
    # big trees of the rich: thick trunks, wide dark canopies (deep shade under them)
    trunk, leaf = mat("sw_trunk", "#5b3a1e", 0.9), mat("sw_leaf", "#2f7d32", 0.8)
    for k, (x, y, s) in enumerate([(-30.0, -4.0, 1.3), (32.0, -6.0, 1.4), (-58.0, -20.0, 1.6), (60.0, -24.0, 1.5), (-16.0, -34.0, 1.2), (18.0, -38.0, 1.3)]):
        cyl("sw_trunk%d" % k, (x, y, 5.0 * s), 1.1 * s, 10.0 * s, trunk, verts=12)
        sphere("sw_canopy%d" % k, (x, y, 11.5 * s), 8.0 * s, leaf, seg=16, ring=10, scale=(1.0, 1.0, 0.55))
    # mud houses of the poor in the open sun
    mud, door = mat("sw_mud", "#c98d5a", 0.95), mat("sw_door", "#5a3b22", 0.9)
    H = Batch("sw_houses")
    for x, y in [(-22.0, -24.0), (-6.0, -26.0), (8.0, -25.0), (24.0, -27.0), (-40.0, -34.0), (40.0, -36.0), (-2.0, -44.0)]:
        w, d, h = rng.uniform(7, 9), rng.uniform(6, 8), rng.uniform(4.5, 6)
        H.box((x, y, h / 2), (w, d, h), mud)
        H.box((x, y + d / 2 + 0.05, 1.5), (1.6, 0.1, 3.0), door)
    H.build()
    R = Batch("sw_dunes")
    dune = mat("sw_dune", "#e6bd80", 0.95)
    for k in range(40):
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(70, 260)
        x, y = d * math.cos(a), d * math.sin(a)
        if y > 0 and abs(x) < 30 + 0.4 * y:
            continue
        s = rng.uniform(6, 20)
        R.cone((x, y, 0.0), s * 2.2, s * 0.4, s * 0.6, dune, sides=10, rot=rng.uniform(0, 1))
    R.build()
    # THE SUN: huge, white-gold, low behind the town
    sphere("sw_sun", (0.0, -520.0, 95.0), 75.0, emit_mat("sw_sun", "#fff2b0", 6.0), seg=64, ring=32)
    sphere("sw_sun_glow", (0.0, -530.0, 95.0), 105.0, emit_mat("sw_sun_glow", "#ffb84d", 1.2, alpha=0.35), seg=48, ring=24)
