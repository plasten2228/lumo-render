"""Lumo, the channel's hero (owner 2026-12-16: a cool teen, not a little kid): messy black hair, sunglasses pushed up
on the hair, teal bomber with yellow rib over a black tee with the bulb logo, dark jeans, white sneakers.
Run from kitroot/town-story-engine after our_outfits.py:  python3 /home/user/ice-king/project/lamp/brand/make_hero.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cast'))
import our_outfits as O

HERO = dict(top=dict(style='jacket', color='#1E9BB8', trim='#167C94', inner='#1B1B22', deco='bomber', letter='L', letter_color='#F2B134', fabric='fleece', sleeve_color='#EDE3CC', sleeve_fabric='leather'),
            bottom=dict(style='jeans', color='#2A3550', shoes='#FFFFFF', sole='#E9E9E9', belt='#1C1C22', cuffs=True, cargo=True, accent='#1E9BB8'))
GLASSES = dict(**{'from': 'skye', 'match': 'Glasses', 'scale': float(os.environ.get('GS', 1.12)),
                  'offset': [0, float(os.environ.get('GY', 0.30)), float(os.environ.get('GZ', -0.30))]})
O.build('lumo_hero', 'remy', 'Lumo, the channel hero', HERO, 1.08,
        look=dict(add=[GLASSES], hair_tint=[0.55, 0.55, 0.6], hair_lift=[0, float(os.environ.get('HL', 0.16)), 0.07]))

# Lumo's friend (owner 2026-12-16: the girl must be a teen too, not a little kid): long brown hair, pink bomber
GIRL = dict(top=dict(style='jacket', color='#FF5D8F', trim='#E04A7A', inner='#1B1B22', deco='bomber', fabric='puffer'),
            bottom=dict(style='jeans', color='#5B7DB1', shoes='#FFFFFF', sole='#E9E9E9', cuffs=True, accent='#FF5D8F'))
O.build('lumo_girl', 'nora', 'Lumo crew: the girl', GIRL, 1.05, look=dict())
