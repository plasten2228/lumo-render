import bpy
for n in ("film_sock.py", "shots_sock.py", "pull.json"): t = bpy.data.texts.get(n) or bpy.data.texts.new(n); t.clear(); t.write(open("/tmp/code/" + n).read())
exec(compile(bpy.data.texts["film_sock.py"].as_string(), "film_sock.py", "exec"))
