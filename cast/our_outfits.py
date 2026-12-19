"""The Lamp cast in OUR OWN clothes: copy a bundled town-story-engine character (body, hair, face) and repaint its
body texture with the engine's own painted-outfit styles (rbx/outfit.py), using the part meshes stored in avatar.json
(no Roblox install and no catalog clothing needed). Run from kitroot/town-story-engine:
  python3 /home/user/ice-king/project/lamp/cast/our_outfits.py
"""
import json, os, shutil, sys
import numpy as np
from PIL import Image
ROOT = os.getcwd(); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rbx import outfit
BUILT = os.path.join(ROOT, 'assets', 'avatars_classic'); SPECS = os.path.join(ROOT, 'avatars_classic')
PMAP = {'Torso': 'torso', 'Left Arm': 'left_arm', 'Right Arm': 'right_arm', 'Left Leg': 'left_leg', 'Right Leg': 'right_leg'}

CAST = {   # new name: (bundled base, role, outfit, height or None)
  'lp_leo':     ('red',       'Leo, the best hider',  dict(top=dict(style='hoodie', color='#1E9BB8', trim='#167C94', deco='lamp', zip='#167C94'), bottom=dict(style='shorts', color='#F2B134', shoes='#E8513A', sole='#FFFFFF', accent='#FFFFFF')), None),
  'lp_pip':     ('zoe',       'Pip, 4, little sister', dict(top=dict(style='dress', color='#FF8FC0', trim='#FFFFFF', sleeves='short', deco='dots'), bottom=dict(style='skirt', color='#FF8FC0', shoes='#B9A2E8', sole='#FFFFFF')), 0.85),
  'lp_mom':     ('mom',       'Mom',                  dict(top=dict(style='jacket', color='#2A9D8F', trim='#23867A', inner='#F6F1E6', deco='apron', fabric='knit'), bottom=dict(style='slacks', color='#2B3A67', shoes='#C63C36', sole='#F4EFE6', belt='#5A3A22')), None),
  'lp_grandpa': ('gary',      'Grandpa (bowling shirt)', dict(top=dict(style='tee', color='#2F7F8A', trim='#F2E3C2', sleeves='short', deco='bowling', pocket=True), bottom=dict(style='slacks', color='#7A5A3A', shoes='#3A2A20', sole='#2A2018', belt='#2A1A10', cuffs=True)), 1.15),
  'lp_mayor':   ('mayor',     'Mayor Gruff, 12 ft',   dict(top=dict(style='suit', color='#5B2A86', inner='#FFFFFF', tie='#F0C24A', deco='sash', pocket=True), bottom=dict(style='slacks', color='#3D1C5C', shoes='#1C1C22', sole='#111111', belt='#1C1C22')), 1.2),
  'lp_brother': ('principal', 'the mayor\'s brother', dict(top=dict(style='suit', color='#7A2E3A', inner='#FFFFFF', tie='#1C1C22'), bottom=dict(style='slacks', color='#3A1A20', shoes='#1C1C22', sole='#111111')), 1.2),
  'lp_kevin':   ('milo',      'Kevin (beanbag)',      dict(top=dict(style='jacket', inner='#1C1C22', color='#F4F4F6', trim='#E6E6EA', fabric='puffer'), bottom=dict(style='jeans', color='#2E2F36', shoes='#FFFFFF', accent='#1C1C22', cargo=True)), None),
  'lp_maya':    ('mia',       'a kid',                dict(top=dict(style='stripes', color='#3AA55A', trim='#F2F2EE', fabric='knit'), bottom=dict(style='jeans', color='#2B2B33', shoes='#FFFFFF', cuffs=True, accent='#3AA55A')), None),
  'lp_sam':     ('jax',       'a kid',                dict(top=dict(style='hoodie', color='#F2C230', trim='#E0A820', zip='#1C1C22', fabric='fleece'), bottom=dict(style='shorts', color='#2F4F8A', shoes='#FFFFFF', accent='#F2C230')), None),
  'lp_mail':    ('fogg',      'the mailman',          dict(top=dict(style='shirt_tie', color='#4A78B8', tie='#2B3A67', sleeves='short', deco='mail', pocket=True), bottom=dict(style='slacks', color='#2B3A67', shoes='#1C1C22', belt='#1C1C22', cargo=True)), 1.15),
  'lp_teacher': ('teacher',   'the teacher',          dict(top=dict(style='jacket', color='#C86AD8', trim='#A855B8', inner='#FFFFFF', deco='buttons'), bottom=dict(style='skirt', color='#3A3550', shoes='#1C1C22')), 1.15),
  'lp_grandma': ('grandma',   'a neighbour',          dict(top=dict(style='sweater', color='#D94D45', trim='#B83C36', fabric='knit'), bottom=dict(style='skirt', color='#2A9D8F', shoes='#C63C36')), 1.1),
  'lp_dad':     ('dad',       'a dad',                dict(top=dict(style='jacket', color='#3C6E5A', trim='#2D5546', inner='#ECE6D8', zip='#C9CDD2', collar='#2D5546', fabric='camo'), bottom=dict(style='slacks', color='#6B6A4A', shoes='#3A2A20', belt='#2A1A10', cargo=True)), None),
  'lp_kai':     ('kai',       'a kid',                dict(top=dict(style='jacket', color='#3A5BA8', trim='#2A4580', inner='#F2F2EE', fabric='plaid', c1='#14203F', c2='#E8E8E8'), bottom=dict(style='jeans', color='#2F4F6A', shoes='#F2F2F2', cargo=True, accent='#3A7BD5')), None),
}

