"""fam_bathroom: the family bathroom for the Blox Toons family skits (owner 2026-12-18: "make the whole house, the
bathroom and everything"). Real CC0 textures (light marble floor tiles and white subway tiles, made in-house
on the walls, marble counter, walnut vanity) and Poly Haven CC0 models (wicker laundry basket, cleaner bottle). Porcelain (tub, toilet, basin) is soft bevelled geometry.

Back wall (y = -Y), left to right: bathtub full of bubbly water with a shower curtain, the toilet (sitter faces
the camera), the vanity with a basin and the mirror. Seats: "toilet", "tub". Surface: "sink".
Indoor: every wall and the ceiling are cutaways.
"""
import importlib.util
import math
import os

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

_spec = importlib.util.spec_from_file_location("setlib_fam_home_helpers_bath", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fam_home.py"))
_fh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fh)
tmat, ph, soft, photo = _fh.tmat, _fh.ph, _fh.soft, _fh.photo


def build(rng, lk):
    X, Y, H = 10.0, 8.0, 10.0
    TZ = 6.0                                                   # tiles up to here, paint above
    floor = tmat("fbt_floor", "bathfloor", tile=8.0, rough=0.22, normal=0.5)
    plane("fbt_floor", -X - 30, -Y - 30, X + 30, Y + 30, 0.0, floor)
    paint = tmat("fbt_paint", "plaster", tile=10.0, tint="#d9e6e8", tint_mix=0.85, rough=0.9, normal=0.25, bright=0.03)
    tiles = tmat("fbt_tiles", "subway", tile=5.0, rough=0.18, normal=0.6)
    porcelain = mat("fbt_porcelain", "#f6f6f3", 0.12)
    chrome = mat("fbt_chrome", "#cfd3d8", 0.12)
    chrome.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
    trim = mat("fbt_trim", "#fbfaf7", 0.45)
    frame = mat("fbt_frame", "#2b2622", 0.5)
    walnut = tmat("fbt_walnut", "tablewood", tile=5.0, tint="#4a3324", tint_mix=0.7, rough=0.5, normal=0.3)
    marble = tmat("fbt_marble", "marble", tile=6.0, rough=0.15, normal=0.2)
    sky = emit_mat("fbt_sky", "#cfe8ff", 2.2)
    glass = mat("fbt_glass", "#dfe5ea", 0.03)
    glass.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0

    def wall_group(name, center, size, p, n, extra=None):
        B = Batch(name)
        B.box((center[0], center[1], H / 2), (size[0], size[1], H), paint)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def tiled_h(B, at, inward):                                # tile skin + cap rail on a wall at y = at
        B.box((0, at + inward * 0.08, TZ / 2), (2 * X, 0.16, TZ), tiles)
        B.box((0, at + inward * 0.2, TZ), (2 * X, 0.25, 0.22), trim)

    def tiled_v(B, at, inward):
        B.box((at + inward * 0.08, 0, TZ / 2), (0.16, 2 * Y, TZ), tiles)
        B.box((at + inward * 0.2, 0, TZ), (0.25, 2 * Y, 0.22), trim)

    def back(B):
        tiled_h(B, -Y, 1)
        mx = 6.6                                                            # mirror over the basin, square to the wall
        B.box((mx, -Y + 0.24, 6.3), (4.0, 0.12, 3.8), mat("fbt_mframe", "#1f1f22", 0.35))
        B.box((mx, -Y + 0.32, 6.3), (3.7, 0.06, 3.5), glass)
        B.box((mx, -Y + 0.4, 8.5), (3.2, 0.22, 0.25), chrome)               # vanity light bar
        B.box((mx, -Y + 0.5, 8.43), (3.0, 0.05, 0.12), emit_mat("fbt_vlight", "#fff3df", 4.0))
        B.box((-6.0, -Y + 0.2, 8.6), (0.5, 0.4, 0.5), chrome)              # shower head arm
        B.box((-6.0, -Y + 0.55, 8.4), (0.9, 0.5, 0.2), chrome)

    def left(B):
        tiled_v(B, -X, 1)
        B.box((-X + 0.3, 0.5, 7.4), (0.15, 2.4, 2.9), frame)

    def right(B):                                                # small high window + towel rail
        tiled_v(B, X, -1)
        B.box((X - 0.15, 1.0, 7.8), (0.3, 3.6, 2.6), trim)
        B.box((X - 0.3, 1.0, 7.8), (0.1, 3.0, 2.0), sky)
        B.box((X - 0.6, -3.4, 4.8), (0.12, 4.0, 0.12), chrome)
        B.box((X - 0.3, -3.4, 7.8), (0.15, 2.2, 2.4), frame)

    def front(B):                                                # door
        B.box((5.0, Y - 0.15, 4.0), (4.6, 0.3, 8.2), trim)
        B.box((5.0, Y - 0.3, 3.9), (3.8, 0.2, 7.8), walnut)
        B.box((6.3, Y - 0.45, 3.8), (0.25, 0.2, 0.25), mat("fbt_knob", "#c9a227", 0.3))

    wall_group("fbt_back", (0, -Y - 0.25), (2 * X, 0.5), (0, -Y, 0), (0, 1, 0), back)
    wall_group("fbt_front", (0, Y + 0.25), (2 * X, 0.5), (0, Y, 0), (0, -1, 0), front)
    wall_group("fbt_left", (-X - 0.25, 0), (0.5, 2 * Y), (-X, 0, 0), (1, 0, 0), left)
    wall_group("fbt_right", (X + 0.25, 0), (0.5, 2 * Y), (X, 0, 0), (-1, 0, 0), right)

    # --- bathtub (left of the back wall), full of bubbly water, curtain pulled to the left
    tx, ty = -6.0, -Y + 2.1
    soft("fbt_tub", (tx, ty, 1.1), (7.6, 3.8, 2.2), porcelain, bevel=0.45, subdiv=3)
    W = Batch("fbt_water")
    W.box((tx, ty, 2.12), (6.9, 3.1, 0.08), mat("fbt_water", "#9fd3e6", 0.05))
    W.build()
    foam = mat("fbt_foam", "#ffffff", 0.6)
    for k, (fx, fy, fs) in enumerate(((-8.4, -6.6, 1.2), (-7.4, -5.4, 0.9), (-4.6, -6.4, 1.1), (-3.4, -5.2, 0.8),
                                      (-5.8, -5.7, 0.7))):
        soft("fbt_foam%d" % k, (fx, fy, 2.25), (fs, fs * 0.85, 0.42), foam, bevel=0.2, subdiv=3, wrinkle=0.12, seed=k)
    B = Batch("fbt_tubtap")
    B.box((tx - 3.2, ty - 1.3, 2.6), (0.3, 0.3, 0.9), chrome)
    B.box((tx - 3.0, ty - 1.3, 3.0), (0.7, 0.25, 0.22), chrome)
    B.box((tx, -Y + 4.2, 8.9), (8.4, 0.12, 0.12), chrome)                  # curtain rod
    B.build()
    curtain = tmat("fbt_curtain", "sofa", tile=3.0, tint="#7fb3c8", tint_mix=0.9, rough=0.9, normal=0.5)
    soft("fbt_curtain", (tx - 3.0, -Y + 4.2, 5.4), (1.6, 0.5, 7.0), curtain, bevel=0.2, wrinkle=0.25, seed=4)
    S_ = Batch("fbt_mat")
    S_.box((tx + 0.6, -Y + 5.0, 0.04), (4.0, 2.2, 0.08), tmat("fbt_bathmat", "rug", tile=2.5, tint="#86b8c9", tint_mix=0.9, rough=1.0, normal=0.6))
    S_.build()

    # --- toilet (middle of the back wall), the sitter faces the camera
    ox = 0.8
    soft("fbt_tank", (ox, -Y + 0.85, 3.0), (2.5, 1.0, 2.2), porcelain, bevel=0.25, subdiv=2)
    soft("fbt_tanklid", (ox, -Y + 0.85, 4.15), (2.7, 1.15, 0.2), porcelain, bevel=0.08, subdiv=2)
    B = Batch("fbt_flush")
    B.box((ox + 0.7, -Y + 0.85, 4.3), (0.4, 0.4, 0.12), chrome)
    B.build()
    soft("fbt_bowlbase", (ox, -Y + 2.0, 0.6), (1.3, 1.8, 1.2), porcelain, bevel=0.3, subdiv=3)
    soft("fbt_bowl", (ox, -Y + 2.3, 1.4), (2.1, 2.6, 0.7), porcelain, bevel=0.32, subdiv=3)
    soft("fbt_seat", (ox, -Y + 2.35, 1.82), (2.2, 2.7, 0.14), mat("fbt_seatm", "#fafaf7", 0.3), bevel=0.06, subdiv=2)
    B = Batch("fbt_tp")                                                    # toilet paper on the wall
    B.box((ox + 2.3, -Y + 0.45, 2.9), (0.9, 0.3, 0.12), chrome)
    B.build()
    soft("fbt_roll", (ox + 2.3, -Y + 0.75, 2.55), (0.8, 0.7, 0.7), mat("fbt_paper", "#ffffff", 0.9), bevel=0.3, subdiv=3)
    ph("multi_cleaner_bottle", (ox - 1.9, -Y + 0.8), yaw=160, scale=4.0)

    # --- vanity + basin + mirror (right of the back wall)
    vx = 6.6
    V = Batch("fbt_vanity")
    V.box((vx, -Y + 1.2, 1.45), (5.2, 2.2, 2.7), walnut)
    V.box((vx, -Y + 1.25, 2.95), (5.6, 2.5, 0.3), marble)
    for dx in (-1.3, 1.3):
        V.box((vx + dx, -Y + 2.33, 1.6), (2.3, 0.06, 2.1), mat("fbt_door", "#3d2a1d", 0.45))
        V.box((vx + dx + (-0.9 if dx > 0 else 0.9), -Y + 2.42, 2.1), (0.12, 0.12, 0.6), chrome)
    V.box((vx, -Y + 0.45, 3.6), (0.3, 0.3, 0.9), chrome)                  # tap
    V.box((vx, -Y + 0.75, 3.95), (0.25, 0.7, 0.2), chrome)
    V.build()
    soft("fbt_basin", (vx, -Y + 1.4, 3.35), (2.3, 1.5, 0.5), porcelain, bevel=0.22, subdiv=3)
    soft("fbt_soap", (vx + 2.0, -Y + 1.0, 3.25), (0.5, 0.4, 0.3), mat("fbt_soapm", "#e7a7b8", 0.4), bevel=0.12, subdiv=2)

    # --- right wall: towels on the rail, laundry basket, a funny family photo
    for k, (yy, c) in enumerate(((-4.6, "#c49a3c"), (-2.3, "#34445e"))):
        soft("fbt_towel%d" % k, (X - 0.72, yy, 3.6), (0.3, 1.8, 2.7),
             tmat("fbt_towelm%d" % k, "sofa", tile=2.0, tint=c, tint_mix=0.9, rough=1.0, normal=0.7), bevel=0.12, wrinkle=0.1, seed=k)
    ph("wicker_basket_01", (X - 1.6, 3.6), yaw=-90, scale=5.0)
    soft("fbt_laundry", (X - 1.6, 3.6, 0.7), (1.5, 1.2, 0.5), tmat("fbt_laundrym", "sofa", tile=2.0, tint="#b44c4c", tint_mix=0.9, rough=1.0), bevel=0.2, wrinkle=0.3, seed=9)
    cutaway([photo("fbt_photo0", "grandpa", (-X + 0.45, 0.5, 7.4), 2.1, 2.6, "+x")], (-X, 0, 0), (1, 0, 0))
    cutaway([photo("fbt_photo1", "kid", (X - 0.45, -3.4, 7.8), 1.9, 2.1, "-x")], (X, 0, 0), (-1, 0, 0))

    # --- ceiling + lights
    C = Batch("fbt_ceiling")
    C.box((0, 0, H + 0.2), (2 * X + 60, 2 * Y + 60, 0.4), mat("fbt_ceiling", "#e4e2dc", 0.9))
    C.cone((0, -1.0, H - 0.25), 1.4, 1.4, 0.25, emit_mat("fbt_ceilinglamp", "#fff4e2", 3.0), sides=24)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -1.0, H - 0.4), (9.0, 8.0), 480.0, "#fff6ea", shadow=True)
    K.area_light((0, Y - 1.0, 5.0), (18.0, 7.0), 220.0, "#fff8ee", shadow=False, rot=(math.radians(-90), 0, 0))
    K.area_light((X - 1.0, 1.0, 7.8), (3.0, 2.0), 120.0, "#dfefff", shadow=False, rot=(0, math.radians(-90), 0))
    S.point((-2.0, 0.0, 8.4), "#fff0d8", 50.0, 0.8)
