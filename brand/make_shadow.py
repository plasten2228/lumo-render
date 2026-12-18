"""Volt's shadow for shadow_world: Volt's shape (same body + hair) all in black, with two small white eyes.
Run from kitroot/town-story-engine after our_outfits.py."""
import os, sys
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, '..', 'cast'))
import our_outfits as O
NAME = 'shadow_volt'
K = '#0A0A0E'
O.SKIN[NAME] = K
S = dict(top=dict(style='jacket', color=K, trim=K, inner=K, fabric='fleece', strings=False),
         bottom=dict(style='jeans', color=K, shoes=K, sole=K, accent=K, fabric='fleece'))
O.build(NAME, 'kai', "Volt's shadow", S, 1.08, look=dict(hair_tint=[0.03, 0.03, 0.04]))
base = os.path.join('assets', 'avatars_classic', NAME); fd = os.path.join(base, 'faces'); os.makedirs(fd, exist_ok=True)
names = ['neutral', 'blank', 'smug', 'sus', 'grin', 'happy', 'joy', 'love', 'blushing', 'talk', 'angry', 'furious', 'evil',
         'worried', 'sad', 'teary', 'cry', 'sob', 'shock', 'terror', 'scream', 'pain', 'dizzy', 'sleep', 'stare', 'laugh', 'nervous']
for n in names:
    im = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tall = 70 if n not in ('angry', 'furious', 'evil', 'sus', 'smug') else 40
    for cx in (390, 634):
        d.ellipse([cx - 44, 470 - tall, cx + 44, 470 + tall], fill=(255, 255, 255, 255))
    im.save(os.path.join(fd, n + '.png'))
    if n == 'neutral':
        im.save(os.path.join(base, 'face.png'))
print('shadow faces')