# Leo must not look like the kit's 'red' (owner 2026-12-16): no bear beanie, ginger hair, teal hoodie, yellow shorts
SKIN_DEFAULT = '#F2CBA6'                                       # light beige (most of the competitors' cast)
SKIN = {'lp_sam': '#F5CD30', 'lp_mail': '#EBC199', 'lp_dad': '#EDC39C', 'lp_grandpa': '#F0CDB0',
        'lp_grandma': '#F3D3BA', 'lumo_girl': '#F6D5B6', 'lp_maya': '#F6D5B6', 'lp_mom': '#F4D0B0'}
LOOK = {'lp_leo': dict(drop=['Beanie'], hair_tint=[1.0, 0.55, 0.25]),
        'lp_pip': dict(hair_tint=[0.75, 0.45, 0.25]),
        'lp_mail': dict(drop=['Kawaii']),
        'lp_kevin': dict(hair_lift=[0, 0.2, 0.1])}


def deco_top(part, x, y, z, nz, ny, S):
    """outfit._top + role details that tell who a character is (top.deco)."""
    out = outfit._top(part, x, y, z, nz, ny, S)
    d = S['top'].get('deco'); C = outfit.rgb
    front, back = nz < -0.5, nz > 0.5
    if not d:
        return out
    if part == 'torso':
        if d == 'lamp':                       # Leo's sign: a yellow bulb on the hoodie
            bulb = front & ((x / 0.24) ** 2 + ((y - 0.12) / 0.27) ** 2 < 1)
            out[bulb] = C('#FFD23F'); out[front & ((x / 0.12) ** 2 + ((y - 0.18) / 0.12) ** 2 < 1)] = C('#FFF3B0')
            out[front & (np.abs(x) < 0.12) & (y < -0.12) & (y > -0.30)] = C('#9AA0A6')
            out[front & (np.abs(x) < 0.12) & (np.abs(y + 0.21) < 0.015)] = C('#5F6368')
        if d == 'dots':
            dot = (((x * 4.5) % 1 - 0.5) ** 2 + ((y * 4.5) % 1 - 0.5) ** 2) < 0.05
            out[dot & (np.abs(nz) > 0.5)] = C('#FFFFFF')
        if d == 'bowling':                    # two-tone bowling shirt: cream panels + a pin badge
            out[(np.abs(np.abs(x) - 0.45) < 0.11) & (np.abs(nz) > 0.5)] = C('#F2E3C2')
            out[front & ((x + 0.42) ** 2 + (y - 0.42) ** 2 < 0.012)] = C('#FFFFFF')
            out[front & ((x + 0.42) ** 2 + (y - 0.36) ** 2 < 0.004)] = C('#C0392B')
        if d == 'sash':                       # mayor: gold sash shoulder to hip, with a star
            out[(np.abs(y - 0.95 * x) < 0.14) & (np.abs(nz) > 0.5)] = C('#F0C24A')
            out[front & ((x - 0.0) ** 2 + (y - 0.0) ** 2 < 0.012)] = C('#B8860B')
        if d == 'mail':                       # mailman: bag strap + round badge
            out[(np.abs(y + 0.95 * x) < 0.075) & (np.abs(nz) > 0.5)] = C('#7A4E2D')
            out[front & ((x - 0.45) ** 2 + (y - 0.45) ** 2 < 0.018)] = C('#FFFFFF')
            out[front & ((x - 0.45) ** 2 + (y - 0.45) ** 2 < 0.007)] = C('#D93025')
        if d == 'medal':                      # champion: gold medal on a blue ribbon + chest stripe
            out[(np.abs(y - 0.30) < 0.07) & (np.abs(nz) > 0.5)] = C('#FFFFFF')
            rib = front & (np.abs(np.abs(x) - (0.75 - y) * 0.35) < 0.05) & (y > -0.05) & (y < 0.8)
            out[rib] = C('#1D4ED8')
            out[front & (x ** 2 + (y + 0.15) ** 2 < 0.035)] = C('#F4B400')
            out[front & (x ** 2 + (y + 0.15) ** 2 < 0.012)] = C('#FFD54F')
        if d == 'buttons':                    # teacher cardigan: buttons + name tag
            for by in (0.45, 0.15, -0.15, -0.45):
                out[front & ((x - 0.07) ** 2 + (y - by) ** 2 < 0.004)] = C('#FFFFFF')
            out[front & (np.abs(x + 0.45) < 0.16) & (np.abs(y - 0.45) < 0.08)] = C('#FFFFFF')
            out[front & (np.abs(x + 0.45) < 0.16) & (np.abs(y - 0.45) < 0.08) & (np.abs(y - 0.45) > 0.05)] = C('#D93025')
        if d == 'bomber':                     # channel hero: open bomber jacket, yellow rib hem/collar, bulb logo on the tee
            out[(np.abs(nz) > 0.5) & (y < -0.82)] = C('#F2B134')
            out[front & (np.abs(x) < 0.30)] = C('#1B1B22')
            out[front & (np.abs(np.abs(x) - 0.30) < 0.035) & (y > -0.82)] = C('#F2B134')
            out[front & ((x / 0.13) ** 2 + ((y - 0.25) / 0.16) ** 2 < 1)] = C('#FFD23F')
            out[front & (np.abs(x) < 0.07) & (y < 0.10) & (y > 0.0)] = C('#C9CDD2')
            out[back & ((x / 0.42) ** 2 + ((y - 0.2) / 0.42) ** 2 < 1) & ((x / 0.34) ** 2 + ((y - 0.2) / 0.34) ** 2 > 1)] = C('#F2B134')
        if d == 'apron':                      # mom: kitchen apron
            ap = front & (np.abs(x) < 0.55) & (y < 0.35)
            out[ap] = C('#FFF7E6'); out[front & (np.abs(x) < 0.55) & (np.abs(y - 0.35) < 0.03)] = C('#E07A5F')
            out[front & (np.abs(np.abs(x) - 0.3) < 0.03) & (y > 0.35)] = C('#E07A5F')
    else:
        if d == 'bomber':
            out[(y < -0.55) & (y > -0.72)] = C('#F2B134')
            out[(np.abs(y - 0.55) < 0.06) & (np.abs(nz) > 0.4)] = C('#FFFFFF')
        if d == 'bowling':
            out[(y > 0.30) & (y < 0.45) & (np.abs(nz) > 0.4)] = C('#F2E3C2')
        if d == 'dots':
            dot = (((x * 4.5) % 1 - 0.5) ** 2 + ((y * 4.5) % 1 - 0.5) ** 2) < 0.05
            out[dot & (y > 0.30) & (np.abs(nz) > 0.4)] = C('#FFFFFF')
    return out


