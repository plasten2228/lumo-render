"""Mature line faces (owner 12-19: "the faces are childish"). Roblox-meme style: small dot / line eyes, thin
angled brows, simple ink mouths, no big round eyes or blush. Drawn procedurally (original art).
install(avatar) writes assets/avatars_classic/<avatar>/faces/*.png + face.png. Run from the engine folder."""
import os, math
from PIL import Image, ImageDraw, ImageFilter

INK = (22, 22, 24, 255)
S = 4                     # supersample
CX, EY, MY = 512, 520, 720   # face centre x, eye line, mouth line (1024 texture)
EX = 105                  # eye half-spacing


def _brow(d, side, ang, y=None, length=78, w=13, lift=0):
    """side -1 left, +1 right; ang > 0 = inner end down (angry), < 0 = inner end up (sad/worried)."""
    y = (EY - 68 - lift) if y is None else y
    xo = CX + side * EX
    x_in, x_out = xo - side * length / 2, xo + side * length / 2
    dy = math.tan(math.radians(ang)) * length / 2
    d.line([(x_in * S, (y + dy) * S), (x_out * S, (y - dy) * S)], fill=INK, width=w * S)


def _eyes(d, kind, side):
    x = CX + side * EX
    if kind == 'dot':
        r = 17; d.ellipse([(x - r) * S, (EY - r * 1.25) * S, (x + r) * S, (EY + r * 1.25) * S], fill=INK)
    elif kind == 'small':
        r = 11; d.ellipse([(x - r) * S, (EY - r) * S, (x + r) * S, (EY + r) * S], fill=INK)
    elif kind == 'wide':                      # shocked: white ring + tiny pupil
        r = 30; d.ellipse([(x - r) * S, (EY - r) * S, (x + r) * S, (EY + r) * S], fill=(255, 255, 255, 255), outline=INK, width=8 * S)
        p = 8; d.ellipse([(x - p) * S, (EY - p) * S, (x + p) * S, (EY + p) * S], fill=INK)
    elif kind == 'happy':                     # closed ^ arcs
        d.arc([(x - 30) * S, (EY - 18) * S, (x + 30) * S, (EY + 30) * S], 200, 340, fill=INK, width=11 * S)
    elif kind == 'shut':                      # closed flat lines (sleep / pain)
        d.line([((x - 28) * S, EY * S), ((x + 28) * S, (EY + 4) * S)], fill=INK, width=10 * S)
    elif kind == 'lid':                       # half-lidded smug/bored: flat lid over a dot
        r = 16; d.ellipse([(x - r) * S, (EY - r) * S, (x + r) * S, (EY + r) * S], fill=INK)
        d.rectangle([(x - 30) * S, (EY - 40) * S, (x + 30) * S, (EY - 2) * S], fill=(0, 0, 0, 0))
        d.line([((x - 30) * S, (EY - 2) * S), ((x + 30) * S, (EY - 2) * S)], fill=INK, width=9 * S)
    elif kind == 'x':
        for a, b in ((-1, 1), (1, -1)):
            d.line([((x - 20) * S, (EY - 20 * a) * S), ((x + 20) * S, (EY + 20 * a) * S)], fill=INK, width=9 * S)
    elif kind == 'swirl':
        for r in (26, 15, 5):
            d.arc([(x - r) * S, (EY - r) * S, (x + r) * S, (EY + r) * S], 0, 300, fill=INK, width=6 * S)
    elif kind == 'wink' and side > 0:
        _eyes(d, 'happy', side)
    elif kind == 'wink':
        _eyes(d, 'dot', side)


