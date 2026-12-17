"""Lumo body, modelled from scratch (owner 2026-12-16: "design the characters in Blender from zero").

Builds every part as our own mesh instead of the kit's boxes:
  - head: a soft classic head (superellipsoid: round sides, gently flat top), dense and smooth-shaded, wider than tall
  - torso / arms / legs: rounded boxes with real bevels and smooth normals, own UV atlas
The parts keep the R6 sizes and joints, so the engine's animation, rig and painter (our_outfits.paint) work unchanged:
paint() rasterises each triangle through its UVs and positions, so a new UV layout just works.
Use: replace_parts(av) on a loaded avatar.json dict before painting."""
import numpy as np

HEAD = dict(a=0.64, b=0.60, c=0.60, nh=2.6, nv=5.0)     # half sizes (x wide, y tall, z deep) + superellipse exponents
BEVEL = dict(Torso=0.13, Arm=0.11, Leg=0.11)
FACE_K = 1 / 1.2                                         # face decal scale (the kit's head: u = 0.5 - x / 1.2)


def _sp(t, e):                                           # signed power
    return np.sign(t) * np.abs(t) ** e


def _tri(grid_idx):
    """quads (r x c index grid) -> triangles"""
    a, b = grid_idx[:-1, :-1].ravel(), grid_idx[:-1, 1:].ravel()
    c, d = grid_idx[1:, :-1].ravel(), grid_idx[1:, 1:].ravel()
    return np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)])


def _vertex_normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)


def head(seg=72, rings=40):
    a, b, c, nh, nv = HEAD['a'], HEAD['b'], HEAD['c'], HEAD['nh'], HEAD['nv']
    eta = np.linspace(-np.pi / 2, np.pi / 2, rings)                  # latitude
    om = np.linspace(-np.pi, np.pi, seg + 1)[:-1]                    # longitude
    E, O = np.meshgrid(eta, om, indexing='ij')
    ce, se = _sp(np.cos(E), 2 / nv), _sp(np.sin(E), 2 / nv)
    x = a * ce * _sp(np.cos(O), 2 / nh)
    z = c * ce * _sp(np.sin(O), 2 / nh)
    y = b * se
    V = np.stack([x, y, z], -1).reshape(-1, 3)
    idx = np.arange(rings * seg).reshape(rings, seg)
    idx = np.concatenate([idx, idx[:, :1]], 1)                       # wrap longitude
    F = _tri(idx)
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    N = _vertex_normals(V, F)
    if np.mean(np.sum(N * V, 1)) < 0:                                # outward
        F = F[:, [0, 2, 1]]; N = -N
    u = 0.5 - V[:, 0] * FACE_K
    v = 0.5 - V[:, 1] * FACE_K
    back = V[:, 2] > -0.05                                           # front of the head is -z: keep the decal there
    sx = np.where(V[:, 0] >= 0, 1.0, -1.0); sy = np.where(V[:, 1] >= 0, 1.0, -1.0)
    u = np.where(back, u - sx * 3.0, u); v = np.where(back, v - sy * 3.0, v)
    return V, F, np.stack([u, v], 1), N


def rounded_box(h, r, res=14):
    """rounded box with half sizes h (x, y, z) and edge radius r; points clustered at the edges for smooth bevels"""
    h = np.asarray(h, float)
    s = np.sin(np.linspace(-np.pi / 2, np.pi / 2, res))              # -1..1, dense near the ends
    faces = []                                                       # (axis, sign, u-axis, v-axis)
    for ax, sg, ua, va in ((2, -1, 0, 1), (2, 1, 0, 1), (0, -1, 2, 1), (0, 1, 2, 1), (1, 1, 0, 2), (1, -1, 0, 2)):
        U, W = np.meshgrid(s, s, indexing='ij')
        P = np.zeros(U.shape + (3,))
        P[..., ax] = sg * h[ax]; P[..., ua] = U * h[ua]; P[..., va] = W * h[va]
        inner = np.clip(P, -(h - r), h - r)
        d = P - inner
        n = d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9)
        faces.append((ax, sg, ua, va, inner + r * n, U, W))
    return faces