def _uv(x, y, z, nz):
    """2D fabric coordinates on any face of a part: front/back use x, sides use z."""
    return np.where(np.abs(nz) > 0.5, x, z), y


def _noise(u, v, f, seed=0):
    return (np.sin(u * f * 1.7 + seed) * np.sin(v * f * 2.3 + seed * 1.3) + np.sin((u + v) * f * 0.9 + seed * 2.1) * 0.6
            + np.sin((u * 3.1 - v * 1.7) * f * 0.6 + seed) * 0.4)


def fabric(kind, base, u, v, S=None, spec=None):
    """Real-looking cloth instead of flat colour (owner 2026-12-16: competitors' clothes look real, ours look childish).
    kind: denim, puffer, plaid, camo, knit, fleece, leather. Returns colours for the masked texels."""
    spec = spec or {}
    n = len(u)
    if kind == 'denim':                      # twill diagonals, speckle, faded front thighs, darker creases
        tw = ((u * 26 + v * 26) % 1.0) < 0.5
        k = 1.0 + np.where(tw, 0.045, -0.045) + 0.05 * _noise(u, v, 9, 3) * 0.5
        k += 0.10 * np.exp(-((u) / 0.35) ** 2 - ((v - 0.35) / 0.35) ** 2)          # wear fade
        k -= 0.06 * np.exp(-((v + 0.05) / 0.06) ** 2)                               # knee crease
        return np.clip(base[None, :] * k[:, None], 0, 1)
    if kind == 'puffer':                     # quilted horizontal pillows, glossy tops, dark stitch lines
        f = (v * 3.2) % 1.0
        k = 0.74 + 0.36 * np.sin(np.pi * f) ** 0.7
        k = np.where(f < 0.04, 0.55, k)
        out = base[None, :] * k[:, None]
        hl = np.clip((np.sin(np.pi * f) - 0.85) * 3.5, 0, 1)[:, None] * 0.25
        return np.clip(out + hl, 0, 1)
    if kind == 'plaid':                      # flannel tartan: two stripe colours over the base
        c1 = outfit.rgb(spec.get('c1', '#1C1C22')); c2 = outfit.rgb(spec.get('c2', '#F2F2EE'))
        fu, fv = (u * 2.6) % 1.0, (v * 2.6) % 1.0
        out = np.tile(base, (n, 1))
        bu, bv = fu < 0.38, fv < 0.38
        out[bu] = out[bu] * 0.55 + c1 * 0.45
        out[bv] = out[bv] * 0.55 + c1 * 0.45
        out[bu & bv] = c1 * 0.9
        th = (np.abs(fu - 0.68) < 0.035) | (np.abs(fv - 0.68) < 0.035)
        out[th] = c2 * 0.85 + out[th] * 0.15
        out *= (1.0 + np.where(((u + v) * 40 % 1.0) < 0.5, 0.03, -0.03))[:, None]
        return np.clip(out, 0, 1)
    if kind == 'camo':
        cols = [base, outfit.shade(base, -0.35), outfit.rgb(spec.get('c1', '#8A7A52')), outfit.rgb(spec.get('c2', '#2E2A22'))]
        a, b2 = _noise(u, v, 3.2, 1), _noise(u, v, 4.1, 7)
        out = np.tile(cols[0], (n, 1))
        out[a > 0.45] = cols[1]; out[b2 > 0.7] = cols[2]; out[(a < -0.8)] = cols[3]
        return out
    if kind == 'knit':                       # ribbed knit (sweaters, beanies)
        k = 1.0 + 0.16 * np.sin(u * 2 * np.pi * 9) + 0.05 * np.sin(v * 2 * np.pi * 22)   # deep ribs (12-18)
        return np.clip(base[None, :] * k[:, None], 0, 1)
    if kind == 'fleece':                     # soft hoodie cotton: gentle mottling
        k = 1.0 + 0.035 * _noise(u, v, 14, 2)
        return np.clip(base[None, :] * k[:, None], 0, 1)
    if kind == 'leather':                    # varsity sleeves / jackets: smooth with a sheen band
        k = 1.0 + 0.18 * np.exp(-((u + 0.1) / 0.18) ** 2) + 0.02 * _noise(u, v, 20, 5)
        return np.clip(base[None, :] * k[:, None], 0, 1)
    return np.tile(base, (n, 1))


