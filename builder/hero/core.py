"""Small sculpting toolkit: distance fields, meshing, tubes, shells, detail maps."""
import numpy as np
from skimage import measure
import fast_simplification

rng = np.random.default_rng(3216)
V = lambda *a: np.array(a, float)
norm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)

def chain(p, pts, rad, zs=1., k=0.):
    """Chain of tapered capsules; zs squashes depth, k softly blends the links."""
    q = p * [1, 1, 1 / zs]; d = None
    for i in range(len(pts) - 1):
        a = np.array(pts[i], float) * [1, 1, 1 / zs]; b = np.array(pts[i + 1], float) * [1, 1, 1 / zs]
        ab = b - a; t = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1)
        e = np.linalg.norm(q - a - t[:, None] * ab, axis=1) - mix(rad[i], rad[i + 1], t)
        d = e if d is None else (smin(d, e, k) if k else np.minimum(d, e))
    return d * min(1, zs ** .5)
def ellip(p, c, r):
    q = (p - c) / r; k0 = np.linalg.norm(q, axis=1); k1 = np.linalg.norm(q / r, axis=1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def superell(p, c, r, e):
    q = np.abs((p - c) / r) + 1e-9; n = (q ** e).sum(1) ** (1 / e); return (n - 1) * np.min(r)
def box(p, c, h, r):
    q = np.abs(p - c) - (np.array(h) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r

_nd = norm(rng.normal(size=(9, 3))); _np = rng.uniform(0, 6.28, 9)
def noise(p, f=1.):
    """Cheap smooth 3D noise in about -1..1."""
    o = np.zeros(len(p))
    for i in range(9):
        o += np.sin((p @ _nd[i]) * f * (1 + .23 * i) + _np[i] + 1.3 * np.sin((p @ _nd[(i + 4) % 9]) * f * .7 + _np[(i + 2) % 9]))
    return o / 5.

def grad(f, p, e=.0015):
    g = np.stack([f(p + e * np.eye(3)[i]) - f(p - e * np.eye(3)[i]) for i in range(3)], 1); return norm(g)

def mesh(f, lo, hi, h, target, smooth_n=.0025, project=2):
    lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]; vol = np.empty(n, np.float32)
    Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij')
    for s in range(0, n[0], 24):
        xs = ax[0][s:s + 24]
        P = np.empty((len(xs), n[1], n[2], 3)); P[..., 0] = xs[:, None, None]; P[..., 1] = Y; P[..., 2] = Z
        vol[s:s + 24] = f(P.reshape(-1, 3)).reshape(len(xs), n[1], n[2])
    v, t, _, _ = measure.marching_cubes(vol, 0, spacing=(h,) * 3); v = v + lo
    if len(t) > target:
        v, t = fast_simplification.simplify(v.astype(np.float32), t.astype(np.int32), target_reduction=1 - target / len(t), agg=4)
    v = v.astype(float)
    for _ in range(project): v -= np.clip(f(v), -h, h)[:, None] * grad(f, v) * .9
    N = grad(f, v, smooth_n)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; fn = np.cross(b - a, c - a)
    if (fn * N[t].mean(1)).sum() < 0: t = t[:, ::-1]
    return v, t, N

def vnormals(v, t):
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = np.zeros_like(v)
    for i in range(3): np.add.at(n, t[:, i], fn)
    return norm(n)

def cast(f, o, d, far=.6, steps=70):
    """March inward from far away along -d and return where the surface is met."""
    o = np.atleast_2d(o).astype(float); d = norm(np.atleast_2d(d).astype(float)); o, d = np.broadcast_arrays(o, d)
    t = np.full(len(o), far)
    for _ in range(steps): t = np.maximum(t - f(o + d * t[:, None]) * .8, 0)
    return o + d * t[:, None]

def frames(P):
    T = norm(np.gradient(P, axis=0)); up = np.array([0, 1, 0.]) if abs(T[0][1]) < .9 else np.array([0, 0, 1.])
    n = norm(np.cross(T[0], up)); N = [n]
    for i in range(1, len(P)):
        n = n - T[i] * (n @ T[i]); n = n / max(np.linalg.norm(n), 1e-9); N.append(n)
    N = np.array(N); return T, N, np.cross(T, N)

def tube(P, r, sides=6, flat=1., closed=False, caps=True):
    P = np.asarray(P, float); m = len(P); r = np.broadcast_to(r, (m,)).astype(float)
    T, N, B = frames(P); a = np.arange(sides) * 2 * np.pi / sides
    v = (P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * N[:, None] + flat * np.sin(a)[None, :, None] * B[:, None])).reshape(-1, 3)
    t = []
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        for k in range(sides):
            l = (k + 1) % sides; t += [[i * sides + k, j * sides + k, j * sides + l], [i * sides + k, j * sides + l, i * sides + l]]
    if caps and not closed:
        v = np.vstack([v, P[0], P[-1]]); c0, c1 = len(v) - 2, len(v) - 1
        for k in range(sides):
            l = (k + 1) % sides; t += [[c0, k, l], [c1, (m - 1) * sides + l, (m - 1) * sides + k]]
    t = np.array(t); n = vnormals(v, t); c = v - np.repeat(P, sides, 0)[:len(v)] if not caps or closed else None
    mid = np.vstack([np.repeat(P, sides, 0), P[:1], P[-1:]])[:len(v)]
    if ((v - mid) * n).sum() < 0: t = t[:, ::-1]; n = -n
    return v, t, n

