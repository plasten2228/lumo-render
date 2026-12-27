import bpy, glob, os, sys
for p in glob.glob(os.environ["CODE"] + "/*"):
    n = os.path.basename(p)
    if n.startswith("ctl"): continue
    t = bpy.data.texts.get(n) or bpy.data.texts.new(n); t.clear(); t.write(open(p, encoding="utf-8").read())
src = bpy.data.texts["stage.py"].as_string()
if os.environ.get("GPU"):
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = os.environ["GPU"]; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; print("DEVS", [(d.name, d.type) for d in pr.devices], flush=True)
    src = src.replace('c.device = "CPU"', 'c.device = "GPU"')
exec(compile(src, "stage.py", "exec"))
