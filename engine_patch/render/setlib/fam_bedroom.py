"""fam_bedroom: the kid's bedroom for the Blox Toons family skits (owner 2026-12-18: "design the world and the house
in Blender with real materials"). Same footprint and bed/desk spots as the built-in 'bedroom' (bed x -11.4..-5.4,
y -8..2, top 2.5; desk x 8.7..11.6, y -0.5..5.3, top 3.15), so plans that sleep on the bed or put things on the desk
work unchanged. Real CC0 textures (oak floor, plaster, fabric, wood) and Poly Haven CC0 models (nightstand, dresser,
desk lamp, plants, clock, game console). Grown-up muted colours: slate accent wall, navy bedding, walnut wood.
Indoor: every wall and the ceiling are cutaways.
"""
import importlib.util
import math
import os

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway

_spec = importlib.util.spec_from_file_location("setlib_fam_home_helpers", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fam_home.py"))
_fh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fh)
tmat, ph, soft, photo = _fh.tmat, _fh.ph, _fh.soft, _fh.photo


def build(rng, lk):
    X, Y, H = 12.0, 10.0, 10.0
    floor = tmat("fb_floor", "floorwood", tile=9.0, rough=0.45, normal=0.4, tint="#c49a6c", tint_mix=1.0)
    plane("fb_floor", -X - 30, -Y - 30, X + 30, Y + 30, 0.0, floor)
    wall = tmat("fb_wall", "plaster", tile=10.0, tint="#efe2c4", tint_mix=0.85, rough=0.9, normal=0.25, bright=0.03)
    accent = tmat("fb_accent", "plaster", tile=10.0, tint="#5f6f7c", tint_mix=0.9, rough=0.9, normal=0.25)
    trim = mat("fb_trim", "#fbfaf7", 0.45)
    frame = mat("fb_frame", "#2b2622", 0.5)
    walnut = tmat("fb_walnut", "tablewood", tile=5.0, tint="#4a3324", tint_mix=0.7, rough=0.5, normal=0.3)
    sky = emit_mat("fb_sky", "#cfe8ff", 2.2)
    curtain = tmat("fb_curtain", "sofa", tile=3.0, tint="#7c8590", tint_mix=0.85, rough=0.95, normal=0.5)
    arts = [mat("fb_art%d" % i, c, 0.7) for i, c in enumerate(("#c9a66b", "#3f5f7c", "#8c4a4a", "#5d7a5a"))]

    def wall_group(name, center, size, p, n, material, extra=None):
        B = Batch(name)
        B.box((center[0], center[1], H / 2), (size[0], size[1], H), material)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def base_h(B, at, inward):
        for z, h in ((0.4, 0.8), (H - 0.3, 0.6)):
            B.box((0, at + inward * 0.3, z), (2 * X, 0.3, h), trim)

    def base_v(B, at, inward):
        for z, h in ((0.4, 0.8), (H - 0.3, 0.6)):
            B.box((at + inward * 0.3, 0, z), (0.3, 2 * Y, h), trim)

    def back(B):                                     # y = -Y: window with curtains, framed pictures
        base_h(B, -Y, 1)
        B.box((5.0, -Y + 0.3, 5.6), (6.2, 0.25, 5.0), trim)
        B.box((5.0, -Y + 0.45, 5.6), (5.6, 0.1, 4.4), sky)
        B.box((5.0, -Y + 0.55, 5.6), (0.18, 0.1, 4.4), trim)
        B.box((5.0, -Y + 0.5, 3.0), (6.8, 0.6, 0.25), trim)
        for sx in (-3.7, 3.7):
            B.box((5.0 + sx, -Y + 0.75, 5.2), (1.3, 0.35, 7.6), curtain)
        B.box((5.0, -Y + 0.7, 9.1), (9.0, 0.15, 0.15), frame)
        for k, (x, z, w, h) in enumerate(((-7.6, 8.0, 2.2, 2.6), (-2.4, 8.0, 2.2, 2.6))):
            B.box((x, -Y + 0.35, z), (w + 0.3, 0.15, h + 0.3), frame)
            B.box((x, -Y + 0.45, z), (w - 0.1, 0.1, h - 0.1), arts[k])

    def left(B):                                     # x = -X: accent wall behind the bed
        base_v(B, -X, 1)
        B.box((-X + 0.35, -3.0, 6.6), (0.15, 5.2, 2.8), frame)
        B.box((-X + 0.45, -3.0, 6.6), (0.1, 4.8, 2.4), arts[2])

    def right(B):
        base_v(B, X, -1)
        B.box((X - 0.35, 2.4, 7.0), (0.15, 2.4, 3.0), frame)
        B.box((X - 0.45, 2.4, 7.0), (0.1, 2.1, 2.7), arts[3])

    def front(B):                                    # y = +Y: door
        base_h(B, Y, -1)
        B.box((-6.0, Y - 0.15, 4.0), (4.6, 0.3, 8.2), trim)
        B.box((-6.0, Y - 0.3, 3.9), (3.8, 0.2, 7.8), walnut)
        B.box((-4.7, Y - 0.45, 3.8), (0.25, 0.2, 0.25), mat("fb_knob", "#c9a227", 0.3))

    cutaway([photo("fb_photo0", "kid", (-7.6, -Y + 0.52, 8.0), 2.05, 2.45, "+y"),
             photo("fb_photo1", "kid2", (-2.4, -Y + 0.52, 8.0), 2.05, 2.45, "+y")], (0, -Y, 0), (0, 1, 0))
    cutaway([photo("fb_photo2", "family", (-X + 0.52, -3.0, 6.6), 4.7, 2.3, "+x")], (-X, 0, 0), (1, 0, 0))
    cutaway([photo("fb_photo3", "sis", (X - 0.52, 2.4, 7.0), 2.0, 2.6, "-x")], (X, 0, 0), (-1, 0, 0))
    wall_group("fb_back", (0, -Y - 0.25), (2 * X, 0.5), (0, -Y, 0), (0, 1, 0), wall, back)
    wall_group("fb_front", (0, Y + 0.25), (2 * X, 0.5), (0, Y, 0), (0, -1, 0), wall, front)
    wall_group("fb_left", (-X - 0.25, 0), (0.5, 2 * Y), (-X, 0, 0), (1, 0, 0), accent, left)
    wall_group("fb_right", (X + 0.25, 0), (0.5, 2 * Y), (X, 0, 0), (-1, 0, 0), wall, right)

    # rug
    R = Batch("fb_rug")
    R.box((0.5, -1.0, 0.03), (10.0, 9.0, 0.06), tmat("fb_rug", "rug", tile=6.0, tint="#b9b2a6", tint_mix=0.6, rough=1.0, normal=0.6))
    R.build()

    # bed (same spot as the built-in bedroom; top of the duvet ~2.5): walnut frame + soft mattress, wrinkled navy
    # duvet folded back over a white sheet, puffy pillows, a tall upholstered headboard
    bx, by = -X + 4.6, -3.2             # 1.3 clear of the accent wall (owner: bed was in the wall)
    bb = Batch("fb_bedframe")
    bb.box((bx, by, 0.55), (6.6, 10.6, 0.7), walnut)
    for dx in (-3.0, 3.0):
        for dy in (-5.0, 5.0):
            bb.box((bx + dx, by + dy, 0.12), (0.4, 0.4, 0.25), walnut)
    bb.build()
    sheet = mat("fb_sheet", "#f3f1ec", 0.85)
    soft("fb_mattress", (bx, by, 1.45), (6.2, 10.2, 1.1), sheet, bevel=0.35)
    duvet = mat("fb_duvet", "#34445e", 0.95)
    soft("fb_duvet", (bx, by + 1.6, 2.15), (6.6, 7.2, 0.55), duvet, bevel=0.25, wrinkle=0.18)
    soft("fb_fold", (bx, by - 2.2, 2.25), (6.5, 0.9, 0.5), sheet, bevel=0.25, wrinkle=0.08)
    pil = mat("fb_pillow", "#efebe3", 0.9)
    for k, px in enumerate((bx - 1.55, bx + 1.55)):
        soft("fb_pillow%d" % k, (px, by - 4.0, 2.35), (2.7, 1.5, 0.75), pil, bevel=0.35, subdiv=3)
    soft("fb_cushion", (bx, by - 3.2, 2.45), (1.6, 0.9, 0.9), mat("fb_cush", "#c49a3c", 0.9), bevel=0.3, subdiv=3)
    head = mat("fb_head", "#9a9ea5", 0.95)
    soft("fb_headboard", (bx, -Y + 1.05, 3.1), (6.8, 0.6, 5.4), head, bevel=0.3)
    soft("fb_throw", (bx, by + 4.4, 2.3), (6.7, 1.4, 0.35), tmat("fb_throwt", "rug", tile=2.0, tint="#c9b79a", tint_mix=1.0, rough=1.0, normal=0.6), bevel=0.15, wrinkle=0.1)
    ph("painted_wooden_nightstand", (bx + 4.9, -Y + 1.3), yaw=180, scale=3.6)   # right of the headboard
    ph("desk_lamp_arm_01", (bx + 4.9, -Y + 1.4), yaw=150, scale=3.0, z=2.25)

    # desk + chair on the right wall (same desk top as the built-in bedroom)
    db = Batch("fb_desk")
    db.box((X - 1.8, 2.4, 3.0), (3.2, 6.0, 0.3), walnut)
    for dy in (-0.3, 5.1):
        db.box((X - 1.8, dy, 1.45), (3.0, 0.3, 2.9), walnut)
    db.box((X - 1.0, 2.4, 4.6), (0.15, 3.6, 2.1), mat("fb_monitor", "#0b0c0f", 0.25))       # monitor
    db.box((X - 1.1, 2.4, 4.6), (0.02, 3.4, 1.9), emit_mat("fb_screen", "#3b6fb6", 0.9))
    db.box((X - 1.0, 2.4, 3.4), (0.4, 0.8, 0.5), mat("fb_mstand", "#1b1d22", 0.3))
    db.box((X - 2.2, 2.4, 3.2), (0.8, 2.2, 0.08), mat("fb_kbd", "#1b1d22", 0.4))             # keyboard
    db.build()
    ph("gaming_console", (X - 1.6, 4.6), yaw=-90, scale=4.0, z=3.15)

    # dresser + clock + plants
    ph("drawer_cabinet", (-X + 1.2, 5.0), yaw=90, scale=3.4)        # against the accent wall, past the bed foot
    ph("potted_plant_02", (X - 1.6, -Y + 1.6), scale=3.8)
    ph("potted_plant_01", (X - 1.6, Y - 2.2), scale=3.6)
    ph("wooden_display_shelves_01", (X - 1.0, -5.2), scale=4.0)               # shelf next to the desk
    ph("book_encyclopedia_set_01", (X - 1.0, -7.2), yaw=90, scale=3.6, z=6.25)
    ph("ceramic_vase_03", (X - 1.0, -3.6), scale=3.6, z=6.25)
    ph("book_encyclopedia_set_01", (X - 2.0, 0.8), yaw=-90, scale=2.6, z=3.15)
    ph("side_table_tall_01", (-1.0, -Y + 1.1), scale=3.0)
    ph("ceramic_vase_01", (-1.0, -Y + 1.1), scale=3.0, z=2.28)

    # ceiling + lights
    C = Batch("fb_ceiling")
    C.box((0, 0, H + 0.2), (2 * X + 60, 2 * Y + 60, 0.4), mat("fb_ceiling", "#dcd8d0", 0.9))
    C.cone((0, -1.0, H - 0.25), 1.6, 1.6, 0.25, emit_mat("fb_ceilinglamp", "#fff0d8", 3.0), sides=24)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, -1.0, H - 0.4), (10.0, 9.0), 520.0, "#fff4e6", shadow=True)
    K.area_light((5.0, -Y + 1.0, 5.6), (6.0, 4.0), 260.0, "#dfefff", shadow=False, rot=(math.radians(90), 0, 0))
    K.area_light((0, Y - 1.0, 5.0), (20.0, 7.0), 220.0, "#fff8ee", shadow=False, rot=(math.radians(-90), 0, 0))
    S.point((X - 1.0, 2.4, 4.6), "#9ec5ff", 40.0, 0.5)
