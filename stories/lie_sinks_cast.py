"""Story-only cast for lie_sinks (run from kitroot/town-story-engine after our_outfits.py and make_hero.py):
Kai, Leo's LITTLE brother: smaller, red-white striped tee, navy shorts, red sneakers (reads as a kid at a glance)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cast'))
import our_outfits as O
KAI = dict(top=dict(style='stripes', color='#E5484D', trim='#FFFFFF', sleeves='short'),
           bottom=dict(style='shorts', color='#22315A', shoes='#E5484D', sole='#FFFFFF', accent='#FFFFFF'))
O.build('ls_kai', 'kai', 'Kai, Leo\'s little brother', KAI, 0.8, look=dict())
