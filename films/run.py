import bpy, glob, os
ctl = bpy.data.texts.get("ctl.py")
for p in glob.glob("/tmp/code/*"):
    n = os.path.basename(p)
    if n.startswith("ctl"): continue      # each world file carries its own
    t = bpy.data.texts.get(n) or bpy.data.texts.new(n); t.clear(); t.write(open(p).read())
exec(compile(bpy.data.texts["stage.py"].as_string(), "stage.py", "exec"))
