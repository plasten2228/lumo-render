"""Old-person faces for lp_grandpa / lp_grandma: every engine expression + wrinkles, grey bushy brows (+ white
moustache for grandpa). Writes assets/avatars_classic/<name>/faces/<expr>.png (the renderer prefers these) and
the avatar's own face.png. Run from kitroot/town-story-engine:  python ../../project/lamp/cast/old_faces.py
"""
import glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = 'assets/generated/faces'
LINE = (110, 70, 50, 220)
GREY = (232, 232, 228, 255)


def old(face, moustache, angry=False):
    im = face.copy()
    a = np.array(im)
    # brows: dark pixels in the brow band -> grey, thickened
    band = np.zeros(a.shape[:2], bool); band[150:345, :] = True
    from scipy import ndimage
    dk = (a[:, :, 3] > 100) & (a[:, :, :3].max(2) < 80)
    lab, n = ndimage.label(dk)
    dark = np.zeros_like(dk)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl[0].stop <= 360 and sl[0].start >= 120:      # a whole brow stroke, not an eye ring
            dark |= lab == i
    has_brows = dark.sum() > 500
    if angry:                                              # drawn V brows: inner ends low
        a[dark] = (0, 0, 0, 0); has_brows = False; im = Image.fromarray(a)
    if has_brows:
        m = Image.fromarray((dark * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(25))
        mm = np.array(m) > 0
        a[mm] = GREY
        # dark outline so the white brows read on light skin
        ring = (np.array(m.filter(ImageFilter.MaxFilter(7))) > 0) & ~mm & band
        a[ring] = (90, 90, 90, 255)
        im = Image.fromarray(a)
    d = ImageDraw.Draw(im)
    if not has_brows:
        tilt = 40 if angry else 8
        top = 290 if angry else 300
        for x0, x1, s in ((215, 440, 1), (584, 809, -1)):
            p0, p1 = (x0, top - tilt * s), (x1, top + tilt * s)
            d.line([p0, p1], fill=(90, 90, 90, 255), width=60)
            d.line([p0, p1], fill=GREY, width=46)
    # forehead wrinkles
    for y in (110, 160):
        d.arc([300, y - 30, 724, y + 30], 200, 340, fill=LINE, width=14)
    # crow's feet
    for cx, s in ((185, -1), (839, 1)):
        for dy in (-25, 0, 25):
            d.line([(cx, 480 + dy * 0.4), (cx + s * 45, 480 + dy * 1.6)], fill=LINE, width=11)
    # smile lines
    d.arc([250, 560, 420, 800], 100, 190, fill=LINE, width=12)
    d.arc([604, 560, 774, 800], -10, 80, fill=LINE, width=12)
    # eye bags
    for cx in (350, 674):
        d.arc([cx - 90, 560, cx + 90, 640], 20, 160, fill=LINE, width=10)
    if moustache:
        pts = [(330, 715), (370, 640), (440, 618), (512, 645), (584, 618), (654, 640), (694, 715), (630, 690),
               (570, 680), (512, 700), (454, 680), (394, 690)]
        d.polygon(pts, fill=(80, 80, 80, 255), outline=(80, 80, 80, 255), width=10)
        d.polygon(pts, fill=GREY)
    return im


def grandpa_hair_and_glasses():
    """lp_grandpa: the teacher's grey hair + round glasses (instead of long brown hair), glasses raised to the eyes."""
    import json, shutil
    A = 'assets/avatars_classic/'
    p = A + 'lp_grandpa/avatar.json'; g = json.load(open(p))
    if any('glasses' in a['name'] for a in g['accessories']):
        return
    t = json.load(open(A + 'teacher/avatar.json'))
    g['accessories'] = t['accessories']
    for a in g['accessories']:
        shutil.copy(A + 'teacher/' + a['texture'], A + 'lp_grandpa/' + a['texture'])
        if 'glasses' in a['name']:
            a['verts'] = [[x, y + 0.12, z] for x, y, z in a['verts']]
        else:
            a['verts'] = [[x, y + 0.10, z] for x, y, z in a['verts']]
    json.dump(g, open(p, 'w'))


grandpa_hair_and_glasses()
for name, mou in (('lp_grandpa', True), ('lp_grandma', False)):
    out = f'assets/avatars_classic/{name}/faces'; os.makedirs(out, exist_ok=True)
    for f in glob.glob(SRC + '/*.png'):
        old(Image.open(f).convert('RGBA'), mou, os.path.basename(f)[:-4] in ('angry', 'furious', 'evil')).save(os.path.join(out, os.path.basename(f)))
    old(Image.open(SRC + '/neutral.png').convert('RGBA'), mou).save(f'assets/avatars_classic/{name}/face.png')
    print(name, 'faces ->', out)
