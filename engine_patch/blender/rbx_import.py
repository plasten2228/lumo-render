"""Blender side: build a posable R6 avatar from assets/avatars/<name>/avatar.json.

Roblox space (x right, y up, -z forward, studs) -> Blender (x, -z, y). 1 stud = 1 unit.
The avatar faces Blender +Y.

Returned rig: dict with 'root' (empty at the feet) and 'joints' {part name: empty}.
Rotate a joint empty to pose that limb (R6 parts are rigid, exactly like in Roblox).
"""
import json
import os

import bpy
from mathutils import Vector


def conv(p):
    return Vector((p[0], -p[2], p[1]))


def lin(c):
    """sRGB 0..1 -> linear, for colours typed in as hex."""
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c[:3])


def _image(path):
    img = bpy.data.images.load(path, check_existing=True)
    return img


def _principled(name, roughness=0.6):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    return mat, nt, bsdf


def _tex_node(nt, path, interpolation="Linear"):
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = _image(path)
    node.interpolation = interpolation
    node.extension = "EXTEND"
    return node


def body_material(name, tex_path):
    mat, nt, bsdf = _principled(name, 0.62)
    tex = _tex_node(nt, tex_path)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def head_material(name, face_path, color):
    """Skin colour with the face decal alpha-blended on top (how Roblox draws faces)."""
    mat, nt, bsdf = _principled(name, 0.62)
    color = lin(color)
    tex = _tex_node(nt, face_path, "Cubic")
    tex.extension = "CLIP"
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    # Mix node (RGBA mode): inputs 0=Factor, 6=A colour, 7=B colour; outputs 2=colour result
    mix.inputs[6].default_value = (color[0], color[1], color[2], 1)
    nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
    nt.links.new(tex.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    return mat


def accessory_material(name, tex_path, tint, pbr=None):
    pbr = pbr or {}
    mat, nt, bsdf = _principled(name, pbr.get("rough", 0.7))
    if pbr.get("metal"):
        bsdf.inputs["Metallic"].default_value = pbr["metal"]
    tint = lin(tint)
    if tex_path:
        tex = _tex_node(nt, tex_path)
        if tuple(round(t, 3) for t in tint) != (1, 1, 1):
            mul = nt.nodes.new("ShaderNodeMix")
            mul.data_type = "RGBA"
            mul.blend_type = "MULTIPLY"
            mul.inputs[0].default_value = 1
            mul.inputs[7].default_value = (tint[0], tint[1], tint[2], 1)
            nt.links.new(tex.outputs["Color"], mul.inputs[6])
            nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
        else:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if pbr.get("bump"):
            bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = pbr["bump"]
            bmp.inputs["Distance"].default_value = 0.02
            nt.links.new(tex.outputs["Color"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = (tint[0], tint[1], tint[2], 1)
    return mat


def make_mesh(name, g, material, collection):
    me = bpy.data.meshes.new(name)
    me.from_pydata([conv(v) for v in g["verts"]], [], g["faces"])
    uv = me.uv_layers.new(name="UVMap")
    uvs = g["uvs"]
    for loop in me.loops:
        u, v = uvs[loop.vertex_index]
        uv.data[loop.index].uv = (u, 1.0 - v)
    for p in me.polygons:
        p.use_smooth = True
    me.validate()
    me.update()
    if len(me.vertices) == len(g["normals"]):
        try:
            me.normals_split_custom_set_from_vertices([conv(n).normalized() for n in g["normals"]])
        except Exception as e:  # keep going with auto normals
            print("custom normals skipped for", name, e)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    collection.objects.link(ob)
    return ob


def _empty(name, collection, size=0.3):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    collection.objects.link(e)
    return e


ROUND_HEAD = float(os.environ.get("ROUND_HEAD", 0))   # Lumo 2026-12-16: classic soft round head (superellipse
SOFT_LIMBS = float(os.environ.get("SOFT_LIMBS", 0.09))  # cross-section) + bevelled limbs, like the competitors


def _round_head(p):
    """push the head's horizontal cross-section from a square to a superellipse (n=ROUND_HEAD)"""
    if ROUND_HEAD <= 0:
        return p
    import math as _m
    v = [list(x) for x in p["verts"]]
    xs = [a[0] for a in v]; zs = [a[2] for a in v]
    cx, cz = (max(xs) + min(xs)) / 2, (max(zs) + min(zs)) / 2
    sx, sz = (max(xs) - min(xs)) / 2, (max(zs) - min(zs)) / 2
    n = ROUND_HEAD
    for a in v:
        x, z = (a[0] - cx) / sx, (a[2] - cz) / sz
        r = max(abs(x), abs(z))
        if r < 1e-6:
            continue
        th = _m.atan2(z, x)
        c, s_ = abs(_m.cos(th)), abs(_m.sin(th))
        k = (1.0 / max(c, s_)) / ((c ** n + s_ ** n) ** (-1.0 / n))
        k = 1.0 / k                                  # superellipse radius / square radius at this angle
        a[0] = cx + x * k * sx * 1.06; a[2] = cz + z * k * sz * 1.06
    nm = []
    for a, n0 in zip(v, p.get("normals") or [[0, 0, 0]] * len(v)):
        x, z = (a[0] - cx) / (sx * 1.06), (a[2] - cz) / (sz * 1.06)
        gx = (1 if x >= 0 else -1) * abs(x) ** (n - 1) / sx
        gz = (1 if z >= 0 else -1) * abs(z) ** (n - 1) / sz
        g = _m.hypot(gx, gz)
        h = _m.hypot(n0[0], n0[2])
        if g < 1e-9 or h < 1e-6:
            nm.append(list(n0)); continue
        nm.append([gx / g * h, n0[1], gz / g * h])      # keep the top/bottom roll, curve the sides
    q = dict(p); q["verts"] = v; q["normals"] = nm if p.get("normals") else []
    return q


HEAD_N = float(os.environ.get("HEAD_N", 0))


def _round_head_mesh(ob):
    """classic soft head: subdivide the head, push its horizontal section to a superellipse, smooth normals"""
    import bmesh, math as _m
    me = ob.data
    try:
        me.free_normals_split() if hasattr(me, "free_normals_split") else None
    except Exception:
        pass
    if me.has_custom_normals:
        bpy.context.view_layer.objects.active = ob
        me.normals_split_custom_set([(0, 0, 0)] * len(me.loops))
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    sx, sy = (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
    n = HEAD_N
    for v in bm.verts:
        x, y = (v.co.x - cx) / sx, (v.co.y - cy) / sy
        if abs(x) + abs(y) < 1e-6:
            continue
        th = _m.atan2(y, x); c, s_ = abs(_m.cos(th)), abs(_m.sin(th))
        k = max(c, s_) * (c ** n + s_ ** n) ** (-1.0 / n)
        v.co.x = cx + x * k * sx * 1.05; v.co.y = cy + y * k * sy * 1.05
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if me.has_custom_normals:
        me.normals_split_custom_set([(0, 0, 0)] * len(me.loops))


def _soften(ob):
    if SOFT_LIMBS <= 0:
        return
    for poly in ob.data.polygons:
        poly.use_smooth = False
    m = ob.modifiers.new("soft", "BEVEL")
    m.width = SOFT_LIMBS; m.segments = 3; m.limit_method = "ANGLE"; m.harden_normals = True


def import_avatar(avatar_dir, name=None):
    data = json.load(open(os.path.join(avatar_dir, "avatar.json")))
    name = name or data["name"]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)

    root = _empty(name + "_root", col, 1.0)          # at the feet
    parts, joints = {}, {}
    body_mats = {}

    def body_mat_for(tex):
        if tex not in body_mats:          # R6: one atlas (body.png); R15: one texture per limb (limb_*.png)
            body_mats[tex] = body_material("%s_%s" % (name, tex[:-4]), os.path.join(avatar_dir, tex))
        return body_mats[tex]

    # Torso first, then everything hanging off it
    order = sorted(data["parts"], key=lambda k: data["parts"][k]["parent"] is not None)
    for pname in order:
        p = data["parts"][pname]
        if p["texture"] == "body.png" or p["texture"].startswith("limb_"):
            mat = body_mat_for(p["texture"])
        else:
            mat = head_material(name + "_head", os.path.join(avatar_dir, p["texture"]), p["color"])
        joint = _empty("%s_%s_joint" % (name, pname), col)
        ob = make_mesh("%s_%s" % (name, pname), p, mat, col)
        if pname == "Head" and HEAD_N > 0:
            _round_head_mesh(ob)
        if pname != "Head" and len(p["verts"]) < 200:
            if p.get("normals"):
                ob.data.normals_split_custom_set([(0, 0, 0)] * len(ob.data.loops))
            _soften(ob)
        if p["parent"] is None:
            joint.parent = root
            joint.location = conv(p["center"]) + Vector((0, 0, 3.0))   # torso centre is 3 studs above the feet
            ob.parent = joint
        else:
            joint.parent = parts[p["parent"]]
            joint.location = conv(p["pivot"])
            ob.parent = joint
            ob.location = conv(p["center"]) - conv(p["pivot"])
        parts[pname], joints[pname] = ob, joint

    for a in data["accessories"]:
        tex = os.path.join(avatar_dir, a["texture"]) if a["texture"] else None
        mat = accessory_material("%s_acc_%s" % (name, a["id"]), tex, a["tint"], a.get("pbr"))
        ob = make_mesh("%s_%s" % (name, a["name"]), a, mat, col)
        ob.parent = parts[a["part"]]

    return dict(root=root, joints=joints, parts=parts, collection=col, height=data.get("height", 1.0),
                type=data.get("rig", "R6"), root_part=data.get("root_part", "Torso"), data=data)
