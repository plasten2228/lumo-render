"""GitHub Actions: render one group of The Lamp's segments (town-story-engine), encode each segment to a near-lossless
mp4 + bake.json in OUT. usage: python gh_render_group.py TSE_DIR GROUP NGROUPS OUT JOBS
Groups are balanced by frame count, so every runner gets about the same work."""
import importlib.util, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
T, G, NG, OUT, JOBS = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
clip = os.path.join(T, 'bounce', 'clips', os.environ.get('CLIP', 'the_lamp'))
spec = importlib.util.spec_from_file_location('story', os.path.join(clip, 'story.py'))
story = importlib.util.module_from_spec(spec); spec.loader.exec_module(story)
fr = [(i, story.frames_of(t0, t1)[1] - story.frames_of(t0, t1)[0]) for i, (n, t0, t1, s, f) in enumerate(story.SEGMENTS)]
ONLY = [int(x) for x in os.environ.get('ONLY', '').replace(' ', '').split(',') if x]   # re-render just these segments
if ONLY: fr = [x for x in fr if x[0] in ONLY]
bins, load = [[] for _ in range(NG)], [0] * NG
for i, f in sorted(fr, key=lambda x: -x[1]):
    k = load.index(min(load)); bins[k].append(i); load[k] += f
mine = sorted(bins[G]); print('group', G, 'segments', mine, 'frames', load[G], flush=True)
os.makedirs(OUT, exist_ok=True); t0 = time.time()
RES = os.environ.get('RES', '1080x1920'); SPP = os.environ.get('SPP', '32')

def seg(i):
    out = os.path.join(clip, 'segs', str(i))
    cmd = [sys.executable, os.path.join(T, 'bounce', 'run.py'), os.path.join(clip, 'story.py'), '--fps', str(story.FPS),
           '--res', RES, '--samples', SPP, '--sheet-only', '--out', out]
    if RES == '1080x1920':
        cmd += ['--quality', 'final']
    r = subprocess.run(cmd, env=dict(os.environ, SEG=str(i)), capture_output=True, text=True, cwd=T)
    ok = 'done ->' in r.stdout
    print('seg', i, 'ok' if ok else 'FAILED', '%.0fs' % (time.time() - t0), flush=True)
    if not ok:
        print(r.stdout[-3000:], r.stderr[-3000:], flush=True); return False
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(story.FPS), '-pattern_type', 'glob', '-i',
                    os.path.join(out, 'frames', '*.png'), '-c:v', 'libx264', '-crf', '10', '-preset', 'slow',
                    '-pix_fmt', 'yuv444p', os.path.join(OUT, '%d.mp4' % i)], check=True)
    shutil.copy(os.path.join(out, 'bake.json'), os.path.join(OUT, '%d.bake.json' % i))
    shutil.rmtree(os.path.join(out, 'frames'), ignore_errors=True)
    return True

with ThreadPoolExecutor(JOBS) as ex:
    res = list(ex.map(seg, mine))
print('ALL OK' if all(res) else 'SOME FAILED', '%.0fs' % (time.time() - t0))
sys.exit(0 if all(res) else 1)