def _box_part(h, r, rect_of):
    Vs, Fs, Us, off = [], [], [], 0
    for fi, (ax, sg, ua, va, P, U, W) in enumerate(rounded_box(h, r)):
        x0, y0, x1, y1 = rect_of(fi)
        uu = x0 + (U + 1) / 2 * (x1 - x0); vv = y1 - (W + 1) / 2 * (y1 - y0)
        idx = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2]) + off
        F = _tri(idx)
        v0 = P.reshape(-1, 3)
        nrm = np.cross(v0[F[0, 1] - off] - v0[F[0, 0] - off], v0[F[0, 2] - off] - v0[F[0, 0] - off])
        out = np.zeros(3); out[ax] = sg
        if np.dot(nrm, out) < 0:
            F = F[:, [0, 2, 1]]
        Vs.append(v0); Fs.append(F); Us.append(np.stack([uu.ravel(), vv.ravel()], 1)); off += v0.shape[0]
    V = np.concatenate(Vs); F = np.concatenate(Fs); T = np.concatenate(Us)
    N = _vertex_normals(V, F)                                        # seams split per face: flat centres, round edges
    inner = np.clip(V, -(np.asarray(h) - r), np.asarray(h) - r); d = V - inner
    dn = np.linalg.norm(d, axis=1, keepdims=True)
    N = np.where(dn > 1e-6, d / np.maximum(dn, 1e-9), N)            # exact rounded-box normals (no seams)
    return V, F, T, N


# UV atlas (0..1): 6 parts x 6 faces; torso gets the big cells, limbs smaller ones, 2 px padding
def _atlas():
    rects = {}
    pad = 0.004
    # torso: front/back big (0.22 wide x 0.44 tall), sides/top/bottom smaller
    tor = [(0.00, 0.00, 0.22, 0.44), (0.22, 0.00, 0.44, 0.44), (0.44, 0.00, 0.55, 0.44), (0.55, 0.00, 0.66, 0.44),
           (0.66, 0.00, 0.88, 0.11), (0.66, 0.11, 0.88, 0.22)]
    rects['Torso'] = tor
    limbs = ['Left Arm', 'Right Arm', 'Left Leg', 'Right Leg']
    for k, nm in enumerate(limbs):
        y0 = 0.46 + (k // 2) * 0.27; x0 = (k % 2) * 0.5
        w = 0.083
        rects[nm] = [(x0 + i * w, y0, x0 + (i + 1) * w, y0 + 0.26) if i < 4 else
                     (x0 + 4 * w, y0 + (i - 4) * 0.13, x0 + 5 * w, y0 + (i - 3) * 0.13) for i in range(6)]
    return {k: [(a + pad, b + pad, c - pad, d - pad) for (a, b, c, d) in v] for k, v in rects.items()}


def replace_parts(av):
    """swap the avatar's part meshes for ours (in place); joints/centres stay R6"""
    rects = _atlas()
    for pname, p in av['parts'].items():
        if pname == 'Head':
            V, F, T, N = head()
        else:
            h = (1.0, 1.0, 0.5) if pname == 'Torso' else (0.5, 1.0, 0.5)
            r = BEVEL['Torso'] if pname == 'Torso' else BEVEL['Arm' if 'Arm' in pname else 'Leg']
            V, F, T, N = _box_part(h, r, lambda fi, pn=pname: rects[pn][fi])
        p['verts'] = np.round(V, 5).tolist(); p['faces'] = F.astype(int).tolist()
        p['uvs'] = np.round(T, 5).tolist(); p['normals'] = np.round(N, 5).tolist()
    av['body'] = 'lumo_v1'
    return av


def fit_hair(av, out=1.05, back_z=0.60, side_x=0.92):
    """Owner 2026-12-17: "the girl's hair looks eaten and some goes into her clothes".
    1) push every head-accessory vertex that sits inside (or just on) our round head out past its surface, so the
       head's corners never poke through the hair (the "eaten" bald patches);
    2) hair hanging below the head is eased behind the back and kept off the arms, so it never cuts into the jacket.
    Accessory verts are head-local (head centre at 0; the torso spans y -2.5..-0.5, x +-1, z +-0.5; face is -z)."""
    a, b, c, nh, nv = HEAD['a'], HEAD['b'], HEAD['c'], HEAD['nh'], HEAD['nv']
    for acc in av.get('accessories', []):
        if acc.get('part', 'Head') != 'Head':
            continue
        V = np.array(acc['verts'], float)
        F = ((np.abs(V[:, 0]) / a) ** nh + (np.abs(V[:, 2]) / c) ** nh) ** (nv / nh) + (np.abs(V[:, 1]) / b) ** nv
        tgt = out ** nv
        s = np.where(F < tgt, (tgt / np.maximum(F, 1e-6)) ** (1 / nv), 1.0)
        V = V * s[:, None]
        w = np.clip((-0.35 - V[:, 1]) / 0.45, 0, 1)                 # 0 at the jaw -> 1 at the shoulders and below
        V[:, 2] = V[:, 2] + w * np.maximum(0, back_z - V[:, 2])
        V[:, 0] = V[:, 0] + w * (np.clip(V[:, 0], -side_x, side_x) - V[:, 0])
        acc['verts'] = V.round(5).tolist()
    return av
