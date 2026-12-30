"""Bind, light-bake, animate and write mefo-3216.glb."""
import sys, json, struct, io, time
from sculpt import *
from PIL import Image
from scipy.spatial.transform import Rotation as Ro
import trimesh

Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1.; OUT = sys.argv[2] if len(sys.argv) > 2 else '../web/mefo-3216.glb'; t0 = time.time()
LITE = Q < .4; parts = build(Q, LITE)

# ---------- skin weights ----------
def weights(kind, v, p):
    W = np.zeros((len(v), len(BONES))); x, y, z = v.T; q = abx(v); left = x >= 0
    def put(b, w, side_=False):
        if side_: W[:, BI[b + 'L']] += w * left; W[:, BI[b + 'R']] += w * ~left
        else: W[:, BI[b]] += w
    def shirt():
        al, k = arm_local(v); ax = np.linalg.norm(k - al[:, None] * AD, axis=1); a = ss(-.03, .065, al) * ss(.112, .080, ax) * (q[:, 0] > .1); a = np.maximum(a, ss(.10, .14, al) * (ax < .1) * (q[:, 0] > .17)); f = ss(.170, .240, al)
        put('arm', a * (1 - f), True); put('fore', a * f, True); r = 1 - a; sh = ss(.07, .17, q[:, 0]) * ss(.99, 1.05, y) * .5 * r; put('shoulder', sh, True); r = r - sh
        h = ss(.80, .71, y); c = ss(.80, .93, y); put('hips', r * h); put('chest', r * c); put('spine', r * np.clip(1 - h - c, 0, 1))
    def jeans():
        l = ss(-.022, .022, x); th = ss(.668, .575, y); sn = ss(.400, .325, y)
        for s, w in (('L', l), ('R', 1 - l)): put('thigh' + s, th * w * (1 - sn)); put('shin' + s, th * w * sn)
        put('hips', 1 - th)
    if kind in ('headhard',): put('head', 1.)
    elif kind == 'hips': put('hips', 1.)
    elif kind == 'pull': put('zipPull', 1.)
    elif kind == 'collar': put('chest', 1.)
    elif kind == 'head':
        r = np.hypot(x, z); h = np.maximum(ss(1.15, 1.215, y), ss(.078, .105, r) * (y > 1.15)); n = (1 - h) * ss(1.085, 1.135, y)
        lb = ss(.232, .30, q[:, 0]) * ss(1.574, 1.592, y) * .9; put('lobe', h * lb, True); put('head', h * (1 - lb)); put('neck', n); put('chest', 1 - h - n)
    elif kind == 'hair': t = p['tip'] ** 2 * .55; put('hairTip', t); put('head', 1 - t)
    elif kind == 'hand':
        l = (q - WR) @ AD; P, R = HP[3]; dt = chain(q, P, R); do = np.min([chain(q, a[1:], b[1:]) for a, b in HP[:3]], axis=0); th = ss(.010, -.004, dt) * ss(.018, .044, l) * (dt < do); fo = ss(.004, -.03, l) * (1 - th)
        f = ss(.066, .092, l) * (1 - th); b = ss(.104, .128, l); put('thumb', th, True); put('fore', fo, True); put('fing', f * (1 - b), True); put('fingB', f * b, True); put('hand', np.clip(1 - th - fo - f, 0, 1), True)
    elif kind in ('shirt', 'shirtsoft'): shirt()
    elif kind == 'fringe':
        shirt(); t = p['tip'] * .85; W *= (1 - t)[:, None]; W[:, BI['fringeF']] += t * (z > 0); W[:, BI['fringeB']] += t * (z <= 0)
    elif kind == 'jeans': jeans()
    elif kind == 'near':
        shirt(); A = W.copy(); W[:] = 0; jeans(); lo = y < .695; W[~lo] = A[~lo]
    elif kind == 'boot':
        b = f_boot(v); sh = ss(.105, .165, y); to = ss(.062, .108, b[:, 2]) * (1 - sh); put('shin', sh, True); put('toe', to, True); put('foot', 1 - sh - to, True)
    W = np.maximum(W, 0); o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9); o[w == 0] = 0; return o.astype(np.uint8), w.astype(np.float32)