PHOTO = dict(denim=('denim_fabric', 0.9, 1.0), puffer=('cotton_jersey', 0.5, 1.6), plaid=('waffle_pique_cotton', 0.8, 1.4),
             camo=('cotton_jersey', 0.8, 1.6), knit=('knitted_fleece', 1.0, 1.3), fleece=('jogging_melange', 1.0, 1.4),
             leather=('brown_leather', 0.4, 1.2))      # kind -> (Poly Haven CC0 photo, strength, tiles)
_PH = {}


def _photo(kind, u, v):
    """real woven/knit detail from a CC0 fabric photo (assets/textures/fabric): luminance / mean, contrast-boosted"""
    if kind not in PHOTO:
        return np.ones(len(u))
    name, k, t = PHOTO[kind]
    if name not in _PH:
        f = os.path.join(ROOT, 'assets', 'textures', 'fabric', name + '.jpg')
        if not os.path.exists(f):
            _PH[name] = None
        else:
            g = np.asarray(Image.open(f).convert('L').resize((512, 512)), float)
            g = g / g.mean(); _PH[name] = 1.0 + (g - 1.0) * 2.2
    g = _PH[name]
    if g is None:
        return np.ones(len(u))
    iu = ((u * t) % 1.0 * 511).astype(int); iv = ((v * t) % 1.0 * 511).astype(int)
    return np.clip(1.0 + (g[iv, iu] - 1.0) * k, 0.6, 1.4)


def _apply_fabric(out, kind, base, x, y, z, nz, ny, spec, tol=0.09):
    if not kind:
        return out
    m = (np.abs(out - base[None, :]).max(axis=1) < tol) & (np.abs(ny) < 0.5)
    if m.any():
        u, v = _uv(x[m], y[m], z[m], nz[m])
        out[m] = np.clip(fabric(kind, base, u, v, spec=spec) * _photo(kind, u, v)[:, None], 0, 1)
    return out


