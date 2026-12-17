"""ice_world: a village where winter never ends (saved set; metadata in ice_world.json; Lumo 2026-12-17).

Deep snow, a trodden path, small log cabins with snow roofs and warm windows close behind the actors (-y),
a frozen lake on screen-right, snowy pines all around. No Christmas things (that is north_pole)."""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane


def build(rng, lk):
    snow = _noise_mat("iw_snow", "#e3ecfa", "#ffffff", scale=10.0, rough=0.55, bump=0.3, detail=5)
    plane("iw_snow", -900, -900, 900, 900, 0.0, snow)
    path = _noise_mat("iw_path", "#b9c7dd", "#d3deee", scale=30.0, rough=0.7, bump=0.15)
    ice = mat("iw_ice", "#a9d8f5", 0.06)
    wood, dark = mat("iw_wood", "#6b4226", 0.7), mat("iw_wood_dark", "#4a2c18", 0.8)
    snowcap = mat("iw_snowcap", "#f7fbff", 0.5)
    glow = emit_mat("iw_window", "#ffb347", 2.8)
    G = Batch("iw_ground")
    G.box((0, 0.5, 0.04), (90.0, 8.0, 0.08), path)
    G.box((0, -12.0, 0.04), (7.0, 22.0, 0.08), path)
    G.box((34.0, 8.0, 0.05), (26.0, 18.0, 0.1), ice)                     # frozen lake, screen-right
    G.build()
    B = Batch("iw_cabins")
    cabins = [(-16.0, -14.0, 0), (0.0, -20.0, 0), (16.0, -15.0, 0), (-32.0, -24.0, 0), (32.0, -26.0, 0),
              (-48.0, -12.0, 0), (48.0, -14.0, 0), (-12.0, -36.0, 0), (14.0, -40.0, 0)]
    for (x, y, _) in cabins:
        w, d, h = rng.uniform(9, 12), rng.uniform(8, 10), rng.uniform(6, 7.5)
        B.box((x, y, h / 2), (w, d, h), wood)
        for k in range(4):                                                # log lines
            B.box((x, y + d / 2 + 0.03, 1.0 + k * 1.4), (w, 0.08, 0.14), dark)
        for side in (-1, 1):
            r = S.box("iw_roof", (x + side * w / 4, y, h + 1.4), (w / 2 + 1.4, d + 1.4, 0.6), snowcap, bevel=0)
            r.rotation_euler[1] = side * math.radians(-28)
        B.box((x, y + d / 2 + 0.06, 2.0), (2.0, 0.1, 3.6), dark)          # door
        for s in (-1, 1):
            B.box((x + s * w * 0.3, y + d / 2 + 0.06, 3.6), (1.8, 0.1, 1.6), glow)
        B.box((x + w * 0.3, y - d * 0.2, h + 2.6), (1.0, 1.0, 3.0), mat("iw_chimney", "#6b7280", 0.8))
    B.build()
    for i in range(80):                                                   # snowy pines, clear of the camera lane
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(30, 150)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y > 0 and abs(x) < 26 + 0.3 * y:
            continue
        if 18 < x < 50 and -4 < y < 20:
            continue
        K.place("2620742046", (x, y, 0.0), yaw=rng.uniform(0, 360), scale=rng.uniform(0.35, 0.65), shadows=r < 70, occ=r < 80)
