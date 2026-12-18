"""fam_studio: a dark food-meme studio for Blox Toons (owner 2026-12-18, the food-meme format: one character close
to the lens, big real-looking food, dramatic soft light on a charcoal backdrop).

A seamless charcoal cyclorama (no corner line), a round-edged white tasting counter in front of the character
(surface "table": top 3.0), a dark slate tray on it, a key light from the front-left, a warm rim light behind
and a soft pool of light on the backdrop behind the head. Stand the eater at about (0, -2.4) facing the camera.
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, plane

import importlib.util
import os

_spec = importlib.util.spec_from_file_location("setlib_fam_home_helpers_studio", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fam_home.py"))
_fh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fh)
soft = _fh.soft


def build(rng, lk):
    char = mat("fs_char", "#26272b", 0.85)
    plane("fs_floor", -60, -60, 60, 60, 0.0, char)
    # seamless cyclorama: floor curving up into the back wall
    B = Batch("fs_cyc")
    R, Y0 = 6.0, -9.0
    steps = 10
    for i in range(steps):
        a0, a1 = math.pi / 2 * i / steps, math.pi / 2 * (i + 1) / steps
        y_a, z_a = Y0 + R - R * math.sin(a0), R - R * math.cos(a0)
        y_b, z_b = Y0 + R - R * math.sin(a1), R - R * math.cos(a1)
        B.box((0, (y_a + y_b) / 2, (z_a + z_b) / 2), (80, abs(y_a - y_b) + 0.25, abs(z_a - z_b) + 0.25), char)
    B.box((0, Y0 - 0.2, R + 20), (80, 0.4, 40), char)
    B.build()
    # tasting counter + tray
    soft("fs_counter", (0, 0.2, 1.5), (9.0, 2.8, 3.0), mat("fs_counterm", "#eceae6", 0.35), bevel=0.25, subdiv=2)
    soft("fs_tray", (0, 0.2, 3.06), (4.8, 2.0, 0.12), mat("fs_traym", "#1c1d21", 0.2), bevel=0.05, subdiv=2)
    # lights: soft key (front-left, high), fill (front-right), warm rim (behind), a pool on the backdrop
    K.area_light((-7.0, 9.0, 9.0), (5.0, 5.0), 900.0, "#fff4e6", shadow=True,
                 rot=(math.radians(-50), 0, math.radians(25)))
    K.area_light((8.0, 8.0, 5.0), (6.0, 6.0), 260.0, "#e6eeff", shadow=False,
                 rot=(math.radians(-70), 0, math.radians(-35)))
    K.area_light((0, -5.5, 9.0), (6.0, 2.0), 500.0, "#ffd6a0", shadow=False,
                 rot=(math.radians(40), 0, 0))
    S.point((0, -6.8, 5.0), "#ffe7c4", 260.0, 2.5)
