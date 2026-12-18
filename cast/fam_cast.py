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
  'fam_mom':     ('mom',     'Mom',                 dict(top=dict(style='jacket', color='#C2B096', trim='#A8977E', inner='#6E2A36', fabric='knit'), bottom=dict(style='slacks', color='#2A2E3A', shoes='#1C1C22', sole='#111111')), 1.12),
  'fam_dad':     ('principal', 'Dad (older, strict)', dict(top=dict(style='sweater', color='#34405A', trim='#2A3448', fabric='knit'), bottom=dict(style='slacks', color='#857860', shoes='#3A2618', sole='#1E140C', belt='#2A1A10')), 1.2),
  'fam_grandpa': ('gary',    'Grandpa',             dict(top=dict(style='suit', color='#5E5244', inner='#EDEBE4', tie='#5A2A2A', fabric='plaid', c1='#3E352B', c2='#8C7C64'), bottom=dict(style='slacks', color='#4E4A42', shoes='#2A1A10', sole='#1A100A', belt='#2A1A10')), 1.15),
  'fam_grandma': ('grandma', 'Grandma',             dict(top=dict(style='sweater', color='#7A4A58', trim='#653C48', fabric='knit'), bottom=dict(style='slacks', color='#3C3833', shoes='#2A2422', sole='#1C1816')), 1.1),
}
O.SKIN.update({'fam_kid': '#F2F2F0', 'fam_sis': '#F6D5B6', 'fam_mom': '#F4D0B0', 'fam_dad': '#EDC39C', 'fam_grandpa': '#F0CDB0', 'fam_grandma': '#F3D3BA'})
O.LOOK.update({'fam_dad': dict(hair_tint=[0.55, 0.55, 0.55]), 'fam_grandpa': dict(drop=['Hair', 'Cap', 'Hat'])})

if __name__ == '__main__':
    names = sys.argv[1:] or list(FAM)
    for n in names:
        base, role, S, h = FAM[n]
        O.build(n, base, role, S, h)
        M.install(n)
