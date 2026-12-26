# One Candle final frames on a CPU runner: blender -b film.blend -P cpu_render.py -- START END OUTDIR SPP
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]; f0, f1, out, spp = int(a[0]), int(a[1]), a[2], int(a[3])
s = bpy.context.scene; c = s.cycles
s.render.engine = 'CYCLES'; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
STOP_AT = float(a[4]) if len(a) > 4 else 1e18
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
s.render.resolution_x = 1080; s.render.resolution_y = 1920; s.render.resolution_percentage = 100
s.render.use_motion_blur = True; s.render.motion_blur_shutter = 0.35; s.render.use_persistent_data = True
s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 93
os.makedirs(out, exist_ok=True)
for f in range(f0, f1 + 1):
    p = os.path.join(out, "f%05d.jpg" % f)
    if os.path.exists(p): continue
    if time.time() > STOP_AT: print("STOP", f, flush=True); break
    t = time.time(); s.frame_set(f); s.render.filepath = p
    bpy.ops.render.render(write_still=True); print("FRAME", f, round(time.time() - t, 1), flush=True)
