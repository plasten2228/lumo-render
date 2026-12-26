import bpy, glob, os
for p in glob.glob("/tmp/code/*"): n = os.path.basename(p); t = bpy.data.texts.get(n) or bpy.data.texts.new(n); t.clear(); t.write(open(p).read())
exec(compile(bpy.data.texts["film_chain.py"].as_string(), "film_chain.py", "exec"))