# ---------- baked contact shading ----------
print('bake', round(time.time() - t0)); occ = [p for p in parts if p['mat'] != 'cornea']; parts = occ
MV, MT, _ = merge([(p['v'], p['t'], p['n']) for p in occ]); scene = trimesh.Trimesh(MV, MT, process=False); rt = trimesh.ray.ray_pyembree.RayMeshIntersector(scene)
r = np.random.default_rng(1); u = (np.arange(40) + .5) / 40; ph = np.arange(40) * 2.39996; Hs = np.column_stack([np.sqrt(u) * np.cos(ph), np.sqrt(u) * np.sin(ph), np.sqrt(1 - u)])
for p in parts:
    v, n = p['v'], p['n']; a = np.where(np.abs(n[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]); t1 = norm(np.cross(n, a)); t2 = np.cross(n, t1); ao = np.zeros(len(v))
    for h in Hs:
        d = h[0] * t1 + h[1] * t2 + h[2] * n; o = v + n * .0022; tri = rt.intersects_first(o, d); hit = tri >= 0; dist = np.full(len(v), 9.)
        if hit.any(): c = MV[MT[tri[hit]]].mean(1); dist[hit] = np.linalg.norm(c - o[hit], axis=1)
        ao += np.clip(dist / .20, 0, 1) ** .6
    ao = ao / len(Hs); k = {'hair': .5, 'eyeL': .30, 'eyeR': .30, 'skin': .80, 'lid': .45, 'steel': .3, 'brass': .5}.get(p['mat'], .9); ao = 1 - k * (1 - ao)
    tint = V(1, .72, .62) if p['mat'] in ('skin', 'lid', 'nail') else V(1, 1, 1); p['col'] = np.clip(p['col'] * ao[:, None] ** (1 / tint), 0, 1)
print('baked', round(time.time() - t0))

# ---------- uv by facing direction ----------
def unwrap(p):
    if p.get('uv') is not None: return p
    v, t, n = p['v'], p['t'], p['n']; fn = np.abs(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])); ax = fn.argmax(1); key = t * 3 + ax[:, None]; uq, inv = np.unique(key.ravel(), return_inverse=True)
    src, a = uq // 3, uq % 3; pv = v[src]; s = p['uvs'] or 5.; uv = np.where((a == 0)[:, None], pv[:, [2, 1]], np.where((a == 1)[:, None], pv[:, [0, 2]], pv[:, [0, 1]])) * s
    p['t'] = inv.reshape(-1, 3); p['uv'] = uv
    for k in ('v', 'n', 'col', 'tip'):
        if k in p: p[k] = p[k][src]
    for k in ('mv', 'mn'):
        if k in p: p[k] = [a_[src] for a_ in p[k]]
    return p
parts = [unwrap(p) for p in parts]

# ---------- animation ----------
E = lambda x=0, y=0, z=0: Ro.from_euler('yxz', [y, x, z]); I = Ro.identity(); D = np.pi / 180
off = lambda b: J[b][1] - (J[J[b][0]][1] if J[b][0] else 0)
def leg(P, s, hip, Rh, ankle, pitch, toe=0., yaw=0.):
    S = 'L' if s > 0 else 'R'; h = hip + Rh.apply(off('thigh' + S)); L1 = off('shin' + S); L2 = off('foot' + S); a1, a2 = np.hypot(*L1[1:]), np.hypot(*L2[1:]); d = ankle - h; dy, dz = d[1], d[2]; l = np.clip(np.hypot(dy, dz), .12, a1 + a2 - 2e-4); base = np.arctan2(dz, -dy)
    A = base + np.arccos(np.clip((a1 * a1 + l * l - a2 * a2) / (2 * a1 * l), -1, 1)); kx, ky = np.sin(A) * a1, -np.cos(A) * a1; B = np.arctan2(l * np.sin(base) - kx, l * np.cos(base) + ky)
    t = -(A - np.arctan2(L1[2], -L1[1])); u = -(B - np.arctan2(L2[2], -L2[1])); sp = np.arctan2(d[0] - (L1[0] + L2[0]), .5) ; Y = E(0, yaw); W1 = Y * E(0, 0, sp) * E(t); W2 = Y * E(0, 0, sp) * E(u)
    P['thigh' + S] = Rh.inv() * W1; P['shin' + S] = W1.inv() * W2; P['foot' + S] = W2.inv() * Y * E(pitch); P['toe' + S] = E(toe)
