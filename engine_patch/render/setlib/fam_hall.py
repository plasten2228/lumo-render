"""fam_hall: the upstairs hallway of the family home (owner 2026-12-18: "make the whole house"). It joins the rooms:
three doors on the back wall (the kid's room, the bathroom, mom and dad's room), a gallery of funny family photos,
a runner rug, a console with a lamp, a coat bench and a plant. Good for "waiting outside the bathroom", sneaking
past the parents' door, running down the hall.

Real CC0 textures (oak floor, plaster, walnut) and Poly Haven CC0 models (modern wooden cabinet, ceiling lamps,
plants, vase, stool). Indoor: every wall and the ceiling are cutaways.
"""
import importlib.util
import math
import os

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

_spec = importlib.util.spec_from_file_location("setlib_fam_home_helpers_hall", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fam_home.py"))
_fh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fh)
tmat, ph, soft, photo = _fh.tmat, _fh.ph, _fh.soft, _fh.photo

DOORS = (-9.0, 0.0, 9.0)            # the kid's room, the bathroom, the parents' room (x on the back wall)


def build(rng, lk):
    X, Y, H = 15.0, 6.0, 10.0
    floor = tmat("fh2_floor", "floorwood", tile=9.0, rough=0.45, normal=0.4, tint="#c49a6c", tint_mix=1.0)
    plane("fh2_floor", -X - 30, -Y - 30, X + 30, Y + 30, 0.0, floor)
    wall = tmat("fh2_wall", "plaster", tile=10.0, tint="#efe2c4", tint_mix=0.85, rough=0.9, normal=0.25, bright=0.03)
    trim = mat("fh2_trim", "#fbfaf7", 0.45)
    frame = mat("fh2_frame", "#2b2622", 0.5)
    walnut = tmat("fh2_walnut", "tablewood", tile=5.0, tint="#4a3324", tint_mix=0.7, rough=0.5, normal=0.3)
    brass = mat("fh2_brass", "#c9a227", 0.3)
    dcol = {DOORS[0]: tmat("fh2_door0", "tablewood", tile=5.0, tint="#5f6f7c", tint_mix=0.85, rough=0.5),
            DOORS[1]: tmat("fh2_door1", "tablewood", tile=5.0, tint="#f3efe6", tint_mix=0.9, rough=0.45),
            DOORS[2]: walnut}

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        B.box((center[0], center[1], H / 2), (size[0], size[1], H), wall)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        for z, h in ((0.4, 0.8), (H - 0.3, 0.6)):
            B.box((0, -Y + 0.3, z), (2 * X, 0.3, h), trim)
        B.box((0, -Y + 0.25, 3.4), (2 * X, 0.2, 0.2), trim)                     # chair rail
        for dx in DOORS:
            B.box((dx, -Y + 0.3, 4.1), (4.8, 0.45, 8.4), trim)                  # casing
            B.box((dx, -Y + 0.45, 3.95), (3.8, 0.3, 7.9), dcol[dx])             # door leaf
            for pz in (2.2, 5.8):                                                 # raised panels
                B.box((dx, -Y + 0.62, pz), (2.8, 0.06, 2.8), dcol[dx])
            B.box((dx + 1.3, -Y + 0.7, 3.8), (0.28, 0.25, 0.28), brass)
        # the kid's door: a "keep out" style sign without words: red disc + white bar
        B.box((DOORS[0], -Y + 0.68, 6.9), (1.3, 0.05, 1.3), mat("fh2_sign", "#c8463c", 0.5))
        B.box((DOORS[0], -Y + 0.72, 6.9), (0.95, 0.05, 0.25), mat("fh2_signbar", "#ffffff", 0.5))

    def front(B):
        for z, h in ((0.4, 0.8), (H - 0.3, 0.6)):
            B.box((0, Y - 0.3, z), (2 * X, 0.3, h), trim)

    def side(B, at, inward):
        for z, h in ((0.4, 0.8), (H - 0.3, 0.6)):
            B.box((at + inward * 0.3, 0, z), (0.3, 2 * Y, h), trim)

    wall_group("fh2_back", (0, -Y - 0.25), (2 * X, 0.5), (0, -Y, 0), (0, 1, 0), back)
    wall_group("fh2_front", (0, Y + 0.25), (2 * X, 0.5), (0, Y, 0), (0, -1, 0), front)
    wall_group("fh2_left", (-X - 0.25, 0), (0.5, 2 * Y), (-X, 0, 0), (1, 0, 0), lambda B: side(B, -X, 1))
    wall_group("fh2_right", (X + 0.25, 0), (0.5, 2 * Y), (X, 0, 0), (-1, 0, 0), lambda B: side(B, X, -1))

    # photo gallery between the doors (back wall) and on the end walls
    gal = [("dad", -4.5, 6.6, 2.0, 2.4), ("family", 4.5, 6.8, 3.2, 2.0), ("sis", -13.0, 6.4, 1.8, 2.2),
           ("mom", 13.0, 6.4, 1.8, 2.2), ("grandma", -4.5, 4.0, 1.5, 1.6), ("kid2", 4.5, 4.3, 1.6, 1.6)]
    G = Batch("fh2_frames")
    objs = []
    for k, (who, x, z, w, h) in enumerate(gal):
        G.box((x, -Y + 0.35, z), (w + 0.3, 0.15, h + 0.3), frame)
        objs.append(photo("fh2_photo%d" % k, who, (x, -Y + 0.45, z), w, h, "+y"))
    cutaway(G.build() + objs, (0, -Y, 0), (0, 1, 0))
    cutaway([photo("fh2_photo_end", "grandpa", (-X + 0.45, 0.0, 6.4), 2.6, 2.6, "+x")], (-X, 0, 0), (1, 0, 0))

    # runner rug down the hall, console + lamp, bench + plant
    R = Batch("fh2_rug")
    R.box((0, -1.6, 0.03), (24.0, 3.6, 0.06), tmat("fh2_rug", "rug", tile=5.0, tint="#7b3f36", tint_mix=0.85, rough=1.0, normal=0.6))
    R.box((0, -1.6, 0.035), (23.0, 2.9, 0.06), tmat("fh2_rug2", "rug", tile=5.0, tint="#c9a66b", tint_mix=0.85, rough=1.0, normal=0.6))
    R.build()
    ph("modern_wooden_cabinet", (X - 1.0, 1.4), yaw=-90, scale=3.0)
    ph("brass_vase_01", (X - 1.0, 0.0), scale=3.2, z=2.05)
    ph("potted_plant_04", (X - 1.0, 3.0), scale=3.0, z=2.05)
    ph("potted_plant_01", (-X + 1.4, 4.0), scale=4.0)
    ph("wooden_stool_01", (-X + 1.4, -3.4), yaw=90, scale=3.6)
    ph("wicker_basket_01", (-X + 1.4, -3.4), yaw=90, scale=3.2, z=1.6)

    # ceiling: two pendant lamps
    C = Batch("fh2_ceiling")
    C.box((0, 0, H + 0.2), (2 * X + 60, 2 * Y + 60, 0.4), mat("fh2_ceiling", "#dcd8d0", 0.9))
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    for lx in (-7.0, 7.0):
        ph("modern_ceiling_lamp_01", (lx, -0.5), scale=3.0, z=H - 3.5)
        S.point((lx, -0.5, H - 2.6), "#ffe9cc", 160.0, 0.8)
    K.area_light((0, -0.5, H - 0.4), (26.0, 8.0), 520.0, "#fff4e6", shadow=True)
    K.area_light((0, Y - 1.0, 5.0), (28.0, 7.0), 260.0, "#fff8ee", shadow=False, rot=(math.radians(-90), 0, 0))
