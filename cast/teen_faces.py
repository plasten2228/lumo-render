"""Teen faces for the whole Lumo cast (owner 2026-12-16: our faces look like a kids' cartoon; competitors like @gneef
use small solid eyes with a light catch, thick expressive eyebrows, smirks). Draws every expression the engine uses into
assets/avatars_classic/<avatar>/faces/<name>.png (+ face.png = neutral). Run from kitroot/town-story-engine.
Old characters (lp_grandpa, lp_grandma) keep their own old faces."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFilter

S = 1024
INK = (24, 22, 26, 255)
EX, EY = (360, 664), 470               # eye centres
MY = 690                               # mouth centre


def lens(d, cx, cy, w, h, lid=0.0, low=0.0, fill=INK):
    """solid eye: ellipse w x h, with the top cut by a lid (0..1 of the height) and the bottom by `low`"""
    m = Image.new('L', (S, S), 0); md = ImageDraw.Draw(m)
    md.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=255)
    if lid > 0:
        md.rectangle([0, 0, S, cy - h / 2 + lid * h], fill=0)
    if low > 0:
        md.rectangle([0, cy + h / 2 - low * h, S, S], fill=0)
    return m


def build(spec):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    eye = spec.get('eye', 'open'); lid = spec.get('lid', 0.0); ew, eh = spec.get('esize', (78, 118))
    for k, cx in enumerate(EX):
        cy = EY
        if eye in ('open', 'half'):
            m = lens(d, cx, cy, ew, eh, lid=lid)
            im.paste(INK, (0, 0), m)
            d.ellipse([cx + ew * 0.05, cy - eh * 0.3 + lid * eh * 0.8, cx + ew * 0.05 + 26, cy - eh * 0.3 + lid * eh * 0.8 + 26], fill=(255, 255, 255, 255))
            if lid > 0:
                y = cy - eh / 2 + lid * eh
                d.line([(cx - ew * 0.75, y + (4 if k else -4)), (cx + ew * 0.75, y - (4 if k else -4))], fill=INK, width=16)
        elif eye == 'wide':                # white eye, tiny shaking pupil (terror / shock), like the competitors' scare face
            d.ellipse([cx - 78, cy - 92, cx + 78, cy + 92], fill=(255, 255, 255, 255), outline=INK, width=15)
            px = cx + (8 if k else -8)
            d.ellipse([px - 13, cy - 13, px + 13, cy + 13], fill=INK)
            if spec.get('bags'):           # tired / scared lines under the eyes
                for j in range(2):
                    d.arc([cx - 70, cy + 60 + j * 22, cx + 70, cy + 120 + j * 22], 30, 150, fill=(60, 40, 50, 170), width=7)
        elif eye == 'ring':                # the genre's deadpan stare: white round eye, small dot pupil, thin ring
            d.ellipse([cx - 64, cy - 64, cx + 64, cy + 64], fill=(255, 255, 255, 255), outline=INK, width=12)
            d.ellipse([cx - 15, cy - 9, cx + 15, cy + 21], fill=INK)
        elif eye == 'happy':               # closed happy arcs ^ ^
            d.arc([cx - 62, cy - 30, cx + 62, cy + 70], 200, 340, fill=INK, width=20)
        elif eye == 'closed':              # sleeping / crying lines
            d.arc([cx - 60, cy - 50, cx + 60, cy + 30], 20, 160, fill=INK, width=18)
        elif eye == 'heart':
            for dx in (-24, 24):
                d.ellipse([cx + dx - 34, cy - 40, cx + dx + 34, cy + 20], fill=(226, 52, 84, 255))
            d.polygon([(cx - 58, cy - 4), (cx + 58, cy - 4), (cx, cy + 62)], fill=(226, 52, 84, 255))
        elif eye == 'spiral':
            for r in range(10, 70, 18):
                d.arc([cx - r, cy - r, cx + r, cy + r], k * 90, 300 + k * 90, fill=INK, width=10)
    # eyebrows: (inner y offset, outer y offset) relative to the brow line; negative = up
    b = spec.get('brow')
    if b is not None:
        bi, bo = b; by = EY - 110 + spec.get('brow_y', 0)
        for k, cx in enumerate(EX):
            s = 1 if k else -1
            xi, xo = cx - s * 62, cx + s * 62
            d.line([(xi, by + bi), (xo, by + bo)], fill=INK, width=26, joint='curve')
            for (x, y) in ((xi, by + bi), (xo, by + bo)):
                d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=INK)
        if spec.get('one_brow_up'):        # smirk: the right brow goes up
            pass
    mo = spec.get('mouth', 'line')
    if mo == 'line':
        d.line([(MY_X - 40, MY), (MY_X + 40, MY)], fill=INK, width=16)
    elif mo == 'smirk':
        d.line([(MY_X - 50, MY + 6), (MY_X + 20, MY + 4), (MY_X + 62, MY - 18)], fill=INK, width=16, joint='curve')
    elif mo == 'smile':
        d.arc([MY_X - 70, MY - 60, MY_X + 70, MY + 30], 20, 160, fill=INK, width=16)
    elif mo == 'grin':                     # D-shaped open smile with teeth
        d.chord([MY_X - 95, MY - 70, MY_X + 95, MY + 80], 0, 180, fill=INK)
        d.rectangle([MY_X - 80, MY + 6, MY_X + 80, MY + 30], fill=(255, 255, 255, 255))
        d.chord([MY_X - 50, MY + 30, MY_X + 50, MY + 92], 180, 360, fill=(232, 96, 110, 255))
    elif mo == 'frown':
        d.arc([MY_X - 60, MY - 10, MY_X + 60, MY + 70], 200, 340, fill=INK, width=16)
    elif mo == 'o':
        d.ellipse([MY_X - 34, MY - 40, MY_X + 34, MY + 44], fill=INK)
    elif mo == 'yell':                     # wide open, top teeth + tongue (pure fear)
        d.rounded_rectangle([MY_X - 92, MY - 44, MY_X + 92, MY + 110], 60, fill=INK)
        d.rounded_rectangle([MY_X - 76, MY - 38, MY_X + 76, MY - 12], 10, fill=(255, 255, 255, 255))
        d.chord([MY_X - 56, MY + 50, MY_X + 56, MY + 120], 180, 360, fill=(232, 96, 110, 255))
    elif mo == 'scream':
        d.ellipse([MY_X - 62, MY - 60, MY_X + 62, MY + 96], fill=INK)
        d.chord([MY_X - 40, MY + 30, MY_X + 40, MY + 90], 180, 360, fill=(232, 96, 110, 255))
        d.rectangle([MY_X - 44, MY - 52, MY_X + 44, MY - 34], fill=(255, 255, 255, 255))
    elif mo == 'teeth':                    # gritted (angry / pain)
        d.rounded_rectangle([MY_X - 80, MY - 30, MY_X + 80, MY + 34], 18, fill=(255, 255, 255, 255), outline=INK, width=12)
        d.line([(MY_X - 74, MY + 2), (MY_X + 74, MY + 2)], fill=INK, width=8)
    elif mo == 'wobble':
        pts = [(MY_X - 60 + i * 20, MY + (10 if i % 2 else -6)) for i in range(7)]
        d.line(pts, fill=INK, width=14, joint='curve')
    elif mo == 'evil':
        d.chord([MY_X - 95, MY - 60, MY_X + 95, MY + 60], 0, 180, fill=INK)
        for i in range(-3, 4):
            x = MY_X + i * 24
            d.polygon([(x - 11, MY + 2), (x + 11, MY + 2), (x, MY + 26)], fill=(255, 255, 255, 255))
    for ex in spec.get('extra', []):
        if ex == 'tears':
            for cx in EX:
                d.rounded_rectangle([cx - 14, EY + 50, cx + 14, EY + 240], 14, fill=(110, 190, 255, 230))
        if ex == 'tear':
            d.ellipse([EX[1] + 20, EY + 60, EX[1] + 56, EY + 120], fill=(110, 190, 255, 255))
            d.polygon([(EX[1] + 22, EY + 84), (EX[1] + 54, EY + 84), (EX[1] + 38, EY + 40)], fill=(110, 190, 255, 255))
        if ex == 'sweat':
            d.ellipse([850, 300, 900, 370], fill=(110, 190, 255, 255)); d.polygon([(852, 330), (898, 330), (875, 262)], fill=(110, 190, 255, 255))
        if ex == 'sweat2':
            d.ellipse([130, 330, 172, 388], fill=(110, 190, 255, 255)); d.polygon([(132, 356), (170, 356), (151, 298)], fill=(110, 190, 255, 255))
        if ex in ('blush', 'blush_big'):
            bl = Image.new('RGBA', (S, S), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
            a = 150 if ex == 'blush_big' else 95
            for cx in (EX[0] - 40, EX[1] + 40):
                bd.ellipse([cx - 80, EY + 110, cx + 80, EY + 170], fill=(255, 110, 140, a))
            im = Image.alpha_composite(im, bl.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im)
        if ex == 'zzz':
            d.text((820, 220), 'z', fill=INK)
        if ex == 'vein':
            for a2 in (0, 90, 180, 270):
                x, y = 850 + 26 * math.cos(math.radians(a2)), 330 + 26 * math.sin(math.radians(a2))
                d.arc([x - 22, y - 22, x + 22, y + 22], a2 + 90, a2 + 180, fill=(220, 40, 40, 255), width=10)
    return im


MY_X = 512
GROW, GC, GDY = 1.32, (512, 500), 34      # 2nd pass: features read too small on the head at mid-shot -> scale up + lower a bit


def grow(im):
    """scale the drawn face about GC and push it down GDY px (keeps eyes clear of fringe hair)"""
    w = int(S * GROW); big = im.resize((w, w), Image.LANCZOS)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    ox = int(GC[0] - GC[0] * GROW); oy = int(GC[1] - GC[1] * GROW) + GDY
    out.paste(big, (ox, oy), big)
    return out
# brow (inner, outer): inner down + outer up = angry; inner up + outer down = sad/worried
F = {
    'neutral': dict(brow=(0, 0), mouth='line'),
    'blank':   dict(lid=0.45, brow=(6, 6), mouth='line'),
    'smug':    dict(lid=0.42, brow=(-8, -22), mouth='smirk'),
    'sus':     dict(lid=0.5, brow=(14, -2), mouth='line', esize=(74, 100)),
    'grin':    dict(brow=(-14, -10), mouth='grin'),
    'happy':   dict(eye='happy', brow=(-14, -6), mouth='smile'),
    'joy':     dict(eye='happy', brow=(-22, -12), mouth='grin', extra=['blush']),
    'love':    dict(eye='heart', brow=(-16, -8), mouth='smile', extra=['blush_big']),
    'blushing': dict(lid=0.25, brow=(-18, 4), mouth='wobble', extra=['blush_big']),
    'talk':    dict(brow=(-4, -8), mouth='o'),
    'angry':   dict(lid=0.22, brow=(26, -24), mouth='frown'),
    'furious': dict(lid=0.25, brow=(34, -30), mouth='teeth', extra=['vein']),
    'evil':    dict(lid=0.38, brow=(30, -26), mouth='evil'),
    'worried': dict(brow=(-26, 10), mouth='wobble', extra=['sweat']),
    'sad':     dict(lid=0.15, brow=(-24, 14), mouth='frown'),
    'teary':   dict(lid=0.1, brow=(-28, 14), mouth='wobble', extra=['tear']),
    'cry':     dict(eye='closed', brow=(-30, 16), mouth='frown', extra=['tears']),
    'sob':     dict(eye='closed', brow=(-34, 18), mouth='scream', extra=['tears']),
    'shock':   dict(eye='wide', brow=(-52, -30), brow_y=-12, mouth='o', extra=['sweat']),
    'terror':  dict(eye='wide', bags=True, brow=(-60, -8), brow_y=-14, mouth='yell', extra=['sweat', 'sweat2']),
    'scream':  dict(brow=(-30, -30), mouth='scream', esize=(86, 130)),
    'pain':    dict(eye='closed', brow=(22, -10), mouth='teeth'),
    'dizzy':   dict(eye='spiral', brow=(-10, -10), mouth='wobble'),
    'sleep':   dict(eye='closed', brow=(0, 4), mouth='line'),
    'stare':   dict(eye='ring', brow=(2, 2), brow_y=-6, mouth='line'),            # competitor deadpan o_o
    'laugh':   dict(eye='happy', brow=(-26, -14), mouth='yell', extra=['blush']),  # head-back laugh
    'nervous': dict(eye='ring', brow=(-24, 12), mouth='wobble', extra=['sweat']),
}

if __name__ == '__main__':
    who = sys.argv[1:] or ['lumo_hero', 'lumo_girl', 'ls_kai', 'lp_kevin', 'lp_maya', 'lp_sam', 'lp_kai', 'lp_leo',
                           'lp_mom', 'lp_dad', 'lp_mail', 'lp_mayor', 'lp_teacher', 'lp_brother', 'lp_pip']
    faces = {n: grow(build(sp)) for n, sp in F.items()}
    for av in who:
        base = os.path.join('assets', 'avatars_classic', av)
        if not os.path.isdir(base):
            continue
        fd = os.path.join(base, 'faces'); os.makedirs(fd, exist_ok=True)
        for n, im in faces.items():
            im.save(os.path.join(fd, n + '.png'))
        faces['neutral'].save(os.path.join(base, 'face.png'))
    sheet = Image.new('RGB', (256 * 6, 256 * 4), (240, 198, 166))
    for k, (n, im) in enumerate(faces.items()):
        sheet.paste(im.resize((256, 256)), ((k % 6) * 256, (k // 6) * 256), im.resize((256, 256)))
    sheet.save('/tmp/teen_faces_sheet.jpg')
    print('teen faces:', len(faces), 'for', len(who), 'avatars')