def arm(P, s, swing=0, hang=30 * D, bend=15 * D, twist=0, wrist=0, curl=.35, thumb=.2, sh=0):
    S = 'L' if s > 0 else 'R'; a = AD * side(s); P['shoulder' + S] = E(0, 0, sh * s); P['arm' + S] = E(-swing) * E(0, 0, -hang * s) * Ro.from_rotvec(a * (-twist * s))
    P['fore' + S] = Ro.from_rotvec(norm(np.cross(a, HZ)) * bend); pal = -HN * side(s); ax = norm(np.cross(a, pal)); P['hand' + S] = Ro.from_rotvec(ax * wrist); P['fing' + S] = Ro.from_rotvec(ax * curl); P['fingB' + S] = Ro.from_rotvec(ax * curl * 1.25); P['thumb' + S] = Ro.from_rotvec(ax * thumb)
BALL, HEEL = V(0, -.082, .090), V(0, -.094, -.055)
def gait(ph, s, stride, duty, lift, x=.100, strike=22 * D, off_=48 * D, run=False):
    """Foot path for one leg. ph 0..1, foot lands at 0."""
    y0 = .100; ph %= 1
    if ph < duty:
        u = ph / duty; z = stride * (.5 - u); pit = -strike * (1 - ss(0, .22, u)); toe = 0.; piv = None
        if pit < 0: a = V(0, y0, z); w = a + HEEL; an = w - E(pit).apply(HEEL); return an + V(x * s, 0, 0), pit, 0.
        hl = off_ * ss(.55, 1., u) ; a = V(0, y0, z); w = a + BALL; an = w - E(hl).apply(BALL); return an + V(x * s, 0, 0), hl, -hl * .85
    u = (ph - duty) / (1 - duty); e = ss(0, 1, u); a0 = V(0, y0, -stride * .5) + BALL - E(off_).apply(BALL); a1 = V(0, y0, stride * .5) + HEEL - E(-strike).apply(HEEL); a = mix(a0, a1, e if not run else ss(-.08, 1.02, u)); a = a + V(0, lift * np.sin(np.pi * u ** (.72 if run else .8)), 0)
    pit = mix(off_, -strike, ss(.12, .92, u)) + (28 * D * np.sin(np.pi * min(u * 1.5, 1)) if run else 0); return a + V(x * s, 0, 0), pit, -off_ * .85 * (1 - ss(0, .3, u))
HP0 = V(0, .665, 0); tau = 2 * np.pi
def base_pose(): return {b: I for b in BONES}
def idle(t):   # 4 s loop
    P = base_pose(); br = np.sin(tau * t * 2); sw = np.sin(tau * t); hip = HP0 + V(.012 * sw, -.0065 - .002 * br, 0); Rh = E(0, .03 * sw, -.018 * sw); P['hips'] = Rh; P['_h'] = hip
    P['spine'] = E(.02 + .012 * br, -.02 * sw, .024 * sw); P['chest'] = E(-.015 - .022 * br, -.02 * sw, .012 * sw); P['neck'] = E(.01 * br, .05 * np.sin(tau * t + .6)); P['head'] = E(.02 - .014 * br, .10 * np.sin(tau * t + .3), .03 * np.sin(tau * t + 1.2))
    for s in (1, -1): leg(P, s, hip, Rh, V((.118 if s > 0 else .112) * s, .100, .022 * s - .008), 0, 0, .20 * s); arm(P, s, .05 + .02 * np.sin(tau * t + .5 * s), 25 * D + .02 * br, (17 + 2 * br) * D, -.35, .08, .42, .25, .02 * br)
    P['zipPull'] = E(0, 0, .05 * np.sin(tau * t * 2)); P['fringeF'] = E(.01 * br); P['lobeL'] = E(0, 0, -.015 * br); P['lobeR'] = E(0, 0, .015 * br); return P
