"""Big meme faces (owner 2026-12-18: copy the competitors' face STYLE, e.g. Hawks RBX: huge eyes with heavy lids,
gritted teeth, strong angled brows, stress lines; a cheeky "شقي" look for the hero). Original drawings, made here.
Draws every expression the engine uses into assets/avatars_classic/<avatar>/faces/<name>.png (+ face.png = neutral).

usage (from kitroot/town-story-engine):  python3 <path>/meme_faces.py hero_volt [more avatars ...]
          python3 <path>/meme_faces.py --sheet out.jpg   (preview sheet only)
"""
import math
import os
import sys

from PIL import Image, ImageDraw

SS = 3                       # supersample
S = 1024
INK = (20, 18, 22, 255)
WHITE = (255, 255, 255, 255)
MOUTH_IN = (92, 18, 30, 255)
TONGUE = (238, 98, 120, 255)
TEETH = (250, 250, 246, 255)
BLUSH = (255, 120, 130, 110)
TEAR = (110, 190, 255, 255)
EYE_X, EYE_Y = (335, 689), 455
MOUTH_Y = 745
ZOOM = 1.3
OUT_W = 13                   # outline width (at 1024)


def P(v):
    return v * SS


class Face:
    def __init__(self):
        self.im = Image.new('RGBA', (P(S), P(S)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    # ---------- primitives (coordinates at 1024 scale)
    def ell(self, cx, cy, w, h, fill=None, outline=None, width=OUT_W):
        self.d.ellipse([P(cx - w / 2), P(cy - h / 2), P(cx + w / 2), P(cy + h / 2)], fill=fill, outline=outline,
                       width=int(P(width)) if outline else 0)

    def line(self, pts, width=OUT_W, fill=INK):
        pts = [(P(x), P(y)) for x, y in pts]
        self.d.line(pts, fill=fill, width=int(P(width)), joint='curve')
        r = P(width) / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def poly(self, pts, fill):
        self.d.polygon([(P(x), P(y)) for x, y in pts], fill=fill)

    def arc_pts(self, cx, cy, rx, ry, a0, a1, n=24):
        return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    def mask_paste(self, fill, draw_mask):
        m = Image.new('L', self.im.size, 0)
        draw_mask(ImageDraw.Draw(m))
        self.im.paste(Image.new('RGBA', self.im.size, fill), (0, 0), m)

    # ---------- eyes
    def eye(self, k, spec):
        cx, cy = EYE_X[k], EYE_Y + spec.get('eye_dy', 0)
        kind = spec.get('eye', 'open')
        w, h = spec.get('esize', (200, 230))
        side = -1 if k == 0 else 1
        if kind == 'happy':                     # ^ ^ closed smiling eyes
            self.line(self.arc_pts(cx, cy + 30, w * 0.42, h * 0.32, 200, 340), width=17)
            return
        if kind == 'closed':                    # sleepy / sob: a flat curve
            self.line(self.arc_pts(cx, cy - 10, w * 0.42, h * 0.18, 20, 160), width=15)
            return
        if kind == 'x':                         # dizzy spirals
            pts = [(cx + (8 + t * 3.2) * math.cos(t * 0.55 * side), cy + (8 + t * 3.2) * math.sin(t * 0.55 * side))
                   for t in range(0, 30)]
            self.line(pts, width=16)
            return
        if kind == 'heart':
            r = w * 0.27
            self.ell(cx - r * 0.75, cy - r * 0.3, r * 2, r * 2, fill=(235, 40, 70, 255))
            self.ell(cx + r * 0.75, cy - r * 0.3, r * 2, r * 2, fill=(235, 40, 70, 255))
            self.poly([(cx - r * 1.72, cy - 0.05 * r), (cx + r * 1.72, cy - 0.05 * r), (cx, cy + r * 1.9)], (235, 40, 70, 255))
            return
        lid = spec.get('lid', 0.0)              # fraction of the eye hidden by the upper lid
        lid_tilt = spec.get('lid_tilt', 0) * side   # + = outer corner lower (smug/sad), - = angry slant
        low = spec.get('low', 0.0)              # lower lid (squint)
        top = cy - h / 2

        def eye_mask(md):
            md.ellipse([P(cx - w / 2), P(cy - h / 2), P(cx + w / 2), P(cy + h / 2)], fill=255)
            if lid > 0:
                y0 = top + lid * h
                md.polygon([(0, 0), (P(S), 0), (P(cx + w), P(y0 + lid_tilt)), (P(cx - w), P(y0 - lid_tilt))], fill=0)
            if low > 0:
                y1 = cy + h / 2 - low * h
                md.rectangle([0, P(y1), P(S), P(S)], fill=0)
        # white of the eye, clipped by the lids
        self.mask_paste(WHITE, eye_mask)
        # pupil (clipped too)
        pr = spec.get('pupil', 0.34) * w
        px = cx + spec.get('look', (0, 0))[0] * w * 0.22 + spec.get('cross', 0) * -side * w * 0.18
        py = cy + spec.get('look', (0, 0))[1] * h * 0.2 + (lid * h * 0.25)
        pm = Image.new('L', self.im.size, 0)
        pd = ImageDraw.Draw(pm)
        pd.ellipse([P(px - pr), P(py - pr * 1.08), P(px + pr), P(py + pr * 1.08)], fill=255)
        em = Image.new('L', self.im.size, 0)
        eye_mask(ImageDraw.Draw(em))
        from PIL import ImageChops
        self.im.paste(Image.new('RGBA', self.im.size, INK), (0, 0), ImageChops.multiply(pm, em))
        if pr > 25:                              # light catch
            hl = Image.new('L', self.im.size, 0)
            ImageDraw.Draw(hl).ellipse([P(px + pr * 0.15), P(py - pr * 0.7), P(px + pr * 0.15 + pr * 0.55),
                                        P(py - pr * 0.7 + pr * 0.55)], fill=255)
            self.im.paste(Image.new('RGBA', self.im.size, WHITE), (0, 0), ImageChops.multiply(hl, em))
        # outline: the visible part of the ellipse + lid lines
        ol = Image.new('L', self.im.size, 0)
        od = ImageDraw.Draw(ol)
        od.ellipse([P(cx - w / 2), P(cy - h / 2), P(cx + w / 2), P(cy + h / 2)], outline=255, width=P(OUT_W))
        grow = Image.new('L', self.im.size, 0)
        gd = ImageDraw.Draw(grow)
        gd.ellipse([P(cx - w / 2 - OUT_W), P(cy - h / 2 - OUT_W), P(cx + w / 2 + OUT_W), P(cy + h / 2 + OUT_W)], fill=255)
        if lid > 0:
            y0 = top + lid * h
            gd.polygon([(0, 0), (P(S), 0), (P(cx + w), P(y0 + lid_tilt)), (P(cx - w), P(y0 - lid_tilt))], fill=0)
        if low > 0:
            gd.rectangle([0, P(cy + h / 2 - low * h), P(S), P(S)], fill=0)
        self.im.paste(Image.new('RGBA', self.im.size, INK), (0, 0), ImageChops.multiply(ol, grow))
        if lid > 0:                               # heavy upper lid line
            y0 = top + lid * h
            half = math.sqrt(max(0.0, 1 - ((y0 - cy) / (h / 2)) ** 2)) * w / 2 + 14
            self.line([(cx - half, y0 - lid_tilt * half / w), (cx + half, y0 + lid_tilt * half / w)], width=17)
        if low > 0:
            y1 = cy + h / 2 - low * h
            half = math.sqrt(max(0.0, 1 - ((y1 - cy) / (h / 2)) ** 2)) * w / 2 + 8
            self.line([(cx - half, y1), (cx + half, y1)], width=20)
        if spec.get('bags'):                      # stress lines under the eye
            for i in range(2):
                yy = cy + h / 2 + 22 + i * 22
                self.line(self.arc_pts(cx + side * 10, yy, w * (0.34 - i * 0.08), 14, 20, 160, 12), width=10)

    # ---------- brows
    def brow(self, k, spec):
        b = spec.get('brow')
        if b is None:
            return
        ang, dy = b if isinstance(b, tuple) else (b, 0)
        if k == 1 and spec.get('brow_r') is not None:
            ang, dy = spec['brow_r']
        side = -1 if k == 0 else 1
        cx = EYE_X[k] + side * 6
        cy = EYE_Y - spec.get('esize', (200, 230))[1] / 2 - 75 + dy * 0.5
        L = 95
        # inner end = towards the nose; for the left eye the inner end is +x, for the right eye -x
        t = L * math.tan(math.radians(ang))
        if side < 0:
            pts = [(cx - L, cy - t), (cx + L, cy + t)]
        else:
            pts = [(cx - L, cy + t), (cx + L, cy - t)]
        thick = spec.get('brow_w', 24)
        self.poly([(pts[0][0], pts[0][1] - thick * 0.3), (pts[1][0], pts[1][1] - thick * 0.5),
                   (pts[1][0], pts[1][1] + thick * 0.5), (pts[0][0], pts[0][1] + thick * 0.3)], INK)
        self.line(pts, width=thick * 0.6)

    # ---------- mouths
    def mouth(self, spec):
        m = spec.get('mouth', 'smile')
        cx, cy = 512 + spec.get('mouth_dx', 0), MOUTH_Y + spec.get('mouth_dy', 0)
        if m == 'smile':
            self.line(self.arc_pts(cx, cy - 40, 120, 70, 25, 155), width=15)
        elif m == 'smirk':                         # cheeky one-sided grin
            self.line([(cx - 120, cy + 6), (cx + 30, cy + 12)] + self.arc_pts(cx + 30, cy - 50, 105, 62, 90, 0, 10)[1:],
                      width=15)
        elif m == 'flat':
            self.line([(cx - 90, cy), (cx + 90, cy + 6)], width=14)
        elif m == 'frown':
            self.line(self.arc_pts(cx, cy + 55, 115, 60, 205, 335), width=15)
        elif m == 'wavy':
            self.line([(cx - 120 + i * 10, cy + 16 * math.sin(i * 0.75)) for i in range(25)], width=20)
        elif m == 'o':
            self.ell(cx, cy, 90, 110, fill=MOUTH_IN, outline=INK)
        elif m in ('grin', 'grin_side', 'evil'):  # wide D grin with a teeth row
            w, h = (330, 150) if m != 'grin_side' else (300, 135)
            dx = 30 if m == 'grin_side' else 0
            tilt = 22 if m == 'grin_side' else 0
            top_l, top_r = (cx - w / 2 + dx, cy - 55 + tilt), (cx + w / 2 + dx, cy - 55 - tilt)
            bowl = self.arc_pts(cx + dx, cy - 55, w / 2, h, 0, 180, 28)
            shape = [top_r] + bowl[1:-1] + [top_l]
            self.poly(shape, MOUTH_IN)
            # teeth band along the top
            self.poly([top_l, top_r, (top_r[0] - 12, top_r[1] + 48), (top_l[0] + 12, top_l[1] + 48)], TEETH)
            if m == 'evil':
                for i in range(1, 8):
                    x = top_l[0] + (top_r[0] - top_l[0]) * i / 8
                    self.poly([(x - 16, top_l[1] + 46), (x + 16, top_l[1] + 46), (x, top_l[1] + 80)], TEETH)
            self.ell(cx + dx, cy + h * 0.55 - 55, w * 0.45, h * 0.45, fill=TONGUE)
            self.line(shape + [shape[0]], width=14)
        elif m in ('gritted', 'gritted_wide'):     # Hawks-style clenched teeth: a rounded box of teeth
            w, h = (300, 120) if m == 'gritted' else (370, 150)
            x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
            self.d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(40), fill=TEETH, outline=INK, width=P(20))
            self.line([(x0 + 14, cy), (x1 - 14, cy)], width=12)
            for i in range(1, 6):
                x = x0 + w * i / 6
                self.line([(x, y0 + 12), (x, y1 - 12)], width=10)
        elif m in ('scream', 'laugh'):
            w, h = (260, 230) if m == 'scream' else (320, 200)
            self.ell(cx, cy + 10, w, h, fill=MOUTH_IN, outline=INK, width=14)
            m2 = Image.new('L', self.im.size, 0)
            ImageDraw.Draw(m2).ellipse([P(cx - w / 2 + 14), P(cy + 10 - h / 2 + 14), P(cx + w / 2 - 14), P(cy + 10 + h / 2 - 14)], fill=255)
            from PIL import ImageChops
            band = Image.new('L', self.im.size, 0)
            ImageDraw.Draw(band).rectangle([0, P(cy + 10 - h / 2), P(S), P(cy + 10 - h / 2 + 52)], fill=255)
            self.im.paste(Image.new('RGBA', self.im.size, TEETH), (0, 0), ImageChops.multiply(m2, band))
            tg = Image.new('L', self.im.size, 0)
            ImageDraw.Draw(tg).ellipse([P(cx - w * 0.3), P(cy + h * 0.12), P(cx + w * 0.3), P(cy + h * 0.62)], fill=255)
            self.im.paste(Image.new('RGBA', self.im.size, TONGUE), (0, 0), ImageChops.multiply(m2, tg))
            self.ell(cx, cy + 10, w, h, outline=INK, width=14)
        elif m == 'tongue':                        # cheeky: smirk + tongue out at the side
            self.ell(cx + 70, cy + 40, 90, 110, fill=TONGUE, outline=INK, width=16)
            self.line([(cx + 70, cy + 10), (cx + 70, cy + 70)], width=8, fill=(200, 60, 85, 255))
            self.line([(cx - 120, cy + 6), (cx + 140, cy - 8)], width=15)
        elif m == 'talk':
            self.ell(cx, cy, 170, 90, fill=MOUTH_IN, outline=INK, width=20)
            self.ell(cx, cy + 22, 90, 36, fill=TONGUE)
            self.ell(cx, cy, 170, 90, outline=INK, width=20)
        elif m == 'wobble':                        # about-to-cry
            self.line([(cx - 100 + i * 8, cy + 12 * math.sin(i * 0.9) + abs(i - 12.5) * -1.6 + 18) for i in range(26)],
                      width=20)

    def extras(self, spec):
        for e in spec.get('fx', ()):
            if e == 'sweat':
                x, y = 860, 300
                self.poly([(x, y - 70), (x - 34, y), (x + 34, y)], TEAR)
                self.ell(x, y + 4, 70, 70, fill=TEAR)
            elif e == 'blush':
                for cx in EYE_X:
                    for i in range(3):
                        self.line([(cx - 60 + i * 40, 640), (cx - 80 + i * 40, 680)], width=12, fill=(240, 90, 110, 255))
            elif e == 'tears':
                for k, cx in enumerate(EYE_X):
                    x = cx + (-60 if k == 0 else 60)
                    self.d.rounded_rectangle([P(x - 26), P(EYE_Y + 60), P(x + 26), P(EYE_Y + 330)], radius=P(26), fill=TEAR)
            elif e == 'tear1':
                x = EYE_X[1] + 70
                self.poly([(x, EYE_Y + 70), (x - 24, EYE_Y + 130), (x + 24, EYE_Y + 130)], TEAR)
                self.ell(x, EYE_Y + 132, 48, 48, fill=TEAR)
            elif e == 'vein':                      # anger mark
                x, y = 830, 230
                for a in (0, 90, 180, 270):
                    r = math.radians(a + 45)
                    self.line([(x + 18 * math.cos(r), y + 18 * math.sin(r)), (x + 58 * math.cos(r), y + 58 * math.sin(r))],
                              width=18, fill=(220, 40, 50, 255))
            elif e == 'folds':                     # nose-to-mouth creases, the meme 'detailed' look
                for side in (-1, 1):
                    self.line(self.arc_pts(512 + side * 150, MOUTH_Y - 40, 40, 95, 180 if side < 0 else 0, 90 if side < 0 else 90, 10)
                              if False else [(512 + side * 105, MOUTH_Y - 150), (512 + side * 150, MOUTH_Y - 80),
                                             (512 + side * 168, MOUTH_Y - 20)], width=9)
            elif e == 'chin':
                self.line(self.arc_pts(512, MOUTH_Y + 95, 55, 18, 20, 160, 10), width=9)
            elif e == 'rings':                     # dark double ring under/around wide eyes (stress)
                for cx in EYE_X:
                    self.line(self.arc_pts(cx, EYE_Y + 10, 128, 150, 15, 165, 20), width=22)
            elif e == 'zz':
                self.line([(800, 200), (870, 200), (800, 270), (870, 270)], width=14)
            elif e == 'wrinkle':                   # furrowed forehead lines
                for i in range(2):
                    self.line(self.arc_pts(512, 225 + i * 26, 70 - i * 15, 12, 200, 340, 10), width=10)

    def render(self, spec):
        for k in (0, 1):
            self.eye(k, spec)
        for k in (0, 1):
            self.brow(k, spec)
        self.mouth(spec)
        self.extras(spec)
        im = self.im.resize((S, S), Image.LANCZOS)
        z = ZOOM                               # in-engine the features read small on the head: blow them up around the face centre
        big = im.resize((int(S * z), int(S * z)), Image.LANCZOS)
        cx, cy = int(512 * z), int(560 * z)
        return big.crop((cx - 512, cy - 560, cx + 512, cy + 464))


# expression name -> spec. "Cheeky" baseline: half lids, a raised brow, a side grin.
FACES = {
    # meme style: small half-lidded eyes, short heavy brows, crease lines (nose folds, chin), stressed rings
    'neutral':  dict(esize=(130, 110), lid=0.45, pupil=0.3, brow=(4, 30), mouth='smirk', fx=('folds',)),
    'stare':    dict(esize=(130, 110), lid=0.5, pupil=0.3, brow=(0, 34), mouth='wavy', fx=('folds', 'chin')),
    'blank':    dict(esize=(120, 120), pupil=0.12, brow=(0, 30), mouth='flat', fx=('folds',)),
    'happy':    dict(eye='happy', esize=(150, 150), brow=(-8, 10), mouth='grin', fx=('folds',)),
    'joy':      dict(eye='happy', esize=(150, 150), brow=(-12, -6), mouth='laugh', fx=('blush', 'folds')),
    'laugh':    dict(eye='happy', esize=(150, 150), brow=(-12, -6), mouth='laugh', fx=('folds',)),
    'grin':     dict(esize=(140, 120), lid=0.45, lid_tilt=-10, pupil=0.3, brow=(14, 28), brow_r=(-10, 6), mouth='grin_side', fx=('folds',)),
    'smug':     dict(esize=(140, 115), lid=0.55, lid_tilt=10, look=(0.5, 0.2), pupil=0.3, brow=(-4, 30), brow_r=(-14, 8), mouth='smirk', fx=('folds', 'chin')),
    'evil':     dict(esize=(140, 120), lid=0.45, lid_tilt=-18, pupil=0.2, brow=(26, 34), mouth='evil', fx=('folds',)),
    'sus':      dict(esize=(140, 110), lid=0.55, low=0.2, look=(0.7, 0), pupil=0.3, brow=(16, 34), brow_r=(-12, 10), mouth='flat', fx=('folds',)),
    'talk':     dict(esize=(140, 130), lid=0.2, pupil=0.3, brow=(-6, 16), mouth='talk', fx=('folds',)),
    'shock':    dict(esize=(200, 210), pupil=0.1, look=(0.3, -0.2), brow=(-14, -20), mouth='o', fx=('rings', 'folds')),
    'terror':   dict(esize=(210, 220), pupil=0.09, brow=(-22, -16), mouth='gritted_wide', fx=('rings', 'sweat', 'folds')),
    'scream':   dict(esize=(200, 210), pupil=0.09, brow=(-24, -24), mouth='scream', fx=('rings', 'folds')),
    'worried':  dict(esize=(160, 160), lid=0.1, pupil=0.2, brow=(-20, 4), mouth='wavy', fx=('sweat', 'folds')),
    'nervous':  dict(esize=(160, 160), lid=0.1, pupil=0.18, look=(0.6, 0), brow=(-18, 6), mouth='gritted', fx=('sweat', 'folds')),
    'angry':    dict(esize=(140, 120), lid=0.32, lid_tilt=-20, pupil=0.24, brow=(28, 40), mouth='gritted', fx=('wrinkle', 'folds')),
    'furious':  dict(esize=(140, 125), lid=0.34, lid_tilt=-26, pupil=0.18, brow=(32, 44), mouth='gritted_wide', fx=('vein', 'wrinkle', 'folds', 'chin')),
    'sad':      dict(esize=(140, 130), lid=0.32, lid_tilt=14, look=(0, 0.5), pupil=0.3, brow=(-24, 14), mouth='frown', fx=('folds', 'chin')),
    'teary':    dict(esize=(160, 160), lid=0.1, pupil=0.34, brow=(-24, 6), mouth='wobble', fx=('tear1', 'folds')),
    'cry':      dict(eye='closed', esize=(150, 150), brow=(-26, 8), mouth='scream', fx=('tears', 'folds')),
    'sob':      dict(eye='closed', esize=(150, 150), brow=(-28, 6), mouth='laugh', fx=('tears', 'folds')),
    'pain':     dict(eye='closed', esize=(150, 150), brow=(26, 30), mouth='gritted_wide', fx=('sweat', 'wrinkle', 'folds')),
    'love':     dict(eye='heart', esize=(170, 170), brow=(-10, 0), mouth='grin', fx=('blush',)),
    'blushing': dict(esize=(140, 120), lid=0.3, look=(-0.5, 0.3), pupil=0.3, brow=(-14, 14), mouth='smile', fx=('blush',)),
    'sleep':    dict(eye='closed', esize=(150, 150), brow=(-4, 30), mouth='o', mouth_dy=10, fx=('zz', 'folds')),
    'dizzy':    dict(eye='x', brow=(-14, 6), mouth='tongue', fx=('folds',)),
}


def sheet(path, names=None):
    names = names or list(FACES)
    cols = 7
    rows = (len(names) + cols - 1) // cols
    t = 300
    out = Image.new('RGB', (cols * t, rows * t), (230, 196, 160))
    from PIL import ImageDraw as D
    for i, n in enumerate(names):
        im = Face().render(FACES[n]).resize((t, t), Image.LANCZOS)
        out.paste(im, ((i % cols) * t, (i // cols) * t), im)
        D.Draw(out).text(((i % cols) * t + 8, (i // cols) * t + 6), n, fill=(0, 0, 0))
    out.save(path, quality=90)


def install(avatar):
    d = os.path.join('assets', 'avatars_classic', avatar, 'faces')
    os.makedirs(d, exist_ok=True)
    for n, spec in FACES.items():
        im = Face().render(spec)
        im.save(os.path.join(d, n + '.png'))
        if n == 'neutral':
            im.save(os.path.join('assets', 'avatars_classic', avatar, 'face.png'))
    print('faces ->', d, len(FACES))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '--sheet':
        sheet(a[1])
    else:
        for av in a:
            install(av)
