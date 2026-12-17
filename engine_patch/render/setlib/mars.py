"""mars: a colony on Mars (saved set; metadata in mars.json; Lumo 2026-12-17, cloned from moon.py).

Grey dusty ground with craters, white dome houses with warm windows behind the actors (-y), a flag, rocks, and the
big blue-green Earth low in the black starry sky behind them. Use the beat look override from the story's plan
(bright white sun, no haze) so faces read like daytime while the sky stays black.
Big crater for jumping at (-10, 2).
"""
import math

import bpy
import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, hexcol

BIG_CRATER = (-10.0, 2.0, 4.0)


def _torus(name, x, y, R, r, material, z=0.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=8,
                                     location=(x, y, z))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (1.0, 1.0, 0.45)
    ob.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return ob


def _sphere(name, loc, r, material, seg=48, ring=24):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=ring, location=loc)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return ob


def _disc(name, x, y, r, material, z=0.02):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.04, vertices=40, location=(x, y, z))
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(material)
    return ob


def _earth_mat():
    m = bpy.data.materials.new("earth")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    L = nt.links.new
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 3.0
    L(tc.outputs["Generated"], nz.inputs["Vector"])
    land = nt.nodes.new("ShaderNodeValToRGB")
    land.color_ramp.elements[0].position, land.color_ramp.elements[1].position = 0.52, 0.56
    land.color_ramp.elements[0].color = hexcol("#1f6fd6")
    land.color_ramp.elements[1].color = hexcol("#3fae4a")
    L(nz.outputs["Fac"], land.inputs["Fac"])
    cl = nt.nodes.new("ShaderNodeTexNoise")
    cl.inputs["Scale"].default_value = 4.5
    cl.inputs["Detail"].default_value = 3.0
    L(tc.outputs["Generated"], cl.inputs["Vector"])
    clr = nt.nodes.new("ShaderNodeValToRGB")
    clr.color_ramp.elements[0].position, clr.color_ramp.elements[1].position = 0.56, 0.66
    L(cl.outputs["Fac"], clr.inputs["Fac"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L(clr.outputs["Color"], mix.inputs["Factor"])
    L(land.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (1, 1, 1, 1)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.6
    L(mix.outputs[2], em.inputs["Color"])
    L(em.outputs[0], out.inputs["Surface"])
    return m


def build(rng, lk):
    dust = _noise_mat("mars_dust", "#a4482a", "#d27a4a", scale=14.0, rough=0.95, bump=0.35, detail=6, speck="#6e2a17")
    plane("mars_ground", -900, -900, 900, 900, 0.0, dust)
    rim = _noise_mat("mars_rim", "#b45a35", "#d98a5c", scale=20.0, rough=0.95, bump=0.3)
    pit = mat("mars_pit", "#7a3019", 0.95)
    craters = [BIG_CRATER, (7.5, -8.0, 2.2), (-4.0, -16.0, 3.0), (18.0, 3.5, 2.6), (-22.0, -6.0, 3.4), (26.0, -18.0, 4.5),
               (-34.0, -22.0, 5.0), (4.0, 14.0, 2.0), (-16.0, 16.0, 3.0), (34.0, 10.0, 3.6)]
    for k, (x, y, R) in enumerate(craters):
        _disc("crater_pit%d" % k, x, y, R * 0.92, pit)
        _torus("crater_rim%d" % k, x, y, R, R * 0.16, rim)
    for k in range(60):                                  # small craters + rocks scattered around
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(9, 120)
        x, y = d * math.cos(a), d * math.sin(a)
        if abs(x) < 22 and -7 < y < 8:
            continue
        if k % 2:
            _torus("crater_s%d" % k, x, y, rng.uniform(0.8, 2.0), 0.18, rim)
    B = Batch("moon_rocks")
    rock = mat("mars_rock", "#7c2f1a", 0.95)
    for k in range(40):
        a, d = rng.uniform(0, 2 * math.pi), rng.uniform(8, 90)
        x, y = d * math.cos(a), d * math.sin(a)
        if (abs(x) < 20 and -6 < y < 7) or (abs(x) < 45 and y > -8):
            continue
        s = rng.uniform(0.4, 1.4)
        B.cone((x, y, 0.0), s, s * 0.35, s * 0.9, rock, sides=6, rot=rng.uniform(0, 1))
    # dome houses with warm windows (the neighbourhood behind the actors)
    shell = mat("dome_shell", "#f2f3f7", 0.35)
    glow = emit_mat("dome_window", "#ffd27a", 2.4)
    door = mat("dome_door", "#3a6fd8", 0.5)
    domes = [(-15.0, -14.0, 6.0, 20), (14.0, -16.0, 7.0, -15), (-34.0, -30.0, 9.0, 25), (32.0, -36.0, 8.0, -25),
             (0.0, -42.0, 10.0, 0), (-50.0, -8.0, 7.0, 60), (52.0, -10.0, 7.5, -60), (-6.0, 28.0, 6.0, 180), (24.0, 24.0, 6.5, 200)]
    W = Batch("dome_bits")
    for k, (x, y, r, yaw) in enumerate(domes):
        _sphere("dome%d" % k, (x, y, 0.0), r, shell)
        a = math.radians(yaw)
        fx, fy = -math.sin(a), math.cos(a)               # front of the dome faces the stage
        W.box((x + fx * r * 0.97, y + fy * r * 0.97, r * 0.22), (r * 0.36, 0.3, r * 0.44), door, yaw=yaw)
        for s in (-1, 1):
            b = a + s * 0.55
            wx, wy = x - math.sin(b) * r * 0.86, y + math.cos(b) * r * 0.86
            W.box((wx, wy, r * 0.48), (r * 0.26, 0.3, r * 0.2), glow, yaw=yaw + math.degrees(s * 0.55))
        W.box((x, y, r + 0.9), (0.18, 0.18, 1.8), mat("antenna", "#c9ccd6", 0.4))
    W.build()
    # flag on the hill + a little rover-ish cart
    F = Batch("moon_flag")
    F.box((9.0, -6.5, 2.4), (0.18, 0.18, 4.8), mat("pole", "#d9dbe2", 0.3))
    F.box((10.0, -6.5, 4.2), (2.0, 0.08, 1.2), mat("flag", "#2f7de1", 0.6))
    F.box((10.0, -6.45, 4.2), (0.8, 0.08, 0.5), mat("flag_star", "#ffd23f", 0.6))
    F.build()
    B.build()
    # the Earth, big and low in the sky behind the neighbourhood
    _sphere("earth", (90.0, -420.0, 120.0), 16.0, _earth_mat(), seg=64, ring=32)
