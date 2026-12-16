"""The Lamp cast in OUR OWN clothes: copy a bundled town-story-engine character (body, hair, face) and repaint its
body texture with the engine's own painted-outfit styles (rbx/outfit.py), using the part meshes stored in avatar.json
(no Roblox install and no catalog clothing needed). Run from kitroot/town-story-engine:
  python3 /home/user/ice-king/project/lamp/cast/our_outfits.py
"""
import json, os, shutil, sys
import numpy as np
from PIL import Image
ROOT = os.getcwd(); sys.path.insert(0, ROOT)
from rbx import outfit
BUILT = os.path.join(ROOT, 'assets', 'avatars_classic'); SPECS = os.path.join(ROOT, 'avatars_classic')
PMAP = {'Torso': 'torso', 'Left Arm': 'left_arm', 'Right Arm': 'right_arm', 'Left Leg': 'left_leg', 'Right Leg': 'right_leg'}

CAST = {   # new name: (bundled base, role, outfit, height or None)
  'lp_leo':     ('red',       'Leo, the best hider',  dict(top=dict(style='hoodie', color='#1E9BB8', trim='#167C94', deco='lamp'), bottom=dict(style='shorts', color='#F2B134', shoes='#E8513A', sole='#FFFFFF')), None),
  'lp_pip':     ('zoe',       'Pip, 4, little sister', dict(top=dict(style='dress', color='#FF8FC0', trim='#FFFFFF', sleeves='short', deco='dots'), bottom=dict(style='skirt', color='#FF8FC0', shoes='#B9A2E8', sole='#FFFFFF')), 0.85),
  'lp_mom':     ('mom',       'Mom',                  dict(top=dict(style='jacket', color='#2A9D8F', trim='#23867A', inner='#F6F1E6', deco='apron'), bottom=dict(style='slacks', color='#2B3A67', shoes='#C63C36', sole='#F4EFE6')), None),
  'lp_grandpa': ('gary',      'Grandpa (bowling shirt)', dict(top=dict(style='tee', color='#2F7F8A', trim='#F2E3C2', sleeves='short', deco='bowling'), bottom=dict(style='slacks', color='#7A5A3A', shoes='#3A2A20', sole='#2A2018')), 1.15),
  'lp_mayor':   ('mayor',     'Mayor Gruff, 12 ft',   dict(top=dict(style='suit', color='#5B2A86', inner='#FFFFFF', tie='#F0C24A', deco='sash'), bottom=dict(style='slacks', color='#3D1C5C', shoes='#1C1C22', sole='#111111')), 1.2),
  'lp_brother': ('principal', 'the mayor\'s brother', dict(top=dict(style='suit', color='#7A2E3A', inner='#FFFFFF', tie='#1C1C22'), bottom=dict(style='slacks', color='#3A1A20', shoes='#1C1C22', sole='#111111')), 1.2),
  'lp_kevin':   ('milo',      'Kevin (beanbag)',      dict(top=dict(style='tee', color='#E8872A', trim='#D4761F', deco='medal'), bottom=dict(style='shorts', color='#55595F', shoes='#3B82F6')), None),
  'lp_maya':    ('mia',       'a kid',                dict(top=dict(style='stripes', color='#3AA55A', trim='#F2F2EE'), bottom=dict(style='jeans', color='#2B2B33', shoes='#FFFFFF')), None),
  'lp_sam':     ('jax',       'a kid',                dict(top=dict(style='hoodie', color='#F2C230', trim='#E0A820'), bottom=dict(style='shorts', color='#2F4F8A', shoes='#FFFFFF')), None),
  'lp_mail':    ('fogg',      'the mailman',          dict(top=dict(style='shirt_tie', color='#4A78B8', tie='#2B3A67', sleeves='short', deco='mail'), bottom=dict(style='slacks', color='#2B3A67', shoes='#1C1C22')), 1.15),
  'lp_teacher': ('teacher',   'the teacher',          dict(top=dict(style='jacket', color='#C86AD8', trim='#A855B8', inner='#FFFFFF', deco='buttons'), bottom=dict(style='skirt', color='#3A3550', shoes='#1C1C22')), 1.15),
  'lp_grandma': ('grandma',   'a neighbour',          dict(top=dict(style='sweater', color='#D94D45', trim='#B83C36'), bottom=dict(style='skirt', color='#2A9D8F', shoes='#C63C36')), 1.1),
  'lp_dad':     ('dad',       'a dad',                dict(top=dict(style='jacket', color='#3C6E5A', trim='#2D5546', inner='#ECE6D8'), bottom=dict(style='slacks', color='#5A4230', shoes='#3A2A20')), None),
  'lp_kai':     ('kai',       'a kid',                dict(top=dict(style='tee', color='#3A7BD5', trim='#2F63A8'), bottom=dict(style='jeans', color='#2F4F6A', shoes='#F2F2F2')), None),
}

# Leo must not look like the kit's 'red' (owner 2026-12-16): no bear beanie, ginger hair, teal hoodie, yellow shorts
LOOK = {'lp_leo': dict(drop=['Beanie'], hair_tint=[1.0, 0.55, 0.25]),
        'lp_pip': dict(hair_tint=[0.75, 0.45, 0.25]),
        'lp_mail': dict(drop=['Kawaii'])}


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


def paint(av, S, scale=2):
    W, H = outfit.ATLAS_W * scale, outfit.ATLAS_H * scale
    img = np.zeros((H, W, 3)); filled = np.zeros((H, W), bool)
    for pname, part in PMAP.items():
        p = av['parts'][pname]; V, N, T = np.array(p['verts'], float), np.array(p['normals'], float), np.array(p['uvs'], float)
        P = T * np.array([W, H]); fn = deco_top if part in ('torso', 'left_arm', 'right_arm') else outfit._bottom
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
            k = 1.0 - 0.10 * (1 - (pos[:, 1] + 1) / 2) - (0.05 if abs(nrm[0]) > 0.5 else 0.0)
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
    if height: av['height'] = height
    look = look if look is not None else LOOK.get(name, {})   # our own hair: drop kit hats, recolour the hair
    av['accessories'] = [a for a in av['accessories'] if not any(k in a['name'] for k in look.get('drop', []))]
    for a in av['accessories']:
        if look.get('hair_tint'):
            a['tint'] = look['hair_tint']
    for extra in look.get('add', []):                          # borrow an accessory (e.g. sunglasses) from another base
        other = json.load(open(os.path.join(BUILT, extra['from'], 'avatar.json')))
        acc = [a for a in other['accessories'] if extra['match'] in a['name']][0]
        v = np.array(acc['verts'], float) * extra.get('scale', 1.0) + np.array(extra.get('offset', [0, 0, 0]))
        acc['verts'] = v.round(5).tolist(); av['accessories'].append(acc)
        shutil.copy(os.path.join(BUILT, extra['from'], acc['texture']), os.path.join(dst, acc['texture']))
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