def detail_top(part, x, y, z, nz, ny, S):
    """deco_top + general clothing details any outfit can ask for (2026-12-16, owner: richer clothes):
    top.zip (centre zipper), top.letter (varsity patch), top.sleeve_stripes (colour), top.collar (colour),
    top.pocket (chest pocket), top.strings (hoodie strings, default on for hoodies)."""
    out = deco_top(part, x, y, z, nz, ny, S)
    t = S['top']; C = outfit.rgb; front = nz < -0.5; side = np.abs(nz) > 0.4
    base = C(t['color'])
    if part == 'torso':
        if t.get('zip'):
            out[front & (np.abs(x) < 0.022) & (y < 0.72)] = C(t['zip'])
            out[front & (np.abs(x) < 0.05) & (np.abs(y - 0.62) < 0.05)] = C('#C9CDD2')    # zip pull
        if t.get('pocket'):
            pk = front & (np.abs(x + 0.45) < 0.15) & (y > 0.18) & (y < 0.48)
            out[pk & ((np.abs(np.abs(x + 0.45) - 0.15) < 0.025) | (np.abs(y - 0.48) < 0.025) | (np.abs(y - 0.18) < 0.025))] = outfit.shade(base, -0.3)
        if t.get('letter'):                    # varsity patch: a felt letter with a white outline
            L, col = t['letter'], C(t.get('letter_color', '#F2B134'))
            cx, cy = -0.42, 0.32
            u, v = -(x - cx) / 0.2, (y - cy) / 0.24     # -1..1 box (u mirrored: front faces -z)
            box = front & (np.abs(u) < 1) & (np.abs(v) < 1)
            strokes = {'L': (np.abs(u + 0.55) < 0.32) | ((v < -0.45) & (u > -0.9)),
                       'K': (np.abs(u + 0.55) < 0.32) | (np.abs(v - (u + 0.2) * 1.3) < 0.38) & (u > -0.3) | (np.abs(v + (u + 0.2) * 1.3) < 0.38) & (u > -0.3),
                       'M': (np.abs(np.abs(u) - 0.75) < 0.25) | ((np.abs(v - (0.6 - np.abs(u) * 1.6)) < 0.3) & (np.abs(u) < 0.75)),
                       'S': ((np.abs(v - 0.75) < 0.25) | (np.abs(v) < 0.22) | (np.abs(v + 0.75) < 0.25)) & (np.abs(u) < 0.8) | (np.abs(u + 0.62) < 0.25) & (v > 0) | (np.abs(u - 0.62) < 0.25) & (v < 0)}
            st = strokes.get(L, strokes['L'])
            grow = box & (np.abs(u) < 1) & (np.abs(v) < 1)
            near = np.zeros_like(st)
            for du in (-0.18, 0, 0.18):
                for dv in (-0.18, 0, 0.18):
                    uu, vv = u + du, v + dv
                    sst = {'L': (np.abs(uu + 0.55) < 0.32) | ((vv < -0.45) & (uu > -0.9))}.get(L)
                    if sst is not None: near |= sst
            if L == 'L': out[grow & near & ~st] = C('#FFFFFF')
            out[box & st] = col
        if t.get('collar'):
            out[(y > 0.82) & side & ~(front & (np.abs(x) < 0.5))] = C(t['collar'])
        if t.get('strings', t.get('style') == 'hoodie'):
            for sx in (-0.16, 0.16):
                out[front & ((x - sx) ** 2 + (y - 0.18) ** 2 < 0.0018)] = C('#E8E8E8')   # aglets
    else:
        if t.get('sleeve_stripes'):
            sc = C(t['sleeve_stripes'])
            out[side & ((np.abs(y - 0.30) < 0.045) | (np.abs(y - 0.16) < 0.045))] = sc
    kind = t.get('sleeve_fabric') if part != 'torso' and t.get('sleeve_fabric') else t.get('fabric', 'fleece')
    sb = C(t['sleeve_color']) if part != 'torso' and t.get('sleeve_color') else base
    if part != 'torso' and t.get('sleeve_color'):
        cover = (np.abs(out - base[None, :]).max(axis=1) < 0.09)
        out[cover] = sb
    return _apply_fabric(out, kind, sb, x, y, z, nz, ny, t)


