"""Three ORIGINAL candidates for the fixed world-shorts hero (owner 2026-12-17: one hero in every video, like the
competitors do). Style idea only: one loud colour + one sign you know in a second; never a copy of another channel's hero.
Short hair only (no hair through the body). Run from kitroot/town-story-engine after our_outfits.py."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cast'))
import our_outfits as O
C = {
 'hero_volt': ('kai', 'Volt, the world-shorts hero (owner pick 2026-12-18)', dict(
     top=dict(style='jacket', color='#FF7A1A', trim='#1B1B22', inner='#1B1B22', deco='lamp', fabric='puffer', sleeve_stripes='#FFFFFF'),
     bottom=dict(style='jeans', color='#2E2E36', shoes='#FFFFFF', sole='#FF7A1A', belt='#1B1B22', cuffs=True, cargo=True, accent='#FF7A1A')),
     dict(hair_tint=[0.22, 0.18, 0.16])),
 'hero_nova': ('jax', 'Nova: lime hoodie, white L', dict(
     top=dict(style='hoodie', color='#7ED321', trim='#5FA80F', letter='L', letter_color='#FFFFFF', fabric='fleece'),
     bottom=dict(style='jeans', color='#2B2B33', shoes='#FFFFFF', sole='#7ED321', cuffs=True, accent='#7ED321')),
     dict(hair_tint=[0.35, 0.35, 0.4])),
 'hero_zed': ('remy', 'Zed: red puffer, yellow stripes', dict(
     top=dict(style='jacket', color='#E53935', trim='#B71C1C', inner='#FFFFFF', deco='bomber', fabric='puffer', sleeve_stripes='#FFD23F'),
     bottom=dict(style='jeans', color='#27406E', shoes='#FFD23F', sole='#FFFFFF', cuffs=True, accent='#E53935')),
     dict(hair_tint=[0.3, 0.22, 0.18])),
}
for name, (base, role, S, look) in C.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        continue
    O.build(name, base, role, S, 1.08, look=look)