def walk(t):   # stride .56, .92 s
    P = base_pose(); c, s1 = np.cos(tau * t), np.sin(tau * t); b2 = np.cos(2 * tau * t - .5); hip = HP0 + V(.014 * np.sin(tau * t + .3), -.0165 - .0125 * b2, .004 * np.sin(2 * tau * t)); Rh = E(.03, -.13 * c, .045 * np.sin(tau * t + .2)); P['hips'] = Rh; P['_h'] = hip
    P['spine'] = E(.03, .13 * c, -.035 * np.sin(tau * t + .2)); P['chest'] = E(.015 + .012 * b2, .13 * c, -.03 * np.sin(tau * t)); P['neck'] = E(-.02, -.07 * c, .01 * s1); P['head'] = E(-.03 - .022 * b2, -.06 * c, .028 * np.sin(tau * t - .4))
    for s in (1, -1):
        ph = t + (0 if s > 0 else .5); a, pit, toe = gait(ph, s, .30, .60, .055); leg(P, s, hip, Rh, a, pit, toe, .06 * s); sw = -np.cos(tau * ph); arm(P, s, .06 + .50 * sw, 24 * D, (24 + 14 * max(sw, -.4)) * D, -.30, .06, .5, .3, .03 * sw)
    P['lobeL'] = E(.03 * b2, 0, -.075 * np.cos(2 * tau * t - .5)); P['lobeR'] = E(.03 * b2, 0, .075 * np.cos(2 * tau * t - .5)); P['hairTip'] = E(.05 * np.cos(2 * tau * t - .4), 0, .03 * s1); P['fringeF'] = E(-.10 - .07 * np.cos(2 * tau * t - .7), 0, .10 * np.sin(tau * t - .5)); P['fringeB'] = E(.08 + .07 * np.cos(2 * tau * t - .7), 0, .10 * np.sin(tau * t - .5)); P['zipPull'] = E(-.10 - .06 * b2, 0, .28 * np.sin(tau * t - .8)); return P
def run(t):    # .60 s
    P = base_pose(); c, s1 = np.cos(tau * t), np.sin(tau * t); b2 = np.cos(2 * tau * t - 2.2); hip = HP0 + V(.010 * np.sin(tau * t + .3), -.026 - .032 * b2, .0); Rh = E(.13, -.20 * c, .05 * np.sin(tau * t)); P['hips'] = Rh; P['_h'] = hip
    P['spine'] = E(.10, .20 * c, -.04 * s1); P['chest'] = E(.06 + .03 * b2, .22 * c, -.03 * s1); P['neck'] = E(-.10, -.12 * c); P['head'] = E(-.13 - .035 * b2, -.10 * c, .025 * s1)
    for s in (1, -1):
        ph = t + (0 if s > 0 else .5); a, pit, toe = gait(ph, s, .40, .36, .150, .088, 6 * D, 52 * D, True); leg(P, s, hip, Rh, a, pit, toe); sw = -np.cos(tau * ph); arm(P, s, .02 + .92 * sw, 20 * D, (84 + 16 * sw) * D, -.30, .1, 1.05, .55, .06 * sw)
    lb = np.cos(2 * tau * t + .7); P['lobeL'] = E(.05, 0, -.10 - .15 * lb); P['lobeR'] = E(.05, 0, .10 + .15 * lb); P['hairTip'] = E(-.10 + .10 * lb); P['fringeF'] = E(-.16 - .14 * lb, 0, .16 * np.sin(tau * t - .6)); P['fringeB'] = E(.30 + .14 * lb, 0, .16 * np.sin(tau * t - .6)); P['zipPull'] = E(-.22 - .2 * lb, 0, .4 * np.sin(tau * t - .8)); return P