def detail_bottom(part, x, y, z, nz, ny, S):
    """outfit._bottom + bottom.belt (colour), bottom.cargo (side pockets), bottom.cuffs (rolled hems),
    bottom.accent (sneaker side stripe colour), knee seams and sneaker toe caps."""
    out = outfit._bottom(part, x, y, z, nz, ny, S)
    b = S['bottom']; C = outfit.rgb; front = nz < -0.5; back = nz > 0.5
    side = (np.abs(nz) < 0.5) & (np.abs(ny) < 0.5)
    base = C(b['color']); style = b.get('style', 'jeans'); long = style not in ('shorts', 'skirt')
    shoe, sole = C(b.get('shoes', '#F2F2F2')), C(b.get('sole', '#FFFFFF'))
    if b.get('belt'):
        out[(y > 0.84) & (y < 0.98) & (np.abs(ny) < 0.5)] = C(b['belt'])
        inner = (x > 0.28) if part == 'left_leg' else (x < -0.28)
        out[front & inner & (y > 0.82) & (y < 1.0)] = C('#D9B44A')
        out[front & inner & (y > 0.86) & (y < 0.96) & (np.abs(np.abs(x) - 0.41) < 0.06)] = C(b['belt'])
    if b.get('cargo') and long:
        pk = side & (np.abs(z) < 0.30) & (y > -0.30) & (y < 0.14)
        out[pk] = outfit.shade(base, -0.06)
        out[pk & ((np.abs(np.abs(z) - 0.30) < 0.03) | (np.abs(y + 0.30) < 0.03))] = outfit.shade(base, -0.28)
        out[side & (np.abs(z) < 0.32) & (y > 0.04) & (y < 0.16)] = outfit.shade(base, -0.16)      # flap
        out[side & (np.abs(z) < 0.04) & (np.abs(y - 0.06) < 0.03)] = C('#C9CDD2')                 # snap
    if long and style == 'jeans':
        out[front & (np.abs(y + 0.02) < 0.012) & (np.abs(x) < 0.3)] = outfit.shade(base, -0.18)   # knee crease
        out[back & (np.abs(y - 0.70) < 0.15) & (np.abs(x) < 0.25) & ((np.abs(np.abs(x) - 0.25) < 0.02) | (np.abs(y - 0.55) < 0.02))] = outfit.shade(base, -0.25)  # back pocket
    if b.get('cuffs') and long:
        out[(y < -0.58) & (y >= -0.72) & (np.abs(ny) < 0.5)] = outfit.shade(base, 0.18)
        out[(np.abs(y + 0.58) < 0.015) & (np.abs(ny) < 0.5)] = outfit.shade(base, -0.2)
    # sneakers: white toe cap + side accent stripe + lace bars
    sh = (y < -0.74) & (y >= -0.93)
    out[front & sh & (y < -0.86)] = outfit.shade(sole, -0.03)
    if b.get('accent'):
        out[side & sh & (np.abs(y - (-0.84 + 0.25 * z)) < 0.035)] = C(b['accent'])
    for ly in (-0.78, -0.82):
        out[front & (np.abs(y - ly) < 0.012) & (np.abs(x) < 0.16)] = outfit.shade(shoe, -0.35) if shoe.mean() > 0.5 else C('#FFFFFF')
    return _apply_fabric(out, b.get('fabric', 'denim' if style == 'jeans' else 'fleece'), base, x, y, z, nz, ny, b)


FOLD = float(os.environ.get('FOLD', '2.0'))     # owner 12-18: competitors' clothes have deep baked shading


def wrinkles(part, pos, nz, lo, hi):
    """Roblox-clothing style baked shading (v2, 12-18): darker edges (ambient occlusion), diagonal sleeve and
    armpit wrinkles, bunched waist and knee wrinkles, a soft top light. Multiplier per texel."""
    x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]
    span = np.maximum(hi - lo, 1e-6)
    ux = (x - lo[0]) / span[0]; uy = (y - lo[1]) / span[1]; uz = (z - lo[2]) / span[2]
    side = np.abs(nz) <= 0.5
    a = np.where(side, uz, ux)                      # across the face
    e = np.minimum(np.minimum(a, 1 - a), np.minimum(uy, 1 - uy))
    k = 1.0 - 0.16 * np.exp(-e / 0.06)               # edge occlusion
    k += 0.06 * (uy - 0.5)                           # light from above
    if part in ('left_arm', 'right_arm'):
        for c in (0.18, 0.42, 0.66):                 # diagonal sleeve creases
            d = (uy - c) + 0.35 * (a - 0.5)
            k -= 0.07 * np.exp(-(d / 0.025) ** 2) * (uy > 0.12)
        k -= 0.10 * np.exp(-((uy - 0.9) / 0.05) ** 2) * side   # armpit
    elif part == 'torso':
        for c, w in ((0.12, 0.03), (0.2, 0.025)):     # waist bunching
            k -= 0.08 * np.exp(-((uy - c) / w) ** 2) * (1 - 0.6 * np.abs(a - 0.5) * 2)
        for sgn in (-1, 1):                           # pull lines from the armpits
            d = (uy - 0.72) - sgn * 0.6 * (a - (0.5 + sgn * 0.5))
            k -= 0.06 * np.exp(-(d / 0.03) ** 2) * (np.abs(a - (0.5 + sgn * 0.5)) < 0.3)
    else:
        for c in (0.42, 0.5, 0.58):                  # knee wrinkles
            d = (uy - c) + 0.05 * np.sin(a * 6.0)
            k -= 0.035 * np.exp(-(d / 0.02) ** 2)
        k -= 0.08 * np.exp(-((uy - 0.08) / 0.05) ** 2)   # stacked hem
    return 1.0 + (k - 1.0) * FOLD


