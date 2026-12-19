"""Owner 12-19 (sent the family_v1 picture): "you had made them like this; change only the dad's look and make
the expressions mature". So: the v1 family (plain clothes, v1 meme faces, Roblox-standard bodies) for everyone,
and the current dad (leather jacket, gear) with the same mature v1 faces.
Run from kitroot/town-story-engine:  python3 /home/user/lumo-render/cast/fam_v1.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import our_outfits as O
import line_faces as M          # owner 12-19: Hawks-like thin line faces (the meme faces were not liked)

FAM = {
  'fam_kid':     ('jax',     'the cheeky kid (me)', dict(top=dict(style='jacket', color='#1C1C22', trim='#1C1C22', inner='#F4F4F2', fabric='fleece'), bottom=dict(style='jeans', color='#3A5F9A', shoes='#F4F4F4', sole='#1C1C22', accent='#D93025')), None),
  'fam_sis':     ('mia',     'big sister',          dict(top=dict(style='tee', color='#4FA3E0', trim='#3A8BC8', sleeves='short'), bottom=dict(style='jeans', color='#2F3A5A', shoes='#FFFFFF', sole='#E0E0E0')), 1.05),
  'fam_mom':     ('mom',     'Mom',                 dict(top=dict(style='jacket', color='#3E6FA8', trim='#33598A', inner='#F2EDE4', fabric='denim'), bottom=dict(style='slacks', color='#8A2E3A', shoes='#1C1C22', sole='#111111')), 1.12),
  'fam_grandpa': ('gary',    'Grandpa',             dict(top=dict(style='suit', color='#6E5A44', inner='#F2F2EE', tie='#7A2E2E', fabric='plaid', c1='#4A3A2A', c2='#A08A6A'), bottom=dict(style='slacks', color='#6A6456', shoes='#2A1A10', sole='#1A100A', belt='#2A1A10', fabric='plaid')), 1.15),
  'fam_grandma': ('grandma', 'Grandma',             dict(top=dict(style='sweater', color='#7FC8C0', trim='#66B0A8', fabric='knit'), bottom=dict(style='slacks', color='#D8B4C8', shoes='#F2E6EA', sole='#C8B8C0', fabric='plaid', c1='#B898AC', c2='#F2E6EA')), 1.1),
}
SKIN = {'fam_kid': '#F2CBA6', 'fam_sis': '#F6D5B6', 'fam_mom': '#F4D0B0', 'fam_grandpa': '#F0CDB0', 'fam_grandma': '#F3D3BA'}

if __name__ == '__main__':
    names = sys.argv[1:] or list(FAM) + ['fam_dad']
    for n in names:
        if n == 'fam_dad':            # the new dad: build as fam_cast does, then gear, then mature v1 faces
            import subprocess
            here = os.path.dirname(os.path.abspath(__file__))
            subprocess.run([sys.executable, os.path.join(here, 'fam_cast.py'), 'fam_dad'], check=True)
            subprocess.run([sys.executable, os.path.join(here, 'gear.py'), 'fam_dad'], check=True)
            import shutil; shutil.rmtree(os.path.join('assets', 'avatars_classic', n, 'faces'), ignore_errors=True)
            M.install(n)
            continue
        O.SKIN[n] = SKIN[n]
        if n == 'fam_grandpa':
            O.LOOK['fam_grandpa'] = dict(drop=['Hair', 'Cap', 'Hat'])
        base, role, S, h = FAM[n]
        O.build(n, base, role, S, h)
        import json                   # drop gear left by the later looks (only the dad changes)
        j = os.path.join('assets', 'avatars_classic', n, 'avatar.json'); a = json.load(open(j))
        a['accessories'] = [x for x in a.get('accessories', []) if not str(x.get('id', x.get('name', ''))).startswith('gear_') and not str(x.get('name', '')).startswith('gear_')]
        json.dump(a, open(j, 'w'))
        import subprocess              # owner 12-19: "same people, change only the clothes" -> the new 3D clothes
        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gear.py'), n], check=True)
        import shutil; shutil.rmtree(os.path.join('assets', 'avatars_classic', n, 'faces'), ignore_errors=True)
        M.install(n)