def jump(t):   # 1.0 s: crouch, rise, tuck, land. The game lifts the root while t is .18 to .80
    P = base_pose(); cr = ss(0, .11, t) * ss(.21, .15, t); air = ss(.15, .25, t) * ss(.84, .74, t); land = ss(.76, .84, t) * ss(1., .86, t); up = air * ss(.62, .3, t); dn = air * ss(.4, .65, t)
    hip = HP0 + V(0, -.016 - .13 * cr - .11 * land + .01 * air, -.02 * (cr + land)); Rh = E(.28 * cr + .22 * land + .08 * dn - .05 * up); P['hips'] = Rh; P['_h'] = hip; P['spine'] = E(.16 * cr + .14 * land - .06 * up + .05 * dn); P['chest'] = E(.12 * cr + .10 * land - .08 * up); P['head'] = E(-.26 * cr - .16 * land - .10 * up + .16 * dn)
    for s in (1, -1):
        tuck = air * (.13 if s > 0 else .06); a = V(.112 * s, .100 + tuck + .02 * air, (.07 if s > 0 else -.07) * air); leg(P, s, hip, Rh, a, (.55 if s < 0 else .25) * air, 0, .1 * s * (1 - air)); arm(P, s, .05 - .85 * cr + 1.0 * up + .35 * dn - .3 * land, (25 - 34 * air) * D, (20 + 30 * cr + 38 * up + 20 * land) * D, 0, .05, .4 + .5 * up, .3, .15 * air)
    fl = up * -1 + dn * 1.3 - land * .8; P['lobeL'] = E(0, 0, .28 * fl); P['lobeR'] = E(0, 0, -.28 * fl); P['hairTip'] = E(-.12 * fl); P['fringeF'] = E(-.45 * max(fl, 0) - .1 * land); P['fringeB'] = E(.45 * max(fl, 0) + .1 * land); P['zipPull'] = E(-.6 * max(fl, 0)); return P
def wave(t):   # 2.4 s
    P = idle(t); e = ss(0, .16, t) * ss(1, .84, t); w = np.sin(tau * t * 5) * e; R0 = P['armR']; F0 = P['foreR']; K = {}; arm(K, -1, .05, -52 * D, 66 * D, 1.62, 0, .10, .0, .22)
    from scipy.spatial.transform import Slerp
    for b in K: P[b] = Slerp([0, 1], Ro.concatenate([P[b], K[b]]))(e)
    P['foreR'] = E(0, 0, .30 * w) * P['foreR']; P['handR'] = P['handR'] * E(0, 0, .30 * np.sin(tau * t * 5 - .6) * e); P['chest'] = P['chest'] * E(0, -.06 * e, .05 * e); P['head'] = P['head'] * E(-.03 * e, -.05 * e, .11 * e); P['lobeL'] = E(0, 0, .07 * w); P['lobeR'] = E(0, 0, .07 * w); return P
def dance(t):  # 1.92 s, four beats
    P = base_pose(); b = tau * t * 4; k = tau * t * 2; dip = .5 - .5 * np.cos(b); s1 = np.sin(k); hip = HP0 + V(.050 * s1, -.030 - .040 * dip, 0); Rh = E(.04, .16 * s1, .10 * s1); P['hips'] = Rh; P['_h'] = hip; P['spine'] = E(.04 + .04 * dip, -.12 * s1, -.13 * s1); P['chest'] = E(.02 - .05 * dip, -.20 * s1, -.08 * s1); P['neck'] = E(.05 * dip, .1 * s1); P['head'] = E(.02 + .10 * dip, .12 * s1, .09 * s1)
    for s in (1, -1): up = max(s * s1, 0); hl = .42 * max(-s * s1, 0); a = V(.135 * s, .100, .01) + BALL - E(hl).apply(BALL); leg(P, s, hip, Rh, a, hl, -hl, .22 * s); arm(P, s, .55 + .42 * s * s1, (6 - 34 * up) * D, (100 + 16 * np.sin(b)) * D, .35 + .75 * up, .1, 1.15, .6, .10 * up)
    P['lobeL'] = E(0, 0, -.16 * np.cos(b - .5)); P['lobeR'] = E(0, 0, .16 * np.cos(b - .5)); P['hairTip'] = E(.1 * np.cos(b - .4), 0, -.1 * s1); P['fringeF'] = E(-.12 - .10 * dip, 0, -.30 * np.sin(k - .5)); P['fringeB'] = E(.12 + .10 * dip, 0, -.30 * np.sin(k - .5)); P['zipPull'] = E(-.1, 0, -.5 * np.sin(k - .6)); return P