def folds(part, pos, nz):
    """Soft fabric creases so clothes don't look flat: elbow/knee bands and a waist line (multiplier)."""
    x, y = pos[:, 0], pos[:, 1]
    k = np.ones(len(pos))
    if part in ('left_arm', 'right_arm'):
        k -= 0.035 * np.exp(-((y + 0.05) / 0.07) ** 2)
        k -= 0.05 * np.exp(-((y - 0.62) / 0.06) ** 2) * (np.abs(nz) > 0.4)
    elif part == 'torso':
        k -= 0.04 * np.exp(-((y + 0.62) / 0.06) ** 2)
        k += 0.05 * np.exp(-((x) / 0.5) ** 2 - ((y - 0.25) / 0.5) ** 2) * (nz < -0.5)       # chest highlight
    else:
        k -= 0.04 * np.exp(-((y - 0.05) / 0.07) ** 2)
        k -= 0.05 * np.exp(-((y + 0.55) / 0.05) ** 2)
    return k


_PH = {}


def _photo_front(ph, part, pos, lo, hi, col):
    """ph = {'file': path, 'flip': bool, part: (x0, y0, x1, y1) box in the picture}; samples the front face."""
    f = ph['file']
    if f not in _PH: _PH[f] = np.asarray(Image.open(f).convert('RGB')).astype(float) / 255
    a = _PH[f]; x0, y0, x1, y1 = ph[part]
    u = (pos[:, 0] - lo[0]) / max(hi[0] - lo[0], 1e-6); v = (hi[1] - pos[:, 1]) / max(hi[1] - lo[1], 1e-6)
    if ph.get('flip', True): u = 1 - u
    px = np.clip((x0 + u * (x1 - x0)).astype(int), 0, a.shape[1] - 1); py = np.clip((y0 + v * (y1 - y0)).astype(int), 0, a.shape[0] - 1)
    return a[py, px]


