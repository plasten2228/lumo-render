import bpy
for n in ("film_c.py", "shots_c.py"): t = bpy.data.texts.get(n) or bpy.data.texts.new(n); t.clear(); t.write(open("/tmp/code/" + n).read())
exec(compile(bpy.data.texts["film_c.py"].as_string(), "film_c.py", "exec"))