CLIPS = [('idle', idle, 4., 1), ('walk', walk, .92, 1), ('run', run, .60, 1), ('jump', jump, 1., 0), ('wave', wave, 2.4, 0), ('dance', dance, 1.92, 1)]

# ---------- pictures ----------
def jpg(a, q=90): b = io.BytesIO(); Image.fromarray(a).save(b, 'JPEG', quality=q, subsampling=0); return b.getvalue()
def eye_tex(n=512):
    y, x = np.mgrid[0:n, 0:n] / n * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x); rg = np.random.default_rng(3); fib = sum(np.sin(a * k + rg.uniform(0, 6.3)) * rg.uniform(.3, 1) for k in range(9, 60, 3)) / 9
    c = np.ones((n, n, 3)) * np.array([.985, .97, .975]); c *= (1 - .16 * ss(.55, 1., r))[..., None]; R = .74; k = np.clip(r / R, 0, 1); low = ss(-.5, .8, y / R)
    ir = mix(np.array([.36, .10, .78]), np.array([.56, .24, .98]), ss(.35, .75, k)[..., None]); ir = mix(ir, np.array([.86, .62, 1.]), (np.clip(low * ss(.98, .55, k) * ss(.40, .62, k), 0, 1) * .8)[..., None]); ir *= (1 + .16 * fib * ss(.4, .7, k))[..., None]; ir = mix(ir, np.array([.13, .03, .34]), ss(.80, .98, k)[..., None])
    ir = mix(ir, np.array([.018, .008, .03]), ss(.53, .47, k)[..., None]); c = mix(c, ir, ss(R + .012, R - .012, r)[..., None])
    for cx, cy, rr, o in ((-.26, -.24, .150, 1.), (.24, .30, .055, .75)): c = mix(c, np.ones(3), (ss(rr + .02, rr - .02, np.hypot(x - cx, (y - cy) * .9)) * o)[..., None])
    return (np.clip(c, 0, 1) * 255).astype(np.uint8)
IMG = {k: jpg(detail(k)) for k in ('skin', 'cotton', 'denim', 'leather', 'suede')}; IMG['eye'] = jpg(eye_tex(), 94)
def tone(kind, n=512):
    y, x = np.mgrid[0:n, 0:n] / n; g = lambda f, s: tile_noise(n, f, s)
    if kind == 'denim': d = (x + y) * 26 % 1; h = .80 + .20 * np.abs(np.sin(np.pi * 26 * (x + y))) + .055 * g(70, 5) + .018 * g(4, 6) * (1 + 0 * d); c = np.dstack([h * .98, h, h * 1.03])
    elif kind == 'cotton': h = .955 + .018 * g(60, 4) + .012 * g(8, 3); c = np.dstack([h] * 3)
    elif kind == 'suede': h = .84 + .06 * g(80, 8) + .03 * g(5, 9); c = np.dstack([h * 1.02, h, h * .97])
    elif kind == 'leather': h = .84 + .07 * g(40, 6) + .06 * g(8, 2); c = np.dstack([h * 1.02, h, h * .96])
    else: a = .972 + .006 * g(90, 1) + .004 * g(30, 2); b = .007 * g(5, 7); c = np.dstack([a + b * .3, a - b, a - b * 1.1])
    return (np.clip(c, 0, 1) * 255).astype(np.uint8)
