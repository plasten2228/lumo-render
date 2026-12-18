"""fam_home: a bright modern family home (Blox Toons family skits, 2026-12-18; owner: "the competitors' houses
look much better"). Same footprint as dining_room (table x -10..10, y -8.4..-3.6, chairs at y -10) so seats and
obstacles match, but everyday and detailed: real CC0 textures (Poly Haven: oak laminate, plaster, marble, wood,
fabric), white trims, daylight windows with curtains, pictures + clock, a kitchen (cabinets, marble counter,
fridge, stove), a sofa corner with a plant and a floor lamp, a rug, pendant lamps.
Indoor: every wall and the ceiling are cutaways.
"""
import math
import os

import bpy

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, hexcol

TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
                   "assets", "textures")


def tmat(name, kind, tile=8.0, tint=None, tint_mix=0.0, rough=0.7, normal=0.5, bright=0.0, metal=0.0):
    """Image texture in world space with box projection (works on floors AND walls of merged batches)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0 / tile,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = bpy.data.images.load(os.path.join(TEX, kind + "_col.jpg"), check_existing=True)
    col.projection = "BOX"
    col.projection_blend = 0.25
    nt.links.new(mp.outputs["Vector"], col.inputs["Vector"])
    out = col.outputs["Color"]
    if tint and tint_mix > 0:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY" if tint_mix > 0.99 else "COLOR"
        mix.inputs[0].default_value = min(tint_mix, 1.0)
        nt.links.new(out, mix.inputs[6])
        mix.inputs[7].default_value = hexcol(tint)
        out = mix.outputs[2]
    if bright:
        bc = nt.nodes.new("ShaderNodeBrightContrast")
        bc.inputs["Bright"].default_value = bright
        nt.links.new(out, bc.inputs["Color"])
        out = bc.outputs["Color"]
    nt.links.new(out, b.inputs["Base Color"])
    npth = os.path.join(TEX, kind + "_nrm.jpg")
    if normal and os.path.exists(npth):
        nm = nt.nodes.new("ShaderNodeTexImage")
        nm.image = bpy.data.images.load(npth, check_existing=True)
        nm.image.colorspace_settings.name = "Non-Color"
        nm.projection = "BOX"
        nm.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], nm.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal
        nt.links.new(nm.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    return m


def build(rng, lk):
    X0, X1, Y0, Y1, H = -18.0, 18.0, -13.0, 11.0, 11.0
    floor = tmat("fh_floor", "floorwood", tile=9.0, rough=0.45, normal=0.4)
    plane("fh_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wall = tmat("fh_wall", "plaster", tile=10.0, tint="#ece6dc", tint_mix=0.85, rough=0.9, normal=0.25, bright=0.05)
    accent = tmat("fh_accent", "plaster", tile=10.0, tint="#a9c2c9", tint_mix=0.9, rough=0.9, normal=0.25)
    trim = mat("fh_trim", "#fbfaf7", 0.45)
    sky = emit_mat("fh_sky", "#cfe8ff", 2.2)
    curtain = mat("fh_curtain", "#e8dcc8", 0.9)
    frame = mat("fh_frame", "#2b2622", 0.5)
    arts = [mat("fh_art%d" % i, c, 0.7) for i, c in enumerate(("#e9a23b", "#3f7cac", "#d95d5d", "#7fb069"))]

    def wall_group(name, center, size, p, n, material, extra=None):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, H / 2), (size[0], size[1], H), material)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def baseboards(B, horizontal, at, a, b2, inward):
        for z, h in ((0.4, 0.8), (H - 0.3, 0.6)):          # baseboard + crown
            if horizontal:
                B.box(((a + b2) / 2, at + inward * 0.3, z), (b2 - a, 0.3, h), trim)
            else:
                B.box((at + inward * 0.3, (a + b2) / 2, z), (0.3, b2 - a, h), trim)

    def back(B):
        baseboards(B, True, Y0, X0, X1, 1)
        for x in (-10.0, 10.0):                              # daylight windows + curtains
            B.box((x, Y0 + 0.3, 6.0), (6.2, 0.25, 5.4), trim)
            B.box((x, Y0 + 0.45, 6.0), (5.6, 0.1, 4.8), sky)
            B.box((x, Y0 + 0.55, 6.0), (0.18, 0.1, 4.8), trim)
            B.box((x, Y0 + 0.55, 6.0), (5.6, 0.1, 0.18), trim)
            B.box((x, Y0 + 0.5, 3.2), (6.8, 0.6, 0.25), trim)  # sill
            for sx in (-3.6, 3.6):
                B.box((x + sx, Y0 + 0.75, 5.4), (1.3, 0.35, 7.2), curtain)
            B.box((x, Y0 + 0.7, 9.3), (8.6, 0.15, 0.15), frame)  # curtain rod
        for k, (x, z, w, h) in enumerate(((-3.0, 7.0, 2.2, 2.8), (0.0, 7.4, 2.6, 2.0), (3.0, 7.0, 2.2, 2.8), (0.0, 5.3, 1.6, 1.2))):
            B.box((x, Y0 + 0.35, z), (w + 0.3, 0.15, h + 0.3), frame)
            B.box((x, Y0 + 0.45, z), (w - 0.1, 0.1, h - 0.1), arts[k])
        B.cone((0.0, Y0 + 0.3, 9.4), 0.0, 0.0, 0.0, trim, sides=3)   # (no-op keeps batches aligned)

    def right(B):                                            # kitchen on x = +X1
        baseboards(B, False, X1, Y0, Y1, -1)
        cab = mat("fh_cab", "#f4f3ef", 0.5)
        top = tmat("fh_marble", "marble", tile=6.0, rough=0.2, normal=0.2)
        handle = mat("fh_handle", "#2b2b2f", 0.3)
        B.box((X1 - 1.6, -1.0, 1.7), (3.2, 15.0, 3.4), cab)
        B.box((X1 - 1.6, -1.0, 3.55), (3.5, 15.3, 0.3), top)
        for y in range(-7, 7, 2):
            B.box((X1 - 3.25, y - 0.0, 2.8), (0.12, 0.9, 0.12), handle)
            B.box((X1 - 3.22, y, 1.7), (0.05, 1.85, 3.2), mat("fh_cabline", "#e3e1dc", 0.5))
        B.box((X1 - 0.7, -1.0, 7.8), (1.4, 15.0, 3.2), cab)              # upper cabinets
        B.box((X1 - 1.2, 1.5, 3.75), (1.8, 2.4, 0.12), mat("fh_stove", "#1d1d20", 0.3))
        steel = mat("fh_steel", "#c3c8cd", 0.25)
        steel.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
        B.box((X1 - 1.9, -10.6, 4.6), (3.6, 3.6, 9.2), steel)              # fridge
        B.box((X1 - 3.75, -10.0, 5.6), (0.12, 0.15, 2.4), handle)
        B.box((X1 - 3.72, -10.6, 3.6), (0.05, 3.5, 0.06), handle)
        B.box((X1 - 0.6, -1.0, 5.4), (0.2, 15.0, 3.3), tmat("fh_tile", "marble", tile=3.0, rough=0.25, normal=0.2,
                                                             tint="#f2f5f7", tint_mix=0.5))  # backsplash

    def left(B):                                             # living corner on x = X0
        baseboards(B, False, X0, Y0, Y1, 1)
        B.box((X0 + 0.35, 2.0, 6.5), (0.15, 7.0, 4.0), frame)            # big picture over the sofa
        B.box((X0 + 0.45, 2.0, 6.5), (0.1, 6.4, 3.4), arts[1])

    wall_group("fh_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), wall, back)
    wall_group("fh_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0), wall)
    wall_group("fh_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), accent, left)
    wall_group("fh_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1 - 3.6, 0, 0), (-1, 0, 0), wall, right)

    # rug, table, chairs (same footprint as dining_room)
    R = Batch("fh_rug")
    R.box((0, -6.5, 0.03), (24.0, 11.0, 0.06), tmat("fh_rug", "rug", tile=6.0, tint="#b9b2a6", tint_mix=0.6, rough=1.0, normal=0.6))
    R.build()
    T = Batch("fh_table")
    wood = tmat("fh_wood", "tablewood", tile=7.0, rough=0.4, normal=0.3)
    T.box((0, -6.0, 2.85), (20.0, 5.0, 0.4), wood)
    for x in (-9.3, 9.3):
        for y in (-8.0, -4.0):
            T.box((x, y, 1.3), (0.45, 0.45, 2.6), wood)
    mats = mat("fh_placemat", "#d9d2c5", 0.9)
    plate = mat("fh_plate", "#fbfbf8", 0.25)
    glass = mat("fh_glass", "#dff1f7", 0.1)
    for x in (-8, 0, 8):
        for y in (-7.8, -4.2):
            T.box((x, y, 3.07), (1.9, 1.3, 0.03), mats)
            T.cone((x, y, 3.08), 0.6, 0.62, 0.06, plate, sides=18)
            T.cone((x + 0.9, y, 3.08), 0.16, 0.2, 0.55, glass, sides=10)
    T.cone((6.0, -6.0, 3.05), 0.7, 1.0, 0.45, mat("fh_bowl", "#ffffff", 0.3), sides=18)     # fruit bowl
    for k, c in enumerate(("#f28c28", "#d7263d", "#f2c14e", "#f28c28", "#8cbf3f")):
        a = k * 1.25
        T.cone((6.0 + 0.45 * math.cos(a), -6.0 + 0.45 * math.sin(a), 3.4), 0.28, 0.22, 0.4, mat("fh_fruit%d" % k, c, 0.5), sides=10)
    T.cone((-6.0, -6.0, 3.05), 0.35, 0.3, 1.2, glass, sides=12)                              # vase + flowers
    for k, c in enumerate(("#f7a1c4", "#ffffff", "#f9d342", "#f7a1c4")):
        T.cone((-6.0 + 0.3 * math.cos(k * 1.6), -6.0 + 0.3 * math.sin(k * 1.6), 4.1), 0.25, 0.3, 0.3, mat("fh_flower%d" % k, c, 0.6), sides=8)
    chair = mat("fh_chair", "#f5f3ee", 0.45)
    for x in range(-8, 9, 4):
        T.box((x, -10.0, 1.45), (1.9, 1.9, 0.25), chair)
        T.box((x, -10.9, 2.9), (1.9, 0.25, 2.7), chair)
        for dx in (-0.8, 0.8):
            for dy in (-0.8, 0.8):
                T.box((x + dx, -10.0 + dy, 0.7), (0.18, 0.18, 1.4), wood)
    T.build()

    # living corner: sofa, coffee table, plant, floor lamp
    L = Batch("fh_living")
    sofa = tmat("fh_sofa", "sofa", tile=4.0, tint="#5d7186", tint_mix=0.85, rough=0.95, normal=0.7)
    L.box((X0 + 2.0, 3.0, 1.0), (3.2, 9.0, 2.0), sofa)               # seat block
    L.box((X0 + 0.9, 3.0, 2.8), (1.0, 9.0, 3.2), sofa)               # back
    for y in (-1.3, 7.3):
        L.box((X0 + 2.0, y, 2.2), (3.2, 0.8, 2.0), sofa)             # arms
    for k, c in enumerate(("#f2c14e", "#e8e1d4")):
        L.box((X0 + 1.8, 0.8 + k * 4.2, 2.6), (0.7, 1.6, 1.4), mat("fh_pillow%d" % k, c, 0.9))
    L.box((X0 + 6.0, 3.0, 1.0), (2.6, 4.0, 0.2), wood)                # coffee table
    for dx in (-1.1, 1.1):
        for dy in (-1.7, 1.7):
            L.box((X0 + 6.0 + dx, 3.0 + dy, 0.45), (0.2, 0.2, 0.9), wood)
    L.cone((X0 + 1.6, Y0 + 1.6, 0.0), 0.9, 1.1, 1.6, mat("fh_pot", "#c76b4a", 0.7), sides=14)   # plant
    green = [mat("fh_leaf%d" % i, c, 0.7) for i, c in enumerate(("#3f7d3a", "#5a9a4a", "#2e6b34"))]
    for k in range(9):
        a = k * 0.7
        L.cone((X0 + 1.6 + 0.5 * math.cos(a), Y0 + 1.6 + 0.5 * math.sin(a), 1.6 + 0.35 * (k % 3)), 0.55, 0.0, 2.6 + 0.4 * (k % 3), green[k % 3], sides=5, rot=a)
    L.cone((X0 + 2.0, 9.4, 0.0), 0.6, 0.6, 0.15, frame, sides=12)       # floor lamp
    L.box((X0 + 2.0, 9.4, 3.4), (0.15, 0.15, 6.6), frame)
    L.cone((X0 + 2.0, 9.4, 6.3), 0.9, 0.55, 1.2, emit_mat("fh_lampshade", "#fff1d6", 1.5), sides=16)
    L.build()

    C = Batch("fh_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("fh_ceiling", "#dcd8d0", 0.9))
    for x in (-6.0, 0.0, 6.0):                                           # pendant lamps over the table
        C.box((x, -6.0, H - 1.0), (0.06, 0.06, 2.0), frame)
        C.cone((x, -6.0, H - 2.9), 1.0, 0.35, 0.9, mat("fh_shade", "#1f1f22", 0.4), sides=18)
        C.cone((x, -6.0, H - 3.0), 0.35, 0.35, 0.12, emit_mat("fh_bulb", "#fff0d0", 5.0), sides=12)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    for x in (-6.0, 0.0, 6.0):
        S.point((x, -6.0, H - 3.4), "#ffe7c2", 110.0, 0.6)
    K.area_light((0, -1.0, H - 0.4), (14.0, 10.0), 650.0, "#fff4e6", shadow=True)
    K.area_light((0, Y0 + 1.0, 6.0), (30.0, 5.0), 380.0, "#dfefff", shadow=False, rot=(math.radians(90), 0, 0))
    K.area_light((0, Y1 - 1.0, 6.0), (30.0, 8.0), 260.0, "#fff8ee", shadow=False, rot=(math.radians(-90), 0, 0))
