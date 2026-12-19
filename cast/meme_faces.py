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
MOUTH_IN = (16, 12, 14, 255)      # classic meme mouths are black inside
TONGUE = (200, 70, 90, 255)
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
        if kind == 'dot':                       # classic minimal face: solid black oval eyes
            self.ell(cx + spec.get('look', (0, 0))[0] * 20, cy, w, h, fill=INK)
            cut = spec.get('cut')               # v4: a heavy brow slices the top off (angry/sad), like the competitors
            if cut:
                frac, slope = cut               # frac of the eye height hidden; slope + = inner end lower
                y0 = cy - h / 2 + frac * h
                inner = -side                   # direction towards the nose
                yin, yout = y0 + slope, y0 - slope
                xin, xout = cx + inner * w, cx - inner * w
                self.d.polygon([(P(xout), P(yout)), (P(xin), P(yin)), (P(xin), P(cy - h)), (P(xout), P(cy - h))],
                               fill=(0, 0, 0, 0))
                self.line([(cx - inner * w * 0.95, yout - 4), (cx + inner * w * 0.95, yin - 4)], width=spec.get('brow_w', 26))
            return
        if kind == 'void':                      # v5 (Etemes look): huge black eyes with one tiny white glint
            self.ell(cx, cy, w, h, fill=INK)
            gx = cx + spec.get('look', (0, 0))[0] * w * 0.2
            self.ell(gx - side * w * 0.08, cy - h * 0.05, w * 0.12, w * 0.12, fill=WHITE)
            return
        if kind == 'sly':                       # v5: narrow squinted eyes, lower lid curved up, a crease line above
            self.line(self.arc_pts(cx, cy + 22, w * 0.5, h * 0.35, 200, 340), width=16)
            self.line(self.arc_pts(cx, cy + 34, w * 0.42, h * 0.12, 200, 340), width=10)
            self.line([(cx - side * w * 0.55, cy - 40), (cx + side * w * 0.45, cy - 62)], width=12)
            return
        if kind == 'ring':                      # v4: big round white eyes, thick ink ring, brown iris + small pupil
            r = w / 2
            self.ell(cx, cy, w, w, fill=WHITE, outline=INK, width=22)
            lx = cx + spec.get('look', (0, 0))[0] * r * 0.3
            ly = cy + spec.get('look', (0, 0))[1] * r * 0.3
            self.ell(lx, ly, w * 0.55, w * 0.55, fill=(120, 70, 40, 255))
            self.ell(lx, ly, w * 0.28, w * 0.28, fill=INK)
            self.ell(lx + w * 0.08, ly - w * 0.09, w * 0.1, w * 0.1, fill=WHITE)
            self.ell(cx, cy, w, w, outline=INK, width=22)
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
        elif m == 'frown_big':                     # v4: deep thick upside-down U + a small chin crease
            self.line(self.arc_pts(cx, cy + 70, 120, 95, 195, 345), width=26)
            self.line(self.arc_pts(cx, cy + 120, 40, 12, 20, 160, 8), width=11)
        elif m == 'wide_smile':                    # v5: long closed smile, curled corners
            self.line(self.arc_pts(cx, cy - 70, 175, 75, 20, 160, 30), width=18)
            for sd in (-1, 1):
                self.line(self.arc_pts(cx + sd * 175, cy - 50, 22, 22, 90 - sd * 60, 90 + sd * 10, 6), width=12)
        elif m == 'small_D':                        # v5: a small open grin under the void eyes
            shape = [(cx + 85, cy - 40)] + self.arc_pts(cx, cy - 40, 85, 70, 0, 180, 18)[1:-1] + [(cx - 85, cy - 30)]
            self.poly(shape, MOUTH_IN)
            self.poly([(cx - 70, cy - 30), (cx + 72, cy - 38), (cx + 62, cy - 12), (cx - 60, cy - 6)], (200, 200, 205, 255))
            self.line(shape + [shape[0]], width=14)
        elif m == 'line_wide':                     # v4: long flat mouth (stunned)
            self.line([(cx - 150, cy), (cx + 150, cy + 4)], width=22)
        elif m in ('bigD', 'bigD_side'):           # v4: the competitors' huge laugh: flat top, deep black bowl,
            w, h = 440, 225                         # white top teeth band, pink tongue in the corner
            tilt = 26 if m == 'bigD_side' else 8
            y = cy - 125
            top_l, top_r = (cx - w / 2, y + tilt), (cx + w / 2, y - tilt)
            bowl = self.arc_pts(cx, y, w / 2, h, 0, 180, 36)
            shape = [top_r] + bowl[1:-1] + [top_l]
            self.poly(shape, MOUTH_IN)
            from PIL import ImageChops
            inside = Image.new('L', self.im.size, 0)
            ImageDraw.Draw(inside).polygon([(P(x), P(yy)) for x, yy in shape], fill=255)
            band = Image.new('L', self.im.size, 0)
            ImageDraw.Draw(band).polygon([(P(top_l[0] + 40), P(top_l[1] + 22)), (P(top_r[0] - 40), P(top_r[1] + 22)),
                                          (P(top_r[0] - 60), P(top_r[1] + 82)), (P(top_l[0] + 70), P(top_l[1] + 82))], fill=255)
            self.im.paste(Image.new('RGBA', self.im.size, TEETH), (0, 0), ImageChops.multiply(inside, band))
            tg = Image.new('L', self.im.size, 0)
            ImageDraw.Draw(tg).ellipse([P(cx - 160), P(y + h - 80), P(cx + 10), P(y + h + 40)], fill=255)
            self.im.paste(Image.new('RGBA', self.im.size, (235, 150, 170, 255)), (0, 0), ImageChops.multiply(inside, tg))
            self.line(shape + [shape[0]], width=20)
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
    # v3 (owner 12-18): closer to the competitors' classic meme faces: mostly small black oval eyes, simple line mouths,
    # big black open mouths with a white teeth row, V brows; the detailed 'unimpressed' and 'ringed eyes' for punchlines.
    'neutral':  dict(eye='dot', esize=(46, 74), mouth='smile', mouth_dy=-30),
    'talk':     dict(eye='dot', esize=(46, 74), mouth='talk', mouth_dy=-20),
    'happy':    dict(eye='dot', esize=(46, 74), mouth='grin', mouth_dy=-20),
    'joy':      dict(eye='happy', esize=(120, 120), mouth='grin', fx=('blush',)),
    'laugh':    dict(eye='happy', esize=(120, 120), mouth='laugh'),
    'blushing': dict(eye='happy', esize=(120, 120), mouth='smile', fx=('blush',)),
    'grin':     dict(eye='dot', esize=(46, 74), brow=(14, 70), brow_r=(-8, 50), brow_w=16, mouth='grin_side'),
    'smug':     dict(esize=(130, 110), lid=0.5, lid_tilt=10, pupil=0.3, brow=(-4, 30), brow_r=(-14, 8), mouth='smirk', fx=('folds', 'chin')),
    'stare':    dict(esize=(130, 110), lid=0.5, pupil=0.3, brow=(0, 34), mouth='wavy', fx=('folds', 'chin')),
    'sus':      dict(esize=(140, 110), lid=0.55, low=0.2, look=(0.7, 0), pupil=0.3, brow=(16, 34), brow_r=(-12, 10), mouth='flat', fx=('folds',)),
    'evil':     dict(eye='dot', esize=(46, 70), brow=(30, 80), brow_w=18, mouth='evil'),
    'blank':    dict(eye='dot', esize=(40, 40), mouth='flat'),
    'shock':    dict(esize=(200, 210), pupil=0.1, look=(0.3, -0.2), brow=(-14, -20), mouth='o', fx=('rings', 'folds')),
    'terror':   dict(esize=(210, 220), pupil=0.09, brow=(-22, -16), mouth='gritted_wide', fx=('rings', 'sweat', 'folds')),
    'scream':   dict(eye='dot', esize=(46, 74), brow=(-26, 60), brow_w=16, mouth='scream'),
    'worried':  dict(eye='dot', esize=(46, 74), brow=(-22, 60), brow_w=16, mouth='wavy', fx=('sweat',)),
    'nervous':  dict(eye='dot', esize=(46, 74), brow=(-20, 60), brow_w=16, mouth='gritted', fx=('sweat',)),
    'angry':    dict(eye='dot', esize=(46, 70), brow=(32, 80), brow_w=18, mouth='scream'),
    'furious':  dict(esize=(140, 125), lid=0.34, lid_tilt=-26, pupil=0.18, brow=(32, 44), mouth='gritted_wide', fx=('vein', 'wrinkle', 'folds', 'chin')),
    'sad':      dict(eye='dot', esize=(46, 74), brow=(-26, 60), brow_w=16, mouth='frown'),
    'teary':    dict(eye='dot', esize=(46, 74), brow=(-26, 60), brow_w=16, mouth='wobble', fx=('tear1',)),
    'cry':      dict(eye='closed', esize=(120, 120), brow=(-26, 30), mouth='scream', fx=('tears',)),
    'sob':      dict(eye='closed', esize=(120, 120), brow=(-28, 30), mouth='laugh', fx=('tears',)),
    'pain':     dict(eye='closed', esize=(120, 120), brow=(26, 40), mouth='gritted_wide', fx=('sweat', 'wrinkle')),
    'love':     dict(eye='heart', esize=(150, 150), mouth='grin', fx=('blush',)),
    'sleep':    dict(eye='closed', esize=(120, 120), mouth='o', mouth_dy=10, fx=('zz',)),
    'dizzy':    dict(eye='x', mouth='tongue'),
}

