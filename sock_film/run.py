import bpy
for n in ("film_sock.py", "shots_sock.py"): t = bpy.data.texts[n]; t.clear(); t.write(open("/tmp/code/" + n).read())
exec(compile(bpy.data.texts["film_sock.py"].as_string(), "film_sock.py", "exec"))
