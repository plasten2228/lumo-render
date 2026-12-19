"""Faces from the owner's own expressions sheet (faces_sheet/sheet.png, 7x4 grid, beige paper).
Cuts every cell, turns the paper transparent, scales it into the face area of a 1024 face texture.
install(avatar) overwrites assets/avatars_classic/<avatar>/faces/*.png + face.png. Run from the engine folder."""
import os
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
GRID = [['smile', 'happy', 'checkit', 'grin', 'laugh', 'blushing', 'excited'],
        ['shocked', 'stare', 'serious', 'angry', 'evil', 'smug', 'nervous'],
        ['scared', 'sad', 'crying', 'furious', 'dizzy', 'sleeping', 'inlove'],
        ['confused', 'wink', 'determined', 'exhausted', 'disgusted', 'bored', 'derp']]
MAP = dict(neutral='smile', talk='happy', happy='happy', joy='excited', laugh='laugh', blushing='blushing', grin='grin',
           smug='smug', stare='stare', sus='checkit', evil='evil', blank='serious', shock='shocked', terror='scared',
           scream='shocked', worried='nervous', nervous='nervous', angry='angry', furious='furious', sad='sad',
           teary='sad', cry='crying', sob='crying', pain='disgusted', love='inlove', sleep='sleeping', dizzy='dizzy',
           wink='wink', derp='derp', bored='bored', determined='determined', tired='exhausted', confused='confused')
BOX = (190, 390, 834, 930)          # where the face goes on the 1024 texture (eyes ~450, mouth ~800)


def cells():
    im = Image.open(os.path.join(HERE, 'faces_sheet', 'sheet.png')).convert('RGB')
    W, H = im.size; sx, sy = W / 1344, H / 756
    a = np.asarray(im).astype(float)
    bg = np.median(a[int(740 * sy):, :, :].reshape(-1, 3), axis=0)
    out = {}
    for r, row in enumerate(GRID):
        for c, name in enumerate(row):
            x0, x1 = (192 * c + 8) * sx, (192 * c + 184) * sx
            y0, y1 = (124 + 164.5 * r) * sy, (124 + 164.5 * r + 122) * sy
            cell = a[int(y0):int(y1), int(x0):int(x1)]
            d = np.sqrt(((cell - bg) ** 2).sum(2))
            al = np.clip((d - 18) / 50, 0, 1)
            rgb = cell.copy()
            ink = al > 0
            # un-mix the paper colour so soft edges stay dark ink, not beige
            k = np.where(al > 0.02, al, 1)[..., None]
            rgb = np.clip((cell - bg * (1 - k)) / k, 0, 255)
            rgba = np.dstack([rgb, al * 255]).astype(np.uint8)
            img = Image.fromarray(rgba, 'RGBA')
            bb = img.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
            out[name] = img.crop(bb)
    return out


def place(art, box=None):
    BOX_ = box or BOX
    bw, bh = BOX_[2] - BOX_[0], BOX_[3] - BOX_[1]
    s = min(bw / art.width, bh / art.height)
    big = art.resize((max(1, int(art.width * s)), max(1, int(art.height * s))), Image.LANCZOS)
    a = np.asarray(big).astype(float)
    al = a[..., 3] / 255
    al = np.clip((al - 0.35) / 0.3, 0, 1)          # crisp edges after the upscale
    a[..., 3] = al * 255
    big = Image.fromarray(a.astype(np.uint8), 'RGBA').filter(ImageFilter.SMOOTH)
    canvas = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
    canvas.paste(big, (BOX_[0] + (bw - big.width) // 2, BOX_[1] + (bh - big.height) // 2), big)
    return canvas


_C = None
ADULT_BOX = (270, 420, 754, 870)      # smaller features read older (big features read babyish)
NO_BROWS = ('smile', 'happy', 'grin', 'excited', 'stare', 'inlove', 'derp')


def add_brows(art):
    """Adult faces: two thick, slightly arched brows above the eyes (for cells drawn without brows)."""
    from PIL import ImageDraw
    a = np.asarray(art)[..., 3] > 120
    h, w = a.shape; top = a[: int(h * 0.5)]
    ys, xs = np.nonzero(top)
    if not len(xs): return art
    pad = int(h * 0.34)
    out = Image.new('RGBA', (w, h + pad), (0, 0, 0, 0)); out.paste(art, (0, pad))
    d = ImageDraw.Draw(out); y0 = pad + ys.min(); lw = max(4, int(h * 0.08))
    for side in (xs < w / 2, xs >= w / 2):
        if not side.any(): continue
        cx = xs[side].mean(); ew = max(xs[side].max() - xs[side].min(), w * 0.12)
        bw = max(ew * 2.2, w * 0.26); by = y0 - pad * 0.62
        d.arc([cx - bw / 2, by, cx + bw / 2, by + pad * 0.9], 205, 335, fill=(20, 20, 20, 255), width=lw)
    return out


def install(avatar, neutral=None, adult=False):
    global _C
    _C = _C or cells()
    d = os.path.join('assets', 'avatars_classic', avatar, 'faces'); os.makedirs(d, exist_ok=True)
    for n, src in MAP.items():
        if n == 'neutral' and neutral: src = neutral
        art = _C[src]
        if adult and src in NO_BROWS: art = add_brows(art)
        im = place(art, ADULT_BOX if adult else None); im.save(os.path.join(d, n + '.png'))
        if n == 'neutral':
            im.save(os.path.join('assets', 'avatars_classic', avatar, 'face.png'))
    print('sheet faces ->', d, len(MAP))


if __name__ == '__main__':
    import sys
    if sys.argv[1:2] == ['--preview']:
        C = cells(); names = list(MAP)
        sheet = Image.new('RGBA', (256 * 7, 256 * ((len(names) + 6) // 7)), (245, 222, 200, 255))
        for i, n in enumerate(names):
            t = place(C[MAP[n]]).resize((256, 256)); sheet.alpha_composite(t, ((i % 7) * 256, (i // 7) * 256))
        sheet.convert('RGB').save(sys.argv[2])
    else:
        for av in sys.argv[1:]:
            install(av)
