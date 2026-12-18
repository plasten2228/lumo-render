"""Blox Toons family (owner 2026-12-18: like the competitors' family-skit cast: plain everyday clothes, light skin,
meme faces). Our own from-scratch body meshes (lumo_body.py), our outfits, meme_faces.py expressions.
Run from kitroot/town-story-engine:  python3 /home/user/lumo-render/cast/fam_cast.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import our_outfits as O
import meme_faces as M

FAM = {   # name: (base for hair/hats, role, outfit, height). v2 (owner 12-18: "they look childish"): muted grown-up
          # colours and layers (leather jackets over tees/hoodies, cardigans, dark denim), like the competitors.
  'fam_kid':     ('dad',     'the cheeky kid (me)', dict(top=dict(style='jacket', color='#5A3B28', trim='#47301F', inner='#E4E1DA', fabric='leather', zip='#C9CDD2'), bottom=dict(style='jeans', color='#27303F', shoes='#F2F2F2', sole='#1C1C22')), None),
  'fam_sis':     ('mia',     'big sister',          dict(top=dict(style='hoodie', color='#857C8F', trim='#6F6779', fabric='fleece'), bottom=dict(style='jeans', color='#1E1F24', shoes='#F2F2F2', sole='#D8D8D8')), 1.05),
  'fam_mom':     ('mom',     'Mom (apron)',         dict(top=dict(style='jacket', color='#2E8C80', trim='#257368', inner='#F6F1E6', deco='apron', fabric='knit'), bottom=dict(style='slacks', color='#2A2E3A', shoes='#C63C36', sole='#F4EFE6', belt='#5A3A22')), 1.12),
  'fam_dad':     ('principal', 'Dad (older, strict, glasses)', dict(top=dict(style='shirt_tie', color='#3D6FB6', tie='#1E2A44', pocket=True), bottom=dict(style='slacks', color='#3E4452', shoes='#3A2618', sole='#1E140C', belt='#2A1A10')), 1.2),
  'fam_grandpa': ('gary',    'Grandpa (grey hair, glasses, moustache, brown knit cardigan)', dict(top=dict(style='jacket', color='#7A5A3C', trim='#5E4630', inner='#F2EEE6', fabric='knit'), bottom=dict(style='slacks', color='#5B5348', shoes='#3A2618', sole='#1E140C', belt='#2A1A10')), 1.15),
  'fam_grandma': ('grandma', 'Grandma (grey buns, glasses, soft blue knit)', dict(top=dict(style='jacket', color='#9EC1E3', trim='#86AED6', inner='#FFFFFF', fabric='knit'), bottom=dict(style='slacks', color='#B9A9CC', shoes='#2A2422', sole='#1C1816')), 1.1),
}
O.SKIN.update({'fam_kid': '#F2F2F0', 'fam_sis': '#F6D5B6', 'fam_mom': '#F4D0B0', 'fam_dad': '#EDC39C', 'fam_grandpa': '#F0CDB0', 'fam_grandma': '#F3D3BA'})
O.LOOK.update({
  'fam_dad': dict(),
  'fam_mom': dict(hair_tint=[1.0, 0.62, 0.38], add=[{'from': 'teacher', 'match': 'round glasses'}]),
  'fam_grandpa': dict(drop=['Hair', 'Cap', 'Hat'], add=[{'from': 'fogg', 'match': 'mustache'}, {'from': 'teacher', 'match': 'round glasses'}]),
  'fam_grandma': dict(drop=['wispy', 'MeshPart'], add=[{'from': 'rosa', 'match': 'Spring Floral Bun'}, {'from': 'teacher', 'match': 'round glasses'}])})
WHITEN = {'fam_grandpa': ['mustache'], 'fam_grandma': ['Spring Floral Bun']}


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
        whiten(n)
        M.install(n)
        if n in ('fam_grandpa', 'fam_grandma'):
            import glob as G
            from PIL import Image
            sys.argv = ['x']
            import importlib.util as U
            sp = U.spec_from_file_location('oldf_src', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'old_faces.py'))
            src = open(sp.origin).read().split('\ngrandpa_hair_and_glasses()')[0]
            ns = {}; exec(src, ns)
            for f in G.glob(f'assets/avatars_classic/{n}/faces/*.png') + [f'assets/avatars_classic/{n}/face.png']:
                ns['old'](Image.open(f).convert('RGBA'), n == 'fam_grandpa', os.path.basename(f)[:-4] in ('angry', 'furious', 'evil')).save(f)
