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

MODELS = os.path.join(os.path.dirname(TEX), "models")


def ph(mid, pos, yaw=0.0, scale=4.0, z=0.0):
    """A Poly Haven CC0 model (assets/models/<id>/<id>_1k.gltf): metres -> studs (x scale), front (-Y) turned by
    yaw degrees (0 = faces away from the camera, 180 = faces the camera, 90 = faces +x), base on z."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, mid, mid + "_1k.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("ph_" + mid, None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    root.scale = (scale, scale, scale)
    root.rotation_euler = (0.0, 0.0, math.radians(yaw))
    root.location = (pos[0], pos[1], z)
    return root



def soft(name, center, size, material, bevel=0.3, subdiv=2, wrinkle=0.0, seed=0):
    """A soft cushion-like block (mattress, duvet, pillow, headboard): bevelled + subdivided, optional cloth
    wrinkles (noise displace). center = (x, y, z_center), size = (sx, sy, sz) in studs."""
    me = bpy.data.meshes.new(name)
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    v = [(x, y, z) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me.from_pydata(v, [], f)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = center
    bv = ob.modifiers.new("bevel", "BEVEL")
    bv.width = min(bevel, sx * 0.95, sy * 0.95, sz * 0.95)
    bv.segments = 4
    if wrinkle:
        sd0 = ob.modifiers.new("sub0", "SUBSURF")
        sd0.levels = sd0.render_levels = 3
        tex = bpy.data.textures.new(name + "_wr", "CLOUDS")
        tex.noise_scale = 0.9
        tex.noise_depth = 2
        dp = ob.modifiers.new("wrinkle", "DISPLACE")
        dp.texture = tex
        dp.strength = wrinkle
        dp.mid_level = 0.5
    sd = ob.modifiers.new("smooth", "SUBSURF")
    sd.levels = sd.render_levels = subdiv
    for poly in me.polygons:
        poly.use_smooth = True
    return ob



def photo(name, img, center, w, h, facing="+y"):
    """A framed photo print: an image plane (UV-mapped) facing +x/-x/+y/-y, centred on center."""
    cx, cy, cz = center
    a, b = w / 2, h / 2
    if facing in ("+y", "-y"):
        sg = 1 if facing == "+y" else -1
        v = [(cx - a * sg, cy, cz - b), (cx + a * sg, cy, cz - b), (cx + a * sg, cy, cz + b), (cx - a * sg, cy, cz + b)]
    else:
        sg = 1 if facing == "+x" else -1
        v = [(cx, cy + a * sg, cz - b), (cx, cy - a * sg, cz - b), (cx, cy - a * sg, cz + b), (cx, cy + a * sg, cz + b)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    im = bpy.data.images.load(os.path.join(TEX, "photos", img + "_col.jpg"), check_existing=True)
    iw, ih = im.size[0] or 1, im.size[1] or 1
    r = (w / h) / (iw / ih)                       # crop the image to the frame's shape (no stretching)
    su, sv = (1.0, 1.0 / r) if r > 1 else (r, 1.0)
    u0, v0 = (1 - su) / 2, (1 - sv) * 0.8         # keep the top (faces) when cropping height
    for i, c in enumerate(((u0, v0), (u0 + su, v0), (u0 + su, v0 + sv), (u0, v0 + sv))):
        uv.data[i].uv = c
    m = bpy.data.materials.new(name + "_m")
    m.use_nodes = True
    nt = m.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = 0.35
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = im
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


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
    floor = tmat("fh_floor", "floorwood", tile=9.0, rough=0.45, normal=0.4, tint="#c49a6c", tint_mix=1.0)
    plane("fh_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, floor)
    wall = tmat("fh_wall", "plaster", tile=10.0, tint="#efe2c4", tint_mix=0.85, rough=0.9, normal=0.25, bright=0.03)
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

    for k, (x, z, w, h), who in zip(range(4), ((-3.0, 7.0, 2.2, 2.8), (0.0, 7.4, 2.6, 2.0), (3.0, 7.0, 2.2, 2.8), (0.0, 5.3, 1.6, 1.2)),
                                    ("dad", "family", "grandpa", "mom")):
        cutaway([photo("fh_photo%d" % k, who, (x, Y0 + 0.52, z), w - 0.15, h - 0.15, "+y")], (0, Y0, 0), (0, 1, 0))
    cutaway([photo("fh_photo_big", "family", (X0 + 0.52, 2.0, 6.5), 6.3, 3.3, "+x")], (X0, 0, 0), (1, 0, 0))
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
    T.build()
    for x in range(-8, 9, 4):                                # real tufted dining chairs (seat ~1.55 studs)
        ph("dining_chair_02", (x, -10.0), yaw=180, scale=3.4)

    # living corner: real CC0 furniture (Poly Haven, owner 12-18: "design it all in Blender with materials")
    ph("sofa_02", (X0 + 2.0, 3.0), yaw=90, scale=4.6)
    ph("coffee_table_round_01", (X0 + 6.6, 3.0), scale=3.4)
    ph("potted_plant_01", (-12.6, Y0 + 1.6), scale=4.2)
    ph("wooden_display_shelves_01", (X0 + 2.4, Y0 + 1.0), yaw=90, scale=4.0)     # back-left corner shelf
    ph("book_encyclopedia_set_01", (X0 + 0.9, Y0 + 1.0), scale=4.0, z=6.25)
    ph("ceramic_vase_01", (X0 + 3.6, Y0 + 1.0), scale=4.0, z=6.25)
    ph("ArmChair_01", (X0 + 6.8, 8.6), yaw=-135, scale=3.8)
    ph("chess_set", (X0 + 6.6, 3.0), scale=2.6, z=1.67)
    ph("brass_vase_01", (X0 + 7.6, 4.0), scale=3.0, z=1.67)
    for y in (-4.0, 0.0, 4.0):                                  # bar stools at the kitchen counter
        ph("bar_chair_round_01", (X1 - 4.9, y), yaw=90, scale=4.4)
    ph("ceramic_vase_03", (X1 - 1.4, 5.0), scale=4.0, z=3.7)
    ph("brass_vase_01", (X1 - 1.4, -6.0), scale=3.0, z=3.7)
    ph("book_encyclopedia_set_01", (X1 - 1.0, -3.0), yaw=90, scale=3.0, z=3.7)
    ph("side_table_01", (X0 + 1.6, -2.4), yaw=90, scale=4.0)
    ph("potted_plant_04", (X0 + 1.6, -2.4), scale=4.5, z=2.2)
    ph("wall_clock", (X0 + 0.45, -8.4), yaw=90, scale=4.0, z=9.4)
    TVB = Batch("fh_tv")                                   # modern wall-mounted flat TV over a low walnut console
    walnut = tmat("fh_walnut", "tablewood", tile=5.0, tint="#4a3324", tint_mix=0.7, rough=0.5, normal=0.3)
    TVB.box((X0 + 1.0, -8.4, 1.0), (1.8, 7.0, 1.6), walnut)
    TVB.box((X0 + 1.92, -8.4, 1.0), (0.04, 6.8, 0.05), frame)
    TVB.box((X0 + 0.45, -8.4, 5.4), (0.15, 6.6, 3.8), mat("fh_tvpanel", "#0b0c0f", 0.25))
    TVB.box((X0 + 0.54, -8.4, 5.4), (0.02, 6.4, 3.6), emit_mat("fh_tvscreen", "#2b4f8f", 0.9))
    cutaway(TVB.build(), (X0, 0, 0), (1, 0, 0))   # hidden when the camera is behind the left wall
    ph("gaming_console", (X0 + 1.2, -6.6), yaw=90, scale=4.0, z=1.8)
    ph("potted_plant_04", (X0 + 1.2, -10.6), scale=4.0, z=1.8)
    ph("potted_plant_02", (X1 - 1.8, 8.6), scale=3.8)
    L = Batch("fh_living")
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