def _mouth(d, kind):
    if kind == 'smile':
        d.arc([(CX - 70) * S, (MY - 60) * S, (CX + 70) * S, (MY + 20) * S], 20, 160, fill=INK, width=10 * S)
    elif kind == 'smirk':
        d.arc([(CX - 40) * S, (MY - 50) * S, (CX + 90) * S, (MY + 14) * S], 25, 120, fill=INK, width=10 * S)
    elif kind == 'flat':
        d.line([((CX - 45) * S, MY * S), ((CX + 45) * S, MY * S)], fill=INK, width=10 * S)
    elif kind == 'frown':
        d.arc([(CX - 60) * S, (MY - 6) * S, (CX + 60) * S, (MY + 70) * S], 205, 335, fill=INK, width=10 * S)
    elif kind == 'grin':                      # small open smile
        d.chord([(CX - 60) * S, (MY - 75) * S, (CX + 60) * S, (MY + 45) * S], 0, 180, fill=INK)
    elif kind in ('open', 'laugh'):           # black D mouth with a white teeth band
        h = 95 if kind == 'laugh' else 70
        box = [(CX - 95) * S, (MY - 40 - h) * S, (CX + 95) * S, (MY - 40 + h) * S]
        d.chord(box, 0, 180, fill=INK)
        d.rectangle([(CX - 70) * S, (MY - 40) * S, (CX + 70) * S, (MY - 18) * S], fill=(255, 255, 255, 255))
    elif kind == 'o':
        d.ellipse([(CX - 26) * S, (MY - 34) * S, (CX + 26) * S, (MY + 34) * S], fill=INK)
    elif kind == 'teeth':                     # gritted: white bar with ink outline + lines
        d.rounded_rectangle([(CX - 80) * S, (MY - 28) * S, (CX + 80) * S, (MY + 24) * S], 14 * S, fill=(255, 255, 255, 255), outline=INK, width=8 * S)
        d.line([((CX - 76) * S, (MY - 2) * S), ((CX + 76) * S, (MY - 2) * S)], fill=INK, width=5 * S)
        for x in (-40, 0, 40):
            d.line([((CX + x) * S, (MY - 26) * S), ((CX + x) * S, (MY + 22) * S)], fill=INK, width=5 * S)
    elif kind == 'wavy':
        pts = [((CX - 60 + i * 10) * S, (MY + 10 * math.sin(i * 1.2)) * S) for i in range(13)]
        d.line(pts, fill=INK, width=9 * S, joint='curve')
    elif kind == 'tongue':
        _mouth(d, 'open')
        d.ellipse([(CX - 30) * S, (MY + 10) * S, (CX + 40) * S, (MY + 60) * S], fill=(214, 92, 110, 255))


# name: (eyes, brow angle or None, brow lift, mouth, extra)
SPEC = {
    'neutral': ('dot', None, 0, 'smile', None), 'talk': ('dot', None, 0, 'grin', None), 'happy': ('dot', None, 0, 'smile', None),
    'joy': ('happy', -6, 10, 'open', None), 'laugh': ('happy', -8, 12, 'laugh', None), 'grin': ('dot', None, 0, 'open', None),
    'blushing': ('happy', -6, 6, 'smile', 'blush'), 'smug': ('lid', 10, 0, 'smirk', None), 'stare': ('small', 0, 0, 'flat', None),
    'sus': ('lid', 14, -4, 'flat', None), 'evil': ('lid', 22, -4, 'smirk', None), 'blank': ('small', 0, 0, 'flat', None),
    'shock': ('wide', -12, 16, 'o', None), 'terror': ('wide', -20, 14, 'open', 'sweat'), 'scream': ('wide', -18, 16, 'laugh', None),
    'worried': ('dot', -18, 6, 'wavy', 'sweat'), 'nervous': ('dot', -16, 4, 'wavy', 'sweat'), 'angry': ('dot', 22, -6, 'frown', None),
    'furious': ('small', 30, -8, 'teeth', 'vein'), 'sad': ('dot', -22, 4, 'frown', None), 'teary': ('dot', -22, 4, 'frown', 'tear'),
    'cry': ('shut', -24, 4, 'open', 'tears'), 'sob': ('shut', -24, 4, 'laugh', 'tears'), 'pain': ('shut', 20, -4, 'teeth', None),
    'love': ('happy', -6, 8, 'smile', 'blush'), 'sleep': ('shut', 0, -2, 'o', 'zz'), 'dizzy': ('swirl', None, 0, 'wavy', None),
    'wink': ('wink', 0, 4, 'smirk', None), 'derp': ('small', -10, 10, 'tongue', None), 'bored': ('lid', 0, -2, 'flat', None),
    'determined': ('small', 18, -4, 'flat', None), 'tired': ('lid', -10, -4, 'wavy', None), 'confused': ('dot', None, 0, 'wavy', 'qbrow'),
}
ALIAS = {'scared': 'terror', 'shocked': 'shock', 'crying': 'cry', 'checkit': 'sus', 'excited': 'joy', 'smile': 'happy',
         'serious': 'blank', 'exhausted': 'tired', 'disgusted': 'pain', 'inlove': 'love', 'sleeping': 'sleep'}


