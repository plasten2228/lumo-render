"""Real 3D clothing geometry for the family (owner 2026-12-19: "develop the geometry itself, not just colours").

Each piece is an accessory mesh glued to a body part (it moves with that part in every animation): jacket panels with
thickness, lapels, a stand-up collar, sleeves with rolled cuffs, belt + metal buckle, pocket flaps, a neck chain, a
nose. Materials carry PBR settings (roughness, metallic, bump from the texture) read by rbx_import.accessory_material.
Coordinates are part-local, the same frame as avatar.json part verts (front of the body is -z).

    python cast/gear.py fam_dad          (run from the engine folder, after fam_cast.py built the avatar)
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.getcwd()


# ---------------------------------------------------------------- meshes
def _poly_prism(pts, z0, z1):
    """Convex polygon pts [(x,y)...] (counter-clockwise seen from -z, the front) extruded from z0 (front) to z1."""
    P = [np.array([x, y]) for x, y in pts]
    V, F, N, U = [], [], [], []
    lo = np.min(P, 0); rng = np.ptp(np.array(P), 0) + 1e-6

    def face(vs, n):
        b = len(V)
        for v in vs:
            V.append(list(v)); N.append(list(n))
            a = np.array(v, float)
            # project onto the two axes the face spans
            ax = sorted(np.argsort(np.abs(n))[:2])
            U.append([float((a[ax[0]] - (-1.3)) / 2.6), float((a[ax[1]] - (-1.3)) / 2.6)])
        for i in range(1, len(vs) - 1):
            F.append([b, b + i, b + i + 1])

    face([(p[0], p[1], z0) for p in P], (0, 0, -1))
    face([(p[0], p[1], z1) for p in reversed(P)], (0, 0, 1))
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        e = b - a; n = np.array([e[1], -e[0]]); n = n / (np.linalg.norm(n) + 1e-9)
        face([(a[0], a[1], z1), (b[0], b[1], z1), (b[0], b[1], z0), (a[0], a[1], z0)], (n[0], n[1], 0))
    return V, F, N, U


def _box(x0, x1, y0, y1, z0, z1):
    return _poly_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)


def _box_yz(x0, x1, y0, y1, z0, z1):
    """Same box, but for side panels (thin in x): build from the front view then it is just a box."""
    return _box(x0, x1, y0, y1, z0, z1)


def _merge(pieces):
    V, F, N, U = [], [], [], []
    for v, f, n, u in pieces:
        b = len(V); V += v; N += n; U += u; F += [[a + b, c + b, d + b] for a, c, d in f]
    return V, F, N, U


def _ring(cx, cz, rx, rz, y0, y1, t, seg=16):
    """A rectangular-ish tube (rounded square) around the limb axis: a rolled cuff or a belt loop."""
    pcs = []
    for i in range(seg):
        a0, a1 = 2 * np.pi * i / seg, 2 * np.pi * (i + 1) / seg
        def sq(a, r1, r2):   # superellipse -> boxy ring that hugs a Roblox block
            c, s = np.cos(a), np.sin(a)
            k = 0.25
            return cx + r1 * np.sign(c) * abs(c) ** k, cz + r2 * np.sign(s) * abs(s) ** k
        x0o, z0o = sq(a0, rx + t, rz + t); x1o, z1o = sq(a1, rx + t, rz + t)
        x0i, z0i = sq(a0, rx, rz); x1i, z1i = sq(a1, rx, rz)
        V = [(x0o, y0, z0o), (x1o, y0, z1o), (x1o, y1, z1o), (x0o, y1, z0o)]
        n = np.array([(x0o + x1o) / 2 - cx, 0, (z0o + z1o) / 2 - cz]); n = n / (np.linalg.norm(n) + 1e-9)
        U = [[i / seg, 0], [(i + 1) / seg, 0], [(i + 1) / seg, 1], [i / seg, 1]]
        top = [(x0i, y1, z0i), (x0o, y1, z0o), (x1o, y1, z1o), (x1i, y1, z1i)]
        bot = [(x0i, y0, z0i), (x1i, y0, z1i), (x1o, y0, z1o), (x0o, y0, z0o)]
        pcs.append(([list(v) for v in V + top + bot],
                    [[0, 2, 1], [0, 3, 2], [4, 6, 5], [4, 7, 6], [8, 10, 9], [8, 11, 10]],
                    [list(n)] * 4 + [[0, 1, 0]] * 4 + [[0, -1, 0]] * 4, U * 3))
    return _merge(pcs)


# ---------------------------------------------------------------- textures (baked detail + bump source)
def leather_tex(path, base=(26, 26, 30), size=768, seed=1):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (size // 4, size // 4)); n = np.array(Image.fromarray(((n * 20) + 128).clip(0, 255).astype('uint8')).resize((size, size), Image.BICUBIC), float)
    g = rng.normal(0, 1, (size, size)) * 6           # fine grain
    im = np.clip(np.array(base, float)[None, None, :] + ((n - 128) * 0.35 + g)[:, :, None], 0, 255)
    img = Image.fromarray(im.astype('uint8'))
    d = ImageDraw.Draw(img)
    for _ in range(26):                              # creases / folds (lighter highlights + dark core)
        x, y = rng.integers(0, size, 2); L = rng.integers(60, 220); a = rng.uniform(-0.6, 0.6) + (np.pi / 2 if rng.random() < .3 else 0)
        x2, y2 = x + L * np.cos(a), y + L * np.sin(a)
        d.line([(x, y), (x2, y2)], fill=tuple(int(c * 2.1) for c in base), width=int(rng.integers(3, 7)))
        d.line([(x + 2, y + 2), (x2 + 2, y2 + 2)], fill=tuple(int(c * 0.45) for c in base), width=2)
    img = img.filter(ImageFilter.GaussianBlur(1.1))
    img.save(path)


def denim_tex(path, base=(46, 58, 92), size=512, seed=2):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size]
    twill = ((xx + yy) % 6 < 3) * 10.0
    g = rng.normal(0, 1, (size, size)) * 9
    im = np.clip(np.array(base, float)[None, None, :] + (twill + g)[:, :, None] - 5, 0, 255)
    img = Image.fromarray(im.astype('uint8')); d = ImageDraw.Draw(img)
    for y in (int(size * .12), int(size * .88)):     # stitch lines
        for x in range(0, size, 14):
            d.line([(x, y), (x + 8, y)], fill=(200, 150, 70), width=3)
    img.save(path)


def flat_tex(path, col, size=64, noise=4, seed=3):
    rng = np.random.default_rng(seed)
    im = np.clip(np.array(col, float)[None, None, :] + rng.normal(0, noise, (size, size, 1)), 0, 255)
    Image.fromarray(im.astype('uint8')).save(path)


# ---------------------------------------------------------------- outfits
def acc(name, part, mesh, tex, pbr, tint=(1, 1, 1)):
    V, F, N, U = mesh
    return dict(id='gear_' + name, name='gear_' + name, part=part, texture=tex, tint=list(tint), pbr=pbr,
                verts=[[round(c, 5) for c in v] for v in V], faces=F, normals=[[round(c, 4) for c in n] for n in N],
                uvs=[[round(c, 4) for c in u] for u in U])


LEATHER = dict(rough=0.6, metal=0.0, bump=0.2)      # 12-19: 0.36+coat glared white under the window light
CLOTH = dict(rough=0.9, metal=0.0, bump=0.3)
DENIM = dict(rough=0.85, metal=0.0, bump=0.25)
METAL = dict(rough=0.22, metal=1.0, bump=0.0)
SKIN = dict(rough=0.55, metal=0.0, bump=0.0)


def cloth_tex(path, base, size=512, seed=4, rib=True):
    """Knit / fleece / suit cloth: soft noise, vertical ribs, darker folds."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:size, 0:size]
    ribs = (np.sin(xx / 3.0) * 7.0) if rib else 0
    n = rng.normal(0, 1, (size // 8, size // 8)); n = np.array(Image.fromarray(((n * 20) + 128).clip(0, 255).astype('uint8')).resize((size, size), Image.BICUBIC), float)
    im = np.clip(np.array(base, float)[None, None, :] + (ribs + (n - 128) * 0.3 + rng.normal(0, 4, (size, size)))[:, :, None], 0, 255)
    img = Image.fromarray(im.astype('uint8')); d = ImageDraw.Draw(img)
    for _ in range(14):
        x, y = rng.integers(0, size, 2); L = rng.integers(50, 160); a = rng.uniform(-0.5, 0.5)
        d.line([(x, y), (x + L * np.cos(a), y + L * np.sin(a))], fill=tuple(int(c * 0.72) for c in base), width=3)
    img.filter(ImageFilter.GaussianBlur(0.8)).save(path)


def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def leather_jacket(d, color=(26, 26, 30), gap=0.30, kind='leather', key='leather', lapels=True, collar=True,
                   pockets=True, sleeves=True, hood=False):
    """Open jacket / cardigan / blazer / vest / hoodie shell: two thick front panels, sides, back, lapels,
    stand-up collar, pocket flaps, hem band, sleeves with rolled cuffs, optional hood. Returns accessories."""
    tex = 'gear_%s.png' % key
    if kind == 'leather':
        leather_tex(os.path.join(d, tex), color); mat = LEATHER
    else:
        cloth_tex(os.path.join(d, tex), color, rib=(kind == 'knit')); mat = CLOTH
    T, W, H, Z = 0.07, 1.15, 1.0, 0.57           # thickness, torso half width/height/depth
    pcs = [
        _box(-W - T, -gap, -H - 0.06, H + 0.02, -Z - T, -Z + 0.005),        # front left panel
        _box(gap, W + T, -H - 0.06, H + 0.02, -Z - T, -Z + 0.005),          # front right panel
        _box(-W - T, W + T, -H - 0.06, H + 0.02, Z - 0.005, Z + T),         # back
        _box(-W - T, -W + 0.005, -H - 0.06, H + 0.02, -Z - T, Z + T),       # left side
        _box(W - 0.005, W + T, -H - 0.06, H + 0.02, -Z - T, Z + T),         # right side
        _box(-W - T, -gap, -H - 0.06, -H + 0.12, -Z - T - 0.03, -Z - T + 0.01),   # hem band L
        _box(gap, W + T, -H - 0.06, -H + 0.12, -Z - T - 0.03, -Z - T + 0.01),     # hem band R
    ]
    if lapels:
        pcs += [
            _poly_prism([(-gap, H + 0.02), (-gap - 0.55, H + 0.02), (-gap - 0.02, H - 0.85)], -Z - T - 0.05, -Z - T + 0.01),  # lapel L
            _poly_prism([(gap + 0.55, H + 0.02), (gap, H + 0.02), (gap + 0.02, H - 0.85)], -Z - T - 0.05, -Z - T + 0.01),    # lapel R
        ]
    if pockets:
        pcs += [
            _box(-0.98, -0.52, -0.38, -0.26, -Z - T - 0.04, -Z - T + 0.01),     # pocket flap L
            _box(0.52, 0.98, -0.38, -0.26, -Z - T - 0.04, -Z - T + 0.01),       # pocket flap R
        ]
    if collar:
        pcs += [
            _box(-W - T, W + T, H - 0.02, H + 0.22, Z - 0.02, Z + T + 0.02),    # collar back
            _box(-W - T, -0.72, H - 0.02, H + 0.2, -Z - T, Z + T),              # collar side L
            _box(0.72, W + T, H - 0.02, H + 0.2, -Z - T, Z + T),                # collar side R
        ]
    torso = _merge(pcs)
    out = [acc('jacket_' + key, 'Torso', torso, tex, mat)]
    if hood:      # hood lying on the back and shoulders
        out.append(acc('hood_' + key, 'Torso', _merge([_box(-0.85, 0.85, H - 0.05, H + 0.32, Z - 0.1, Z + 0.32),
                                                         _box(-0.95, -0.6, H - 0.02, H + 0.2, -0.2, Z + 0.2),
                                                         _box(0.6, 0.95, H - 0.02, H + 0.2, -0.2, Z + 0.2)]), tex, mat))
    for arm, sx in (('Left Arm', 1), ('Right Arm', -1)) if sleeves else ():
        R = 0.57; T = 0.035
        sleeve = _merge([
            _box(-R - T, R + T, -0.5, 1.03, -R - T, -R + 0.005), _box(-R - T, R + T, -0.5, 1.03, R - 0.005, R + T),
            _box(-R - T, -R + 0.005, -0.5, 1.03, -R - T, R + T), _box(R - 0.005, R + T, -0.5, 1.03, -R - T, R + T),
            _box(-R - T, R + T, 1.03 - 0.005, 1.03 + T, -R - T, R + T),     # shoulder cap
            _ring(0, 0, R + T, R + T, -0.6, -0.48, 0.035),                  # rolled cuff
        ])
        out.append(acc('sleeve_%s_%s' % (key, arm[0]), arm, sleeve, tex, mat))
    return out


def jeans_gear(d, color=(42, 53, 80)):
    denim_tex(os.path.join(d, 'gear_denim.png'), color)
    flat_tex(os.path.join(d, 'gear_steel.png'), (190, 192, 198), noise=8)
    flat_tex(os.path.join(d, 'gear_belt.png'), (40, 26, 18), noise=6)
    out = []
    for leg in ('Left Leg', 'Right Leg'):
        out.append(acc('cuff_' + leg[0], leg, _ring(0, 0, 0.58, 0.58, -0.86, -0.7, 0.05), 'gear_denim.png', DENIM))
    W, Z = 1.15, 0.57
    belt = _merge([_box(-W - 0.03, W + 0.03, -1.0, -0.86, -Z - 0.035, -Z + 0.005),
                   _box(-W - 0.03, W + 0.03, -1.0, -0.86, Z - 0.005, Z + 0.035)])
    out.append(acc('belt', 'Torso', belt, 'gear_belt.png', dict(rough=0.4, metal=0.0, bump=0.2)))
    buckle = _merge([_box(-0.16, 0.16, -1.02, -0.84, -Z - 0.07, -Z - 0.03)])
    out.append(acc('buckle', 'Torso', buckle, 'gear_steel.png', METAL))
    return out


def neck_chain(d):
    flat_tex(os.path.join(d, 'gear_silver.png'), (205, 208, 214), noise=6)
    pcs, Z = [], 0.57
    for i in range(18):                     # V-shaped chain of small links resting on the tee
        t = i / 17.0
        x = (-0.30 + 0.60 * t); y = 0.98 - 0.55 * (1 - abs(2 * t - 1))
        s = 0.028 if i % 2 else 0.022
        pcs.append(_box(x - s, x + s, y - s, y + s, -Z - 0.03, -Z - 0.002))
    pcs.append(_box(-0.07, 0.07, 0.30, 0.47, -Z - 0.04, -Z - 0.005))     # tag
    return [acc('chain', 'Torso', _merge(pcs), 'gear_silver.png', METAL)]


def nose(d, skin, head):
    """A small 3D nose so the face has relief (placed between the eyes and mouth of the decal)."""
    flat_tex(os.path.join(d, 'gear_skin.png'), skin, noise=2)
    V = np.array(head['verts'], float); zf = V[:, 2].min(); yc = (V[:, 1].min() + V[:, 1].max()) / 2
    y0, y1 = yc - 0.17, yc + 0.04
    m = _poly_prism([(-0.07, y0), (0.07, y0), (0.03, y1), (-0.03, y1)], zf - 0.09, zf + 0.02)
    return [acc('nose', 'Head', m, 'gear_skin.png', SKIN)]


def floral_tex(path, base=(246, 214, 224), size=512, seed=7):
    """pastel fabric with small five-petal flowers (original print)."""
    from PIL import Image, ImageDraw
    rng = np.random.default_rng(seed); im = Image.new('RGB', (size, size), base); dr = ImageDraw.Draw(im)
    cols = [(236, 120, 150), (250, 250, 250), (140, 190, 120), (248, 196, 90)]
    for _ in range(70):
        x, y = rng.uniform(0, size, 2); r = rng.uniform(7, 12); c = cols[rng.integers(0, 3)]
        for k in range(5):
            a = k * 2 * np.pi / 5
            dr.ellipse([x + r * np.cos(a) - r * 0.6, y + r * np.sin(a) - r * 0.6, x + r * np.cos(a) + r * 0.6, y + r * np.sin(a) + r * 0.6], fill=c)
        dr.ellipse([x - r * 0.4, y - r * 0.4, x + r * 0.4, y + r * 0.4], fill=cols[3])
    im.save(path)


def apron(d):
    """mom's floral apron: bib, waist band and two pocket patches on the torso front."""
    floral_tex(os.path.join(d, 'gear_floral.png'))
    flat_tex(os.path.join(d, 'gear_apronband.png'), (238, 160, 182), noise=3)
    Z = 0.57
    bib = _box(-0.62, 0.62, -1.0, 0.72, -Z - 0.05, -Z - 0.005)
    band = _box(-1.16, 1.16, -0.62, -0.46, -Z - 0.07, Z + 0.07)
    strap = _merge([_box(-0.6, -0.48, 0.72, 1.0, -Z - 0.05, -Z - 0.005), _box(0.48, 0.6, 0.72, 1.0, -Z - 0.05, -Z - 0.005)])
    pocket = _box(-0.32, 0.32, -0.92, -0.66, -Z - 0.075, -Z - 0.04)
    return [acc('apron', 'Torso', bib, 'gear_floral.png', CLOTH), acc('apron_band', 'Torso', _merge([band, strap, pocket]), 'gear_apronband.png', CLOTH)]


def mustache(d, color=(70, 60, 55)):
    flat_tex(os.path.join(d, 'gear_stache.png'), color, noise=3)
    return [acc('stache', 'Head', _box(-0.30, 0.30, -0.22, -0.08, -0.62, -0.55), 'gear_stache.png', CLOTH)]


DRESS = {
    'fam_dad': lambda d, av: leather_jacket(d) + jeans_gear(d) + neck_chain(d),
    'fam_mom': lambda d, av: leather_jacket(d, hexc('#E3C2B4'), 0.48, 'knit', 'knit', lapels=False, collar=False) + apron(d),
    'fam_grandma': lambda d, av: leather_jacket(d, hexc('#C7A8DE'), 0.46, 'knit', 'knit', lapels=False, collar=False),
    'fam_grandpa': lambda d, av: leather_jacket(d, hexc('#7A5430'), 0.12, 'knit', 'vest', lapels=True, collar=False,
                                                pockets=False, sleeves=False) + jeans_gear(d, (110, 78, 50)),
    'fam_kid': lambda d, av: leather_jacket(d, hexc('#1F2A44'), 0.40, 'fleece', 'hoodie', lapels=False, collar=False,
                                            pockets=False, hood=True) + jeans_gear(d, (70, 100, 150)),
    'fam_sis': lambda d, av: leather_jacket(d, hexc('#B07A8C'), 0.40, 'fleece', 'hoodie', lapels=False, collar=False,
                                            pockets=True, hood=False) + jeans_gear(d, (34, 35, 42)),
    'fam_rich': lambda d, av: leather_jacket(d, hexc('#5E1A2B'), 0.32, 'suit', 'suit', collar=False) + neck_chain(d),
    'fam_biker': lambda d, av: leather_jacket(d) + jeans_gear(d, (35, 37, 43)) + neck_chain(d),
    'fam_gym': lambda d, av: [],
    'fam_goof': lambda d, av: [],

}


def dress(n):
    d = os.path.join(ROOT, 'assets', 'avatars_classic', n)
    av = json.load(open(os.path.join(d, 'avatar.json')))
    av['accessories'] = [a for a in av['accessories'] if not str(a.get('id', '')).startswith('gear_')]
    new = DRESS[n](d, av)
    # gear on a resized body: follow the part's real size (wide_body / height scaled the part verts)
    for a in new:
        P = np.array(av['parts'][a['part']]['verts'], float)
        half = (P.max(0) - P.min(0)) / 2
        ref = {'Torso': np.array([1.15, 1.0, 0.57]), 'Head': None}.get(a['part'], np.array([0.57, 1.0, 0.57]))
        if ref is not None:
            k = half / ref
            a['verts'] = (np.array(a['verts']) * k).round(5).tolist()
    av['accessories'] += new
    json.dump(av, open(os.path.join(d, 'avatar.json'), 'w'))
    print('gear ->', n, ', '.join(a['name'] for a in new))


if __name__ == '__main__':
    for n in sys.argv[1:] or list(DRESS):
        dress(n)