for k in ('skin', 'cotton', 'denim', 'leather', 'suede'): IMG['tone_' + k] = jpg(tone(k), 86)
MATS = dict(skin=dict(r=.46, nm='skin', ns=.22, sheen=((1, .45, .32), .5, .22), tex='tone_skin'), nail=dict(r=.28), lid=dict(r=.42, nm='skin', ns=.25), lash=dict(r=.35), eye=dict(r=.09, tex='eye', cc=(1., .03)), cotton=dict(tex='tone_cotton', r=.90, nm='cotton', ns=.45, sheen=((1, .97, .9), .6, .10)), suede=dict(tex='tone_suede', r=.95, nm='suede', ns=.55, sheen=((1, .62, .4), .5, .22)), denim=dict(tex='tone_denim', r=.96, nm='denim', ns=.9, sheen=((.6, .75, 1), .7, .08)),
    leather=dict(tex='tone_leather', r=.45, nm='leather', ns=.5, cc=(.25, .3)), boot=dict(tex='tone_leather', r=.40, nm='leather', ns=.42, cc=(.35, .25)), sole=dict(r=.7), thread=dict(r=.6), brass=dict(r=.24, m=1.), steel=dict(r=.30, m=.8), tape=dict(r=.85), hair=dict(r=.50, sheen=((.55, .6, .85), .45, .12)))

# ---------- write the file ----------
buf = bytearray(); views, accs = [], []
def view(b, target=None):
    while len(buf) % 4: buf.append(0)
    views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), **({'target': target} if target else {}))); buf.extend(b); return len(views) - 1
def acc(a, typ, ct, target=None, mm=False, nz=False):
    a = np.ascontiguousarray(a); d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=typ)
    if mm: d['min'] = np.atleast_1d(a.min(0)).tolist(); d['max'] = np.atleast_1d(a.max(0)).tolist()
    if nz: d['normalized'] = True
    accs.append(d); return len(accs) - 1
images = [dict(bufferView=view(IMG[k]), mimeType='image/jpeg', name=k) for k in IMG]; tix = {k: i for i, k in enumerate(IMG)}; mats = []; mix_ = {}
for k, m in MATS.items():
    d = dict(name=k, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=m.get('m', 0.), roughnessFactor=m['r'])); x = {}
    if 'nm' in m: d['normalTexture'] = dict(index=tix[m['nm']], scale=m['ns'])
    if 'tex' in m: d['pbrMetallicRoughness']['baseColorTexture'] = dict(index=tix[m['tex']])
    if 'sheen' in m: c, ro, st = m['sheen']; x['KHR_materials_sheen'] = dict(sheenColorFactor=[v * st for v in c], sheenRoughnessFactor=ro)
    if 'cc' in m: x['KHR_materials_clearcoat'] = dict(clearcoatFactor=m['cc'][0], clearcoatRoughnessFactor=m['cc'][1])
    if 'an' in m: x['KHR_materials_anisotropy'] = dict(anisotropyStrength=m['an'], anisotropyRotation=np.pi / 2)
    if x: d['extensions'] = x
    mix_[k] = len(mats); mats.append(d)
groups = {}
for p in parts: groups.setdefault(('lids' if 'mv' in p else 'body', 'eye' if p['mat'].startswith('eye') else p['mat']), []).append(p)
prims = dict(body=[], lids=[]); tris = 0
for (node, mat), ps in groups.items():
    v = np.vstack([p['v'] for p in ps]).astype('<f4'); n = norm(np.vstack([p['n'] for p in ps])).astype('<f4'); uv = np.vstack([p['uv'] for p in ps]).astype('<f4'); c = np.vstack([p['col'] for p in ps]); c = (np.column_stack([c, np.ones(len(c))]) * 65535 + .5).astype('<u2')
    jw = [weights(p['bind'], p['v'], p) for p in ps]; jo = np.vstack([a for a, _ in jw]); we = np.vstack([b for _, b in jw]).astype('<f4'); o = np.cumsum([0] + [len(p['v']) for p in ps]); t = np.vstack([p['t'] + k for p, k in zip(ps, o)]); a = v[t]; ok = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-11; t = t[ok]; tris += len(t); idx = t.ravel().astype('<u4'); small = len(v) < 65535
    at = dict(POSITION=acc(v, 'VEC3', 5126, 34962, True), NORMAL=acc(n, 'VEC3', 5126, 34962), TEXCOORD_0=acc(uv, 'VEC2', 5126, 34962), COLOR_0=acc(c, 'VEC4', 5123, 34962, nz=True), JOINTS_0=acc(jo, 'VEC4', 5121, 34962), WEIGHTS_0=acc(we, 'VEC4', 5126, 34962)); pr = dict(attributes=at, indices=acc(idx.astype('<u2') if small else idx, 'SCALAR', 5123 if small else 5125, 34963), material=mix_[mat])
    if node == 'lids': pr['targets'] = [dict(POSITION=acc(np.vstack([p['mv'][m_] for p in ps]).astype('<f4'), 'VEC3', 5126, None, True), NORMAL=acc(np.vstack([p['mn'][m_] for p in ps]).astype('<f4'), 'VEC3', 5126)) for m_ in range(3)]
    prims[node].append(pr)