def draw(name):
    eyes, ang, lift, mouth, extra = SPEC[ALIAS.get(name, name)]
    im = Image.new('RGBA', (1024 * S, 1024 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for side in (-1, 1):
        _eyes(d, eyes, side)
        if ang is not None:
            _brow(d, side, ang, lift=lift)
    if extra == 'qbrow':
        _brow(d, -1, -14, lift=14); _brow(d, 1, 10, lift=-2)
    _mouth(d, mouth)
    if extra == 'blush':
        for side in (-1, 1):
            x = CX + side * 150
            for k in (-22, 0, 22):
                d.line([((x + k - 8) * S, (EY + 80) * S), ((x + k + 8) * S, (EY + 60) * S)], fill=(214, 110, 120, 255), width=6 * S)
    if extra == 'sweat':
        x, y = CX + 190, EY - 90
        d.polygon([(x * S, (y - 40) * S), ((x - 18) * S, y * S), ((x + 18) * S, y * S)], fill=(120, 190, 240, 255))
        d.ellipse([(x - 18) * S, (y - 16) * S, (x + 18) * S, (y + 20) * S], fill=(120, 190, 240, 255))
    if extra in ('tear', 'tears'):
        for side in ((1,) if extra == 'tear' else (-1, 1)):
            x = CX + side * EX
            d.line([(x * S, (EY + 22) * S), (x * S, (EY + 120) * S)], fill=(110, 180, 235, 255), width=16 * S)
    if extra == 'vein':
        x, y = CX + 175, EY - 130
        for a in (0, 90, 180, 270):
            r = math.radians(a + 45)
            d.arc([(x - 34 + 30 * math.cos(r)) * S, (y - 34 + 30 * math.sin(r)) * S, (x + 34 + 30 * math.cos(r)) * S,
                   (y + 34 + 30 * math.sin(r)) * S], a + 135, a + 225, fill=(200, 40, 40, 255), width=9 * S)
    if extra == 'zz':
        d.text(((CX + 170) * S, (EY - 190) * S), 'z', fill=INK)
    im = im.resize((1024, 1024), Image.LANCZOS)
    Z = 2.2                                    # features fill the face area like the reference channels
    big = im.resize((int(1024 * Z), int(1024 * Z)), Image.LANCZOS)
    cx, cy = int(512 * Z), int(593 * Z)
    return big.crop((cx - 512, cy - 640, cx + 512, cy + 384)).filter(ImageFilter.SMOOTH)


def install(avatar, neutral=None):
    d = os.path.join('assets', 'avatars_classic', avatar, 'faces'); os.makedirs(d, exist_ok=True)
    names = set(SPEC) | set(ALIAS)
    for n in names:
        draw(n).save(os.path.join(d, n + '.png'))
    draw(neutral or 'neutral').save(os.path.join(d, 'neutral.png'))
    draw(neutral or 'neutral').save(os.path.join('assets', 'avatars_classic', avatar, 'face.png'))
    print('line faces ->', d, len(names))


if __name__ == '__main__':
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else 'line_faces_sheet.png'
    keys = list(SPEC)
    W = 8; sheet = Image.new('RGB', (W * 256, ((len(keys) + W - 1) // W) * 256), (244, 214, 186))
    for i, k in enumerate(keys):
        f = draw(k).resize((256, 256)); sheet.paste(f, ((i % W) * 256, (i // W) * 256), f)
    sheet.save(out); print(out)