# v4 (owner 12-18, "زيهم بالضبط"): the competitors' exact LOOK (our own drawings): tiny round dot eyes, a huge D laugh,
# heavy brows that cut the eyes, deep thick frowns, big ringed eyes for shock, thicker ink.
DOT = dict(eye='dot', esize=(44, 56))
FACES.update({
    'neutral':  dict(DOT, mouth='smile', mouth_dy=-20),
    'talk':     dict(DOT, mouth='talk', mouth_dy=-10),
    'happy':    dict(DOT, mouth='bigD'),
    'joy':      dict(DOT, mouth='bigD_side'),
    'laugh':    dict(eye='happy', esize=(110, 110), mouth='bigD'),
    'love':     dict(eye='heart', esize=(150, 150), mouth='bigD'),
    'grin':     dict(DOT, brow=(14, 70), brow_r=(-8, 50), brow_w=18, mouth='grin_side'),
    'angry':    dict(eye='dot', esize=(70, 84), cut=(0.42, 26), brow_w=28, mouth='frown_big'),
    'furious':  dict(eye='dot', esize=(70, 84), cut=(0.45, 32), brow_w=30, mouth='gritted_wide', fx=('vein',)),
    'evil':     dict(eye='dot', esize=(60, 74), cut=(0.4, 24), brow_w=26, mouth='evil'),
    'sad':      dict(eye='dot', esize=(60, 74), cut=(0.3, -22), brow_w=22, mouth='frown_big'),
    'teary':    dict(eye='dot', esize=(60, 74), cut=(0.3, -22), brow_w=22, mouth='wobble', fx=('tear1',)),
    'worried':  dict(eye='dot', esize=(56, 70), cut=(0.25, -20), brow_w=20, mouth='wavy', fx=('sweat',)),
    'nervous':  dict(eye='dot', esize=(56, 70), cut=(0.25, -20), brow_w=20, mouth='gritted', fx=('sweat',)),
    'scream':   dict(eye='ring', esize=(170, 170), mouth='scream'),
    'shock':    dict(eye='ring', esize=(190, 190), mouth='line_wide'),
    'terror':   dict(eye='ring', esize=(200, 200), mouth='gritted_wide', fx=('sweat',)),
    'blank':    dict(eye='dot', esize=(40, 44), mouth='line_wide'),
})