def paint(av, S, scale=4):
    W, H = outfit.ATLAS_W * scale, outfit.ATLAS_H * scale
    img = np.zeros((H, W, 3)); filled = np.zeros((H, W), bool)
    for pname, part in PMAP.items():
        p = av['parts'][pname]; V, N, T = np.array(p['verts'], float), np.array(p['normals'], float), np.array(p['uvs'], float)
        P = T * np.array([W, H]); fn = detail_top if part in ('torso', 'left_arm', 'right_arm') else detail_bottom
        lo, hi = V.min(axis=0), V.max(axis=0)
        for f in p['faces']:
            (x0, y0), (x1, y1), (x2, y2) = P[f[0]], P[f[1]], P[f[2]]
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(area) < 1e-9: continue
            xa, xb = max(int(np.floor(min(x0, x1, x2))) - 1, 0), min(int(np.ceil(max(x0, x1, x2))) + 1, W)
            ya, yb = max(int(np.floor(min(y0, y1, y2))) - 1, 0), min(int(np.ceil(max(y0, y1, y2))) + 1, H)
            gx, gy = np.meshgrid(np.arange(xa, xb) + 0.5, np.arange(ya, yb) + 0.5)
            w1 = ((gx - x0) * (y2 - y0) - (x2 - x0) * (gy - y0)) / area; w2 = ((x1 - x0) * (gy - y0) - (gx - x0) * (y1 - y0)) / area; w0 = 1 - w1 - w2
            m = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
            if not m.any(): continue
            b0, b1, b2 = w0[m][:, None], w1[m][:, None], w2[m][:, None]
            pos = b0 * V[f[0]] + b1 * V[f[1]] + b2 * V[f[2]]; nrm = N[f[0]]
            col = fn(part, pos[:, 0], pos[:, 1], pos[:, 2], np.full(len(pos), nrm[2]), np.full(len(pos), nrm[1]), S)
            k = (1.0 - 0.10 * (1 - (pos[:, 1] + 1) / 2) - (0.05 if abs(nrm[0]) > 0.5 else 0.0)) * folds(part, pos, np.full(len(pos), nrm[2])) * np.where(np.abs(col - outfit.rgb(S.get('skin', '#F2CBA6'))[None, :]).max(axis=1) < 0.07, 1.0,
                                                                     wrinkles(part, pos, np.full(len(pos), nrm[2]), lo, hi))
            if S.get('photo') and part in S['photo'] and nrm[2] < -0.5:      # owner's own drawing on the front face
                col = _photo_front(S['photo'], part, pos, lo, hi, col)
            yy, xx = np.nonzero(m); img[yy + ya, xx + xa] = col * k[:, None]; filled[yy + ya, xx + xa] = True
    img += np.random.RandomState(7).normal(0, 0.006, img.shape[:2])[:, :, None] * filled[:, :, None]
    for _ in range(10):
        if filled.all(): break
        acc, cnt = np.zeros_like(img), np.zeros(filled.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(filled, (dy, dx), (0, 1)); acc += np.roll(img, (dy, dx), (0, 1)) * sh[:, :, None]; cnt += sh
        new = (~filled) & (cnt > 0); img[new] = acc[new] / cnt[new][:, None]; filled |= new
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')

def build(name, base, role, S, height, look=None):
    src, dst = os.path.join(BUILT, base), os.path.join(BUILT, name)
    shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
    av = json.load(open(os.path.join(dst, 'avatar.json'))); av['name'] = name
    if os.environ.get('LUMO_BODY', '1') != '0':                # our own from-scratch meshes (lumo_body.py)
        import lumo_body; lumo_body.replace_parts(av)
    if height: av['height'] = height
    look = look if look is not None else LOOK.get(name, {})   # our own hair: drop kit hats, recolour the hair
    av['accessories'] = [a for a in av['accessories'] if not any(k in a['name'] for k in look.get('drop', []))]
    for a in av['accessories']:
        if look.get('hair_tint'):
            a['tint'] = look['hair_tint']
        if look.get('hair_lift'):                                # move the fringe up/back so the eyes + brows show
            a['verts'] = (np.array(a['verts'], float) + np.array(look['hair_lift'])).round(5).tolist()
    for extra in look.get('add', []):                          # borrow an accessory (e.g. sunglasses) from another base
        other = json.load(open(os.path.join(BUILT, extra['from'], 'avatar.json')))
        acc = [a for a in other['accessories'] if extra['match'] in a['name']][0]
        v = np.array(acc['verts'], float) * extra.get('scale', 1.0) + np.array(extra.get('offset', [0, 0, 0]))
        acc['verts'] = v.round(5).tolist(); av['accessories'].append(acc)
        shutil.copy(os.path.join(BUILT, extra['from'], acc['texture']), os.path.join(dst, acc['texture']))
    if os.environ.get('LUMO_BODY', '1') != '0' and look.get('fit_hair', True):
        import lumo_body; lumo_body.fit_hair(av)                 # no head poking through hair, no hair in the clothes
    json.dump(av, open(os.path.join(dst, 'avatar.json'), 'w'))
    tone = SKIN.get(name, SKIN_DEFAULT)                       # owner 2026-12-16: light skin like the competitors
    av['parts']['Head']['color'] = [round(int(tone[i:i + 2], 16) / 255, 4) for i in (1, 3, 5)]
    json.dump(av, open(os.path.join(dst, 'avatar.json'), 'w'))
    skin = av['parts']['Head'].get('color') or '#F5CDB0'
    if isinstance(skin, (list, tuple)): skin = '#%02X%02X%02X' % tuple(int(c * 255 if c <= 1 else c) for c in skin[:3])
    paint(av, dict(S, skin=skin)).save(os.path.join(dst, 'body.png'))
    spec = json.load(open(os.path.join(SPECS, base + '.json'))); spec.update(name=name, role=role, outfit=S); spec.pop('shirt', None); spec.pop('pants', None)
    if height: spec['height'] = height
    json.dump(spec, open(os.path.join(SPECS, name + '.json'), 'w'), indent=2)
    print('made', name, 'from', base)


if __name__ == '__main__':
    for name, (base, role, S, height) in CAST.items():
        build(name, base, role, S, height)
