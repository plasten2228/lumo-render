import bpy
s = bpy.data.texts['film_lost.py'].as_string(); a = 'def which(f): T = f / FPS;'; assert a in s
exec(compile(s.replace(a, 'def which(f): T = max(f / FPS, SHOTS[0]["t"]);'), 'film_lost.py', 'exec'))
