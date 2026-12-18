"""Blox Toons family (owner 2026-12-18: like the competitors' family-skit cast: plain everyday clothes, light skin,
meme faces). Our own from-scratch body meshes (lumo_body.py), our outfits, meme_faces.py expressions.
Run from kitroot/town-story-engine:  python3 /home/user/lumo-render/cast/fam_cast.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import our_outfits as O
import meme_faces as M

FAM = {   # name: (base for hair/hats, role, outfit, height)
  'fam_kid':     ('jax',     'the cheeky kid (me)', dict(top=dict(style='jacket', color='#1C1C22', trim='#1C1C22', inner='#F4F4F2', fabric='fleece'), bottom=dict(style='jeans', color='#3A5F9A', shoes='#F4F4F4', sole='#1C1C22', accent='#D93025')), None),
  'fam_sis':     ('mia',     'big sister',          dict(top=dict(style='tee', color='#4FA3E0', trim='#3A8BC8', sleeves='short'), bottom=dict(style='jeans', color='#2F3A5A', shoes='#FFFFFF', sole='#E0E0E0')), 1.05),
  'fam_mom':     ('mom',     'Mom',                 dict(top=dict(style='jacket', color='#3E6FA8', trim='#33598A', inner='#F2EDE4', fabric='denim'), bottom=dict(style='slacks', color='#8A2E3A', shoes='#1C1C22', sole='#111111')), 1.12),
  'fam_dad':     ('dad',     'Dad',                 dict(top=dict(style='tee', color='#5A6E3A', trim='#4A5C30', sleeves='short'), bottom=dict(style='jeans', color='#2E3A4E', shoes='#5A3A22', sole='#2A1A10', belt='#2A1A10')), 1.18),
  'fam_grandpa': ('gary',    'Grandpa',             dict(top=dict(style='suit', color='#6E5A44', inner='#F2F2EE', tie='#7A2E2E', fabric='plaid', c1='#4A3A2A', c2='#A08A6A'), bottom=dict(style='slacks', color='#6A6456', shoes='#2A1A10', sole='#1A100A', belt='#2A1A10', fabric='plaid')), 1.15),
  'fam_grandma': ('grandma', 'Grandma',             dict(top=dict(style='sweater', color='#7FC8C0', trim='#66B0A8', fabric='knit'), bottom=dict(style='slacks', color='#D8B4C8', shoes='#F2E6EA', sole='#C8B8C0', fabric='plaid', c1='#B898AC', c2='#F2E6EA')), 1.1),
}
O.SKIN.update({'fam_kid': '#F2CBA6', 'fam_sis': '#F6D5B6', 'fam_mom': '#F4D0B0', 'fam_dad': '#EDC39C', 'fam_grandpa': '#F0CDB0', 'fam_grandma': '#F3D3BA'})
O.LOOK.update({'fam_grandpa': dict(drop=['Hair', 'Cap', 'Hat'])})

if __name__ == '__main__':
    names = sys.argv[1:] or list(FAM)
    for n in names:
        base, role, S, h = FAM[n]
        O.build(n, base, role, S, h)
        M.install(n)