nodes = []
for b in BONES: nodes.append(dict(name=b, translation=off(b).tolist(), children=[BI[k] for k in BONES if J[k][0] == b])); nodes[-1]['children'] or nodes[-1].pop('children')
ibm = np.array([np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [*(-J[b][1]), 1]]).ravel() for b in BONES]).astype('<f4'); nb = len(BONES)
nodes += [dict(name='body', mesh=0, skin=0), dict(name='lids', mesh=1, skin=0), dict(name='MEFO_3216', children=[0, nb, nb + 1])]
anims = []
for name, fn, T, loop in CLIPS:
    N = max(int(round(T * 30)), 16); ts = np.linspace(0, 1, N + 1); poses = [fn(t if not (loop and i == N) else 0.) for i, t in enumerate(ts)]; ta = acc((ts * T).astype('<f4'), 'SCALAR', 5126, None, True); ch, sa = [], []
    for b in BONES[1:]:
        q = np.array([P[b].as_quat() for P in poses])
        for i in range(1, len(q)):
            if q[i] @ q[i - 1] < 0: q[i] *= -1
        sa.append(dict(input=ta, output=acc(q.astype('<f4'), 'VEC4', 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=BI[b], path='rotation')))
    sa.append(dict(input=ta, output=acc(np.array([P['_h'] for P in poses]).astype('<f4'), 'VEC3', 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=BI['hips'], path='translation'))); anims.append(dict(name=name, channels=ch, samplers=sa))
ta = acc(np.array([0, .017, .034, .05, .08, .11, .14, .17], '<f4'), 'SCALAR', 5126, None, True); anims.append(dict(name='blink', samplers=[dict(input=ta, output=acc(np.array([0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0], '<f4'), 'SCALAR', 5126), interpolation='LINEAR')], channels=[dict(sampler=0, target=dict(node=nb + 1, path='weights'))]))
g = dict(asset=dict(version='2.0', generator='MEFO sculpt pipeline'), scene=0, scenes=[dict(nodes=[nb + 2])], nodes=nodes, meshes=[dict(name='body', primitives=prims['body']), dict(name='lids', primitives=prims['lids'], weights=[0., 0., 0.], extras=dict(targetNames=['lidLow', 'lidLower', 'lidShut']))],
    skins=[dict(joints=list(range(nb)), skeleton=0, inverseBindMatrices=acc(ibm, 'MAT4', 5126))], materials=mats, images=images, textures=[dict(source=i, sampler=0) for i in range(len(images))], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], animations=anims, accessors=accs, bufferViews=views, extensionsUsed=['KHR_materials_sheen', 'KHR_materials_clearcoat', 'KHR_materials_anisotropy'],
    extras=dict(walkSpeed=.30 / .60 / .92, runSpeed=.40 / .36 / .60))
while len(buf) % 4: buf.append(0)
g['buffers'] = [dict(byteLength=len(buf))]; js = json.dumps(g, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf))
print('tris', tris, 'verts', sum(len(p['v']) for p in parts), 'MB', round((len(buf) + len(js)) / 1e6, 2), 'sec', round(time.time() - t0)); print({k: sum(len(p['t']) for p in ps) for (_, k), ps in groups.items()})
