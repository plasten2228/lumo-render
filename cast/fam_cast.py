"""Blox Toons family (owner 2026-12-18: like the competitors' family-skit cast: plain everyday clothes, light skin,
meme faces). Our own from-scratch body meshes (lumo_body.py), our outfits, meme_faces.py expressions.
Run from kitroot/town-story-engine:  python3 /home/user/lumo-render/cast/fam_cast.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import our_outfits as O
import meme_faces as M

FAM = {   # name: (base for hair/hats, role, outfit, height). v2 (owner 12-18: "they look childish"): muted grown-up
          # colours and layers (leather jackets over tees/hoodies, cardigans, dark denim), like the competitors.
  'fam_kid':     ('doctor',  'the naughty kid (me)', dict(top=dict(style='hoodie', color='#1F2A44', trim='#18213A', zip='#C9CDD2', fabric='fleece', deco='skull'), bottom=dict(style='jeans', color='#5277A8', shoes='#2F2F33', sole='#FFFFFF', accent='#3CC35A', cargo=True), photo=dict(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces_sheet', 'family2.png'), torso=(985,284,1160,462), left_arm=(1162,284,1248,460), right_arm=(895,284,983,460), left_leg=(1073,462,1160,632), right_leg=(985,462,1073,632))), 0.78),
  'fam_sis':     ('mia',     'big sister',          dict(top=dict(style='hoodie', color='#857C8F', trim='#6F6779', fabric='fleece'), bottom=dict(style='jeans', color='#1E1F24', shoes='#F2F2F2', sole='#D8D8D8')), 0.9),
  'fam_mom':     ('mom',     'Mom (pink cardigan, apron)', dict(top=dict(style='jacket', color='#E3C2B4', trim='#D3AE9E', inner='#F7E1E6', deco='apron', fabric='knit'), bottom=dict(style='skirt', color='#F2CDD6', shoes='#8A5A44', sole='#5A3A2A'), photo=dict(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces_sheet', 'family1.png'), left_arm=(472,334,535,460), right_arm=(287,334,345,460), left_leg=(409,462,470,585), right_leg=(347,462,409,585))), 1.3),
  'fam_dad':     ('dad',     'Dad (shades, black jacket, blue tee)', dict(top=dict(style='jacket', color='#1C1C20', trim='#141417', inner='#2F8FD0', fabric='leather', cuffs='#F2F2F2'), bottom=dict(style='jeans', color='#2A3550', shoes='#1C1C22', sole='#F2F2F2'), photo=dict(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces_sheet', 'family1.png'), left_arm=(212,334,278,460), right_arm=(26,334,82,460))), 1.4),
  'fam_grandpa': ('gary',    'Grandpa (bald, white moustache, glasses, sweater vest)', dict(top=dict(style='sweater', color='#7A5430', trim='#664626', fabric='knit', sleeve_color='#CFE0EE', sleeve_fabric='fleece', collar='#CFE0EE'), bottom=dict(style='slacks', color='#7A5536', shoes='#3A2618', sole='#1E140C', belt='#2A1A10'), photo=dict(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces_sheet', 'family2.png'), torso=(190, 284, 370, 462), left_arm=(374, 284, 456, 460), right_arm=(456, 284, 374, 460), left_leg=(288, 462, 383, 632), right_leg=(190, 462, 288, 632))), 1.28),
  'fam_grandma': ('grandma', 'Grandma (white bun, glasses, lilac cardigan)', dict(top=dict(style='jacket', color='#C7A8DE', trim='#B596CE', inner='#F6EEF2', fabric='knit'), bottom=dict(style='slacks', color='#EADCF0', shoes='#B89A8A', sole='#8A6E60'), photo=dict(file=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces_sheet', 'family2.png'), torso=(587,284,758,462), left_arm=(760,284,843,460), right_arm=(502,284,585,460), left_leg=(673,462,758,632), right_leg=(587,462,673,632))), 1.22),
  'fam_rich':    ('skye',    'Dad friend: the rich one', dict(top=dict(style='suit', color='#18181B', inner='#F2F2F0', tie='#E2B44A', pocket=True), bottom=dict(style='slacks', color='#141417', shoes='#141417', sole='#0C0C0C', belt='#E2B44A')), 1.42),
  'fam_gym':     ('principal', 'Dad friend: the white-suit trickster', dict(top=dict(style='suit', color='#F3EEE2', inner='#FAFAF8', tie='#8A8A90', pocket=True), bottom=dict(style='slacks', color='#F3EEE2', shoes='#141417', sole='#0C0C0C', belt='#2A2A2E')), 1.45),
  'fam_biker':   ('pizza_guy', 'Dad friend: biker boss', dict(top=dict(style='jacket', color='#18181B', trim='#101012', inner='#E9E9E6', zip='#B8BCC2', fabric='leather'), bottom=dict(style='jeans', color='#23252B', shoes='#3A2618', sole='#1E140C')), 1.42),
  'fam_goof':    ('red',     'the little chubby friend', dict(top=dict(style='tee', color='#F4F4F2', trim='#E2E2E0', sleeves='short'), bottom=dict(style='jeans', color='#3C69AE', shoes='#FFFFFF', sole='#E0E0E0')), 1.28),
}
O.SKIN.update({'fam_rich': '#F1CFB0', 'fam_gym': '#F1D3B8', 'fam_biker': '#E8C09C', 'fam_goof': '#F4D3B5', 'fam_kid': '#F4D3B5', 'fam_sis': '#F6D5B6', 'fam_mom': '#F4D0B0', 'fam_dad': '#F2F2F0', 'fam_grandpa': '#F0CDB0', 'fam_grandma': '#F3D3BA'})
O.LOOK.update({
  'fam_rich': dict(drop=['Glasses'], add=[{'from': 'skye', 'match': 'Glasses', 'offset': [0, -0.95, 0.05]}]), 'fam_gym': dict(drop=['GrayOfficerStache']), 'fam_biker': dict(drop=['Cap', 'Beard'], add=[{'from': 'skye', 'match': 'Glasses', 'offset': [0, -0.95, 0.05]}]), 'fam_goof': dict(drop=['Red Bear Beanie', 'Messy Hair']),
  'fam_kid': dict(),
  'fam_dad': dict(add=[{'from': 'skye', 'match': 'Glasses', 'offset': [0, -0.95, 0.05]}]),
  'fam_mom': dict(),
  'fam_grandpa': dict(drop=['Hair', 'Cap', 'Hat'], add=[{'from': 'fogg', 'match': 'mustache'}, {'from': 'teacher', 'match': 'round glasses'}]),
  'fam_grandma': dict(drop=['wispy', 'MeshPart'], add=[{'from': 'rosa', 'match': 'Spring Floral Bun'}, {'from': 'teacher', 'match': 'round glasses'}])})

NEUTRAL = {'fam_rich': 'smug', 'fam_gym': 'smug', 'fam_biker': 'serious', 'fam_goof': 'derp', 'fam_dad': 'serious', 'fam_kid': 'determined', 'fam_mom': 'happy', 'fam_grandpa': 'happy', 'fam_grandma': 'smile', 'fam_sis': 'smug'}
WHITEN = {'fam_grandpa': ['mustache'], 'fam_grandma': ['Spring Floral Bun']}


HEAD = {'fam_rich': 1.05, 'fam_gym': 1.0, 'fam_biker': 1.05, 'fam_goof': 1.1, 'fam_kid': 1.0, 'fam_sis': 1.05, 'fam_mom': 1.05, 'fam_dad': 1.05, 'fam_grandpa': 1.05, 'fam_grandma': 1.05}
WIDE = {'fam_rich': 1.15, 'fam_gym': 1.15, 'fam_biker': 1.25, 'fam_goof': 1.3, 'fam_kid': 1.0, 'fam_sis': 1.0, 'fam_mom': 1.12, 'fam_dad': 1.15, 'fam_grandpa': 1.12, 'fam_grandma': 1.1}


def big_head(n):
    """Owner 2026-12-18 (his own drawings): big heads, almost as wide as the torso. Scales the head and everything
    worn on it (hair, glasses, moustache) about the neck."""
    import json
    import numpy as np
    k = HEAD.get(n)
    if not k: return
    d = f'assets/avatars_classic/{n}/'; av = json.load(open(d + 'avatar.json'))
    V = np.array(av['parts']['Head']['verts'], float)
    c = np.array([(V[:, 0].min() + V[:, 0].max()) / 2, V[:, 1].min(), (V[:, 2].min() + V[:, 2].max()) / 2])
    av['parts']['Head']['verts'] = ((V - c) * k + c).round(5).tolist()
    for a in av['accessories']:
        A = np.array(a['verts'], float); a['verts'] = ((A - c) * k + c).round(5).tolist()
    json.dump(av, open(d + 'avatar.json', 'w'))


def round_head(n):
    """Competitor look (2026-12-18): round, egg-like heads instead of box heads. Pushes the head's box corners
    onto an ellipse (top view) and rounds the top edge; face texture stays in place."""
    import json
    import numpy as np
    d = f'assets/avatars_classic/{n}/'; av = json.load(open(d + 'avatar.json')); h = av['parts']['Head']
    V = np.array(h['verts'], float); lo, hi = V.min(0), V.max(0); c = (lo + hi) / 2; r = (hi - lo) / 2
    u = (V[:, 0] - c[0]) / r[0]; w = (V[:, 2] - c[2]) / r[2]; t = (V[:, 1] - lo[1]) / (hi[1] - lo[1])
    u2 = u * np.sqrt(np.clip(1 - w * w / 2, 0, 1)); w2 = w * np.sqrt(np.clip(1 - u * u / 2, 0, 1))
    top = np.clip((t - 0.55) / 0.45, 0, 1); bot = np.clip((0.2 - t) / 0.2, 0, 1)
    sq = np.sqrt(np.clip(1 - (0.55 * top) ** 2, 0, 1)) * np.sqrt(np.clip(1 - (0.35 * bot) ** 2, 0, 1))
    V[:, 0] = c[0] + u2 * r[0] * 1.04 * sq; V[:, 2] = c[2] + w2 * r[2] * 1.04 * sq
    V[:, 1] = V[:, 1] - 0.10 * r[1] * (top * np.sqrt(u2 * u2 + w2 * w2)) ** 2
    F = np.array(h['faces'], int); N = np.zeros_like(V)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    for i in range(3): np.add.at(N, F[:, i], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    if (N * (V - c)).sum() < 0: N = -N
    h['verts'] = V.round(5).tolist(); h['normals'] = N.round(4).tolist()
    json.dump(av, open(d + 'avatar.json', 'w'))


def wide_body(n):
    """Owner 2026-12-19: keep the v5 look, just make them bigger: the whole body wider and deeper (joints move
    with it), so adults look big and mature."""
    import json
    import numpy as np
    k = WIDE.get(n)
    if not k: return
    d = f'assets/avatars_classic/{n}/'; av = json.load(open(d + 'avatar.json'))
    S = np.array([k, 1.0, k])
    def sc(a):
        return (np.array(a, float) * S).round(5).tolist()
    for p in av['parts'].values():
        p['verts'] = sc(p['verts'])
        for key in ('center', 'pivot'):
            if key in p: p[key] = sc(p[key])
    for a in av['accessories']:
        a['verts'] = sc(a['verts'])
        for key in ('center', 'pivot'):
            if key in a: a[key] = sc(a[key])
    json.dump(av, open(d + 'avatar.json', 'w'))


def whiten(n):
    import json
    from PIL import Image, ImageOps
    d = f'assets/avatars_classic/{n}/'; av = json.load(open(d + 'avatar.json'))
    for a in av['accessories']:
        if any(k in a['name'] for k in WHITEN.get(n, [])):
            im = Image.open(d + a['texture']).convert('RGBA'); al = im.split()[3]
            g = ImageOps.autocontrast(im.convert('L')).point(lambda v: 175 + v * 80 // 255)
            out = Image.merge('RGBA', (g, g, g.point(lambda v: min(255, v + 4)), al))
            a['texture'] = 'white_' + os.path.basename(a['texture']); out.save(d + a['texture'])
    json.dump(av, open(d + 'avatar.json', 'w'))

if __name__ == '__main__':
    names = sys.argv[1:] or list(FAM)
    for n in names:
        base, role, S, h = FAM[n]
        O.build(n, base, role, S, h)
        big_head(n); wide_body(n)
        whiten(n)
        import sheet_faces; sheet_faces.install(n, NEUTRAL.get(n), adult=n in ('fam_kid', 'fam_sis', 'fam_mom', 'fam_dad', 'fam_grandpa', 'fam_grandma', 'fam_rich', 'fam_gym', 'fam_biker', 'fam_goof'))     # owner's own expressions sheet (2026-12-18)
        import meme_faces as MF; MF.FACES.update(MF.MATURE); MF.install(n)     # v7 mature faces on top (owner 12-19)
        if n in ('fam_grandpa', 'fam_grandma'):
            import glob as G
            from PIL import Image
            sys.argv = ['x']
            import importlib.util as U
            sp = U.spec_from_file_location('oldf_src', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'old_faces.py'))
            src = open(sp.origin).read().split('\ngrandpa_hair_and_glasses()')[0]
            ns = {}; exec(src, ns)
            for f in G.glob(f'assets/avatars_classic/{n}/faces/*.png') + [f'assets/avatars_classic/{n}/face.png']:
                ns['old'](Image.open(f).convert('RGBA'), False, os.path.basename(f)[:-4] in ('angry', 'furious', 'evil')).save(f)