# v5 (owner 12-18: "خد تعبيرهم برضه", Etemes): void eyes, lazy heavy-lid laugh, sly squint smile. Our own drawings.
FACES.update({
    'stare':    dict(eye='void', esize=(230, 260), mouth='small_D'),
    'smug':     dict(eye='sly', esize=(200, 120), mouth='wide_smile'),
    'sus':      dict(eye='sly', esize=(200, 120), mouth='flat'),
    'grin':     dict(esize=(150, 120), lid=0.55, lid_tilt=8, pupil=0.3, bags=True, mouth='bigD'),
    'evil':     dict(eye='sly', esize=(200, 120), mouth='evil'),
})


# v6 (owner 12-18: "still childish"): calm grown-up resting face (relaxed lids, small pupils), used for neutral/talk.
CALM = dict(esize=(128, 112), lid=0.36, lid_tilt=4, pupil=0.3)
FACES.update({
    'neutral': dict(CALM, mouth='smile', mouth_dy=-10),
    'talk':    dict(CALM, mouth='talk', mouth_dy=-10),
    'happy':   dict(CALM, lid=0.3, mouth='bigD'),
})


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


# v7 (owner 12-19 "the kid and the faces are too childish", competitors' look): heavy lids, eye bags, cheek folds,
# chin line, gritted teeth, cut brows. Our own drawings.
_LID = dict(esize=(140, 112), lid=0.42, lid_tilt=6, pupil=0.28, bags=True)
MATURE = {
    'neutral': dict(_LID, mouth='flat', fx=('folds', 'chin')),
    'talk':    dict(_LID, mouth='talk', fx=('folds',)),
    'happy':   dict(_LID, lid=0.5, lid_tilt=10, mouth='bigD', fx=('folds',)),
    'smug':    dict(esize=(130, 110), lid=0.55, lid_tilt=12, pupil=0.3, bags=True, brow=(-4, 30), brow_r=(-14, 8), mouth='smirk', fx=('folds', 'chin')),
    'sus':     dict(esize=(140, 110), lid=0.6, low=0.2, look=(0.7, 0), pupil=0.3, brow=(16, 34), brow_r=(-12, 10), mouth='flat', fx=('folds',)),
    'angry':   dict(esize=(140, 120), lid=0.38, lid_tilt=-22, pupil=0.2, brow=(30, 44), mouth='frown_big', fx=('wrinkle', 'folds', 'chin')),
    'furious': dict(esize=(140, 125), lid=0.34, lid_tilt=-26, pupil=0.18, brow=(32, 44), mouth='gritted_wide', fx=('vein', 'wrinkle', 'folds', 'chin')),
    'shock':   dict(esize=(180, 180), pupil=0.12, brow=(-14, -20), mouth='line_wide', fx=('folds',)),
    'terror':  dict(esize=(200, 210), pupil=0.09, brow=(-22, -16), mouth='gritted_wide', fx=('sweat', 'folds')),
    'worried': dict(_LID, lid=0.3, lid_tilt=-8, brow=(-22, 40), mouth='wavy', fx=('sweat', 'folds')),
    'sad':     dict(_LID, lid=0.5, lid_tilt=-14, brow=(-24, 40), mouth='frown_big', fx=('folds', 'chin')),
    'laugh':   dict(eye='closed', esize=(120, 120), brow=(-10, 30), mouth='laugh', fx=('folds',)),
    'pain':    dict(eye='closed', esize=(120, 120), brow=(26, 40), mouth='gritted_wide', fx=('sweat', 'wrinkle')),
    'dizzy':   dict(eye='x', mouth='tongue'),
}
