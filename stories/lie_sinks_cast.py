"""Story-only cast for lie_sinks (run from kitroot/town-story-engine after our_outfits.py and make_hero.py):
Kai, Leo's LITTLE brother: smaller, red plaid flannel over a white tee, denim shorts, red sneakers (reads as a kid at a glance)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cast'))
import our_outfits as O
KAI = dict(top=dict(style='jacket', color='#C8312F', trim='#8E1F1E', inner='#F2F2EE', fabric='plaid', c1='#1C1C22', c2='#F2C230'),
           bottom=dict(style='shorts', color='#4A6A9A', shoes='#E5484D', sole='#FFFFFF', accent='#FFFFFF', fabric='denim'))
O.build('ls_kai', 'kai', 'Kai, Leo\'s little brother', KAI, 0.8, look=dict())