def shell(G, th):
    """Closed thin solid from a grid of points (n, m, 3)."""
    n, m, _ = G.shape; idx = np.arange(n * m).reshape(n, m); f = []
    for i in range(n - 1):
        for j in range(m - 1): a, b, c, d = idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]; f += [[a, b, c], [a, c, d]]
    f = np.array(f); g = G.reshape(-1, 3); N = vnormals(g, f); v = np.vstack([g + N * th / 2, g - N * th / 2]); o = n * m
    t = [f, f[:, ::-1] + o]; rim = [idx[0, ::-1], idx[-1, :], idx[:, 0], idx[::-1, -1]]
    for r in rim:
        q = [[[r[i], r[i + 1], r[i + 1] + o], [r[i], r[i + 1] + o, r[i] + o]] for i in range(len(r) - 1)]; t.append(np.array(q).reshape(-1, 3))
    t = np.vstack(t); return v, t, vnormals(v, t)

def merge(parts):
    v, t, n, o = [], [], [], 0
    for a, b, c in parts: v.append(a); t.append(b + o); n.append(c); o += len(a)
    return np.vstack(v), np.vstack(t), np.vstack(n)

def ball(c, r, ax=None, nu=10, nv=7):
    """Ellipsoid; ax is an optional 3x3 of row axes."""
    r = np.broadcast_to(r, 3); u = np.arange(nu) * 2 * np.pi / nu; w = np.linspace(0, np.pi, nv)
    s = np.array([[np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)] for b in w for a in u]); A = np.eye(3) if ax is None else np.array(ax)
    v = (s * r) @ A + c; n = norm((s / r) @ A); t = []
    for i in range(nv - 1):
        for j in range(nu):
            k = (j + 1) % nu; t += [[i * nu + j, (i + 1) * nu + j, (i + 1) * nu + k], [i * nu + j, (i + 1) * nu + k, i * nu + k]]
    t = np.array(t); a = v[t]; ar = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); t = t[ar > 1e-12]
    a = v[t]; fn = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    if (fn * n[t].mean(1)).sum() < 0: t = t[:, ::-1]
    return v, t, n

def stitches(P, N, step=.0125, L=.0042, r=.0011, lift=.0008):
    """Real thread stitches along a path on a surface."""
    P = np.asarray(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; out = []
    for x in np.arange(step / 2, s[-1], step):
        c = np.array([np.interp(x, s, P[:, i]) for i in range(3)]); e = np.array([np.interp(min(x + .002, s[-1]), s, P[:, i]) for i in range(3)])
        n = norm(np.array([np.interp(x, s, N[:, i]) for i in range(3)])); d = e - c
        if np.linalg.norm(d) < 1e-6: continue
        d = norm(d - n * (d @ n)); out.append(ball(c + n * lift, (L, r, r), [d, np.cross(n, d), n], 6, 4))
    return out

# ---------- repeating detail maps ----------
def tile_noise(n, f, seed):
    r = np.random.default_rng(seed); F = np.fft.fft2(r.normal(size=(n, n))); k = np.fft.fftfreq(n) * n; K = np.hypot(*np.meshgrid(k, k))
    o = np.real(np.fft.ifft2(F * np.exp(-((K - f) / (f * .45)) ** 2))); return o / o.std()
def to_normal(h, s):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    n = norm(np.dstack([-dx, dy, np.ones_like(h)])); return ((n * .5 + .5) * 255 + .5).astype(np.uint8)
def detail(kind, n=512):
    y, x = np.mgrid[0:n, 0:n] / n; tau = 2 * np.pi
    if kind == 'skin':
        c = tile_noise(n, 46, 1); h = -np.clip(c - .5, 0, 3) * .5 + tile_noise(n, 22, 2) * .16 + tile_noise(n, 100, 3) * .07; return to_normal(h, .85)
    if kind == 'cotton':
        a, b = np.sin(tau * 56 * x), np.sin(tau * 56 * y); h = np.where(np.sin(tau * 28 * x) * np.sin(tau * 28 * y) > 0, np.abs(a), np.abs(b)) + .18 * tile_noise(n, 30, 4); return to_normal(h, .75)
    if kind == 'denim':
        h = np.abs(np.sin(tau * 26 * (x + y))) + .35 * np.abs(np.sin(tau * 78 * x)) + .28 * tile_noise(n, 60, 5); return to_normal(h, .8)
    if kind == 'leather':
        P = np.random.default_rng(7).uniform(0, 1, (420, 2)); from scipy.spatial import cKDTree
        T = cKDTree(np.vstack([P + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)])); d, _ = T.query(np.stack([x, y], -1).reshape(-1, 2), k=2)
        e = (d[:, 1] - d[:, 0]).reshape(n, n); h = np.clip(e / .016, 0, 1) ** .6 * 1.6 + .12 * tile_noise(n, 70, 6); return to_normal(h, .9)
    if kind == 'suede':
        h = tile_noise(n, 90, 8) * .5 + tile_noise(n, 34, 9) * .5; return to_normal(h, .5)
