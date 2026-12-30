"""MEFO #3216. Y is up, the character faces +Z, his left is +X. Units are roughly metres."""
from core import *

lin = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)])

# ---------- skeleton (rest pose, world positions) ----------
AD = norm(V(.643, -.766, 0)); SH = V(.182, 1.052, -.005)
EL = SH + AD * .205; WR = EL + AD * .195
J = {'root': (None, V(0, 0, 0)), 'hips': ('root', V(0, .665, 0)), 'spine': ('hips', V(0, .77, -.005)), 'chest': ('spine', V(0, .90, -.005)),
     'neck': ('chest', V(0, 1.115, -.005)), 'head': ('neck', V(0, 1.21, 0)), 'hairTip': ('head', V(0, 1.78, .02)), 'zipPull': ('head', V(.088, 1.337, .24)),
     'fringeF': ('chest', V(0, .985, .12)), 'fringeB': ('chest', V(0, .985, -.12))}
for s, S in ((1, 'L'), (-1, 'R')):
    m = V(s, 1, 1)
    J['lobe' + S] = ('head', V(.17, 1.74, 0) * m); J['shoulder' + S] = ('chest', V(.06, 1.055, -.005) * m); J['arm' + S] = ('shoulder' + S, SH * m)
    J['fore' + S] = ('arm' + S, EL * m); J['hand' + S] = ('fore' + S, WR * m); J['fing' + S] = ('hand' + S, (WR + AD * .078) * m); J['fingB' + S] = ('fing' + S, (WR + AD * .116) * m)
    J['thumb' + S] = ('hand' + S, (WR + AD * .025 + V(0, 0, .034)) * m)
    J['thigh' + S] = ('hips', V(.092, .625, 0) * m); J['shin' + S] = ('thigh' + S, V(.1, .36, .006) * m); J['foot' + S] = ('shin' + S, V(.106, .1, -.012) * m); J['toe' + S] = ('foot' + S, V(.114, .032, .085) * m)
BONES = list(J); BI = {b: i for i, b in enumerate(BONES)}

# ---------- distance fields ----------
abx = lambda p: np.column_stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]])
EYE, ER = V(.081, 1.503, .186), V(.057, .075, .046)
from scipy.interpolate import PchipInterpolator, CubicSpline
_lp = np.array([(.040, 1.618, -.005), (.090, 1.690, -.005), (.140, 1.733, -.005), (.194, 1.712, -.002), (.242, 1.658, .004), (.274, 1.608, .008)]); _lr = [.116, .117, .118, .102, .074, .043]; _ls = np.linspace(0, 1, 6); _lt = np.linspace(0, 1, 44)
LC, LR = CubicSpline(_ls, _lp)(_lt) * [1, 1, 1 / 1.5], CubicSpline(_ls, _lr)(_lt)
def f_lobe(q):
    s = q * [1, 1, 1 / 1.5]; d = np.full(len(q), 9.)
    for c, r in zip(LC, LR): d = np.minimum(d, np.sqrt(((s - c) ** 2).sum(1)) - r)
    return d
def f_head(p):
    q = abx(p); q[:, 0] = np.sqrt(q[:, 0] ** 2 + .02 ** 2)
    d = superell(q, V(0, 1.462, 0), V(.240, .274, .222), 2.4)
    top = f_lobe(q)
    d = smin(d, top, mix(.060, .006, ss(.15, .215, q[:, 0])))
    d = smin(d, ellip(q, V(.105, 1.36, .135), V(.10, .085, .080)), .09)                       # cheeks
    d = smin(d, ellip(q, V(0, 1.225, .125), V(.075, .045, .07)), .07)                         # chin
    d = smax(d, -ellip(q, EYE + V(0, 0, .026), ER * [1.05, 1.045, 1.0]), .010)                 # sockets
    lip = np.abs(q[:, 1] - 1.337) + np.maximum(q[:, 0] - .1, 0) * 1.4
    return d + .007 * np.exp(-(lip / .012) ** 2) * (q[:, 2] > 0) - .004 * np.exp(-((lip - .026) / .013) ** 2) * (q[:, 2] > 0)
EC = V(.249, 1.512, -.012)
_ez = norm(V(.90, 0, .43)); _ex = norm(np.cross(V(0, 1, 0), _ez)); EA = np.array([_ex, V(0, 1, 0), _ez])    # ear axes: across, up, out
def f_ear(p):
    e = (abx(p) - EC) @ EA.T; x, y, z = e.T
    d = ellip(e, V(0, 0, 0), V(.047, .061, .030))
    d = smax(d, -ellip(e, V(.004, .004, .030), V(.032, .043, .020)), .008)
    a = np.linspace(-2.2, 2.55, 15); rim = np.column_stack([.040 * np.cos(a) * -1, .052 * np.sin(a), .017 + 0 * a]); d = smin(d, chain(e, rim, [.0078] * 15), .008)
    an = np.array([(.012, .026, .016), (.020, .008, .018), (.014, -.014, .018), (-.004, -.026, .016)]); d = smin(d, chain(e, an, [.006, .0068, .0064, .005]), .009)
    return smin(d, ellip(e, V(-.022, -.006, .015), V(.009, .012, .009)), .008)
def f_neck(p): return smin(chain(p, [(0, 1.06, -.006), (0, 1.15, -.004), (0, 1.25, .0)], [.078, .064, .068], zs=.95), ellip(p, V(0, 1.005, .012), V(.105, .085, .078)), .05)
def f_skin(p): return smin(smin(f_head(p), f_ear(p), .012), f_neck(p), .028)

side = lambda s: V(s, 1, 1)
def arm_local(p):
    q = abx(p) - SH; return q @ AD, q
def f_shirt0(p):
    body = chain(p, [(0, .66, 0), (0, .74, .004), (0, .86, .003), (0, .965, 0), (0, 1.045, -.008), (0, 1.115, -.006)], [.128, .148, .152, .166, .138, .078], zs=.74, k=.05)
    q = abx(p)
    sh = chain(q, [(0, 1.052, -.006), (.105, 1.062, -.006), (.176, 1.046, -.005)], [.07, .073, .074], zs=.95, k=.03)
    sl = chain(q, [SH + AD * -.01, SH + AD * .08, EL, EL + AD * .1, WR + AD * -.034, WR + AD * -.012], [.076, .073, .066, .063, .054, .048], zs=1, k=.02)
    return smin(smin(body, sh, .045), sl, .035)
def f_shirt(p):
    d = f_shirt0(p); al, q = arm_local(p); arm = ss(.05, .11, al) * (q[:, 0] > 0)
    w = noise(p, 13)
    cu_ = ss(.335, .295, al); d = d - arm * cu_ * .0062 * np.sin(al * 118 + 2.6 * w + 1.6 * q[:, 2] * 20) * (np.exp(-((al - .205) / .07) ** 2) + .65 * np.exp(-((al - .345) / .045) ** 2))
    d = d - arm * cu_ * .0042 * noise(p, 27)
    bod = (1 - arm) * ss(1.03, .9, p[:, 1]); waist = np.exp(-((p[:, 1] - .755) / .045) ** 2)
    ang = np.arctan2(p[:, 0], p[:, 2])
    d = d - bod * (.0055 * waist * np.sin(ang * 15 + 3 * noise(p, 8)) + .0048 * noise(p * [1, .45, 1], 24)) - .008 * waist * bod
    plk = ss(.026, .021, np.abs(p[:, 0])) * (p[:, 2] > 0) * ss(1.09, 1.06, p[:, 1]); d = d - .0038 * plk
    d = d + .0016 * np.exp(-((np.abs(p[:, 0]) - .0245) / .002) ** 2) * (p[:, 2] > 0) * (p[:, 1] < 1.05)
    d = smax(d, np.where(q[:, 0] > .1, al - .366, -1.), .004)
    neck = chain(p, [(0, 1.03, .03), (0, 1.2, .0)], [.050, .088], zs=.95)
    d = smax(d, -neck, .006)
    vee = np.abs(p[:, 0]) - (p[:, 1] - 1.012) * .46; vee = np.maximum(vee, .03 - p[:, 2])
    d = smax(d, -vee, .006)
    return smax(d, .662 - p[:, 1], .01)
def yoke_y(x, z): return np.where(z > 0, .955 + .20 * np.abs(x), .930 + .30 * np.abs(x))
def f_yoke(p):
    b = f_shirt0(p) - .0062 - .0012 * noise(p, 20); al, _ = arm_local(p); x, y, z = p.T
    d = smax(b, -(b + .0085), .003)
    d = smax(d, yoke_y(x, z) - y, .004); d = smax(d, al - .012, .004)
    open_ = np.minimum(np.abs(x) - (.040 + np.maximum(y - .955, 0) * .10), 0) * -1
    d = smax(d, np.where(z > 0, (.040 + np.maximum(y - .955, 0) * .16) - np.abs(x), -1.), .004)
    return smax(d, -chain(p, [(0, 1.04, .03), (0, 1.2, 0)], [.060, .092], zs=.95), .004)
def f_cuff(p):
    al, q = arm_local(p); a = .352; r = np.linalg.norm(q - al[:, None] * AD, axis=1)
    b = r - (.0660 - .16 * (al - a) + .0012 * noise(p, 28)); return smax(smax(b, -(b + .009), .003), np.abs(al - a) - .031, .005)

def f_legs(p):
    q = abx(p)
    leg = chain(q, [(.082, .640, 0), (.093, .56, .002), (.100, .36, .008), (.104, .2, -.004), (.107, .06, -.002)], [.106, .101, .0765, .073, .084], zs=.98, k=.03)
    pel = superell(p, V(0, .668, -.002), V(.160, .088, .122), 2.5); seat = ellip(q, V(.066, .628, -.048), V(.086, .082, .088))
    return smin(smin(pel, leg, .035), seat, .04)
def f_jeans(p):
    d = f_legs(p); q = abx(p); y = p[:, 1]; w = noise(p, 11); ang = np.arctan2(q[:, 0] - .1, p[:, 2])
    d = d - .0062 * np.exp(-((y - .37) / .055) ** 2) * np.sin(y * 105 + 2.4 * w + np.cos(ang) * 2.2)
    d = d - .0068 * np.exp(-((y - .135) / .05) ** 2) * np.sin(y * 128 + 2.2 * w + ang * 1.5)
    crease = q[:, 0] * .8 + (y - .62) * 1.0
    d = d - .0042 * np.exp(-((y - .60) / .035) ** 2) * np.sin(crease * 120 + w) * (p[:, 2] > 0) - .0024 * noise(p, 26) * ss(.68, .55, y)
    seam = np.abs(p[:, 2] - .0) + 10 * (q[:, 0] < .1); d = d - .0022 * np.exp(-(seam / .005) ** 2) * (y < .62)
    d = d - .003 * np.exp(-(np.maximum(np.abs(p[:, 0] - .004) - .006, 0) / .003) ** 2) * (p[:, 2] > .05) * ss(.56, .6, y)
    hem = ss(.092, .088, y); d = d - .0026 * hem
    d = smax(d, .062 - y, .005); d = smax(d, y - .706, .006)
    boot = chain(q, [(.107, .0, 0), (.107, .10, -.004)], [.074, .064]); return smax(d, -boot, .006)
def f_belt(p):
    d = f_legs(p) - .0085; return smax(smax(d, -(d + .013), .003), np.abs(p[:, 1] - .700) - .0185, .004)
def f_boot(p):
    q = abx(p) - V(.108, 0, 0); a = .10; c, s = np.cos(a), np.sin(a); q = np.column_stack([q[:, 0] * c - q[:, 2] * s, q[:, 1], q[:, 0] * s + q[:, 2] * c]); return q
def f_upper(p):
    q = f_boot(p); x, y, z = q.T
    d = chain(q, [(0, .20, -.010), (0, .10, -.012), (0, .070, -.010)], [.046, .047, .051], k=.02)
    d = smin(d, chain(q, [(0, .078, .0), (0, .062, .065), (0, .049, .125), (0, .046, .165)], [.052, .047, .041, .026], k=.02), .035)
    d = d + .0016 * np.sin((y - z * .5) * 150 + noise(p, 18)) * np.exp(-((z - .045) / .03) ** 2 - ((y - .10) / .03) ** 2)
    return smax(smax(d, .021 - y, .006), y - .19, .004)
def sole2(x, z):
    w = .041 + .011 * np.exp(-((z - .075) / .05) ** 2) - .004 * np.exp(-((z - .0) / .025) ** 2)
    end = np.where(z > .12, w * np.sqrt(np.clip(1 - ((z - .12) / .080) ** 2, 0, 1)), np.where(z < -.045, w * np.sqrt(np.clip(1 - ((z + .045) / .036) ** 2, 0, 1)), w))
    return np.maximum(np.abs(x) - end, np.maximum(z - .2, -.081 - z)) * .75
def f_sole(p):
    q = f_boot(p); x, y, z = q.T; d2 = sole2(x, z) - .003; top = .026 + .004 * ss(.1, .19, z); bot = np.where(z < .0, 0, .008 * ss(.0, .02, z) * ss(.19, .04, z)) + .008 * ss(.13, .2, z)
    d = smax(d2, np.maximum(y - top, bot - y), .004); return d

HZ = V(0, 0, 1); HN = norm(np.cross(AD, HZ))      # hand axes: along the arm, across the knuckles (+Z is the thumb side), out of the palm
def hand_pts():
    F = []
    for z, L, r in ((.031, .076, .0158), (.0, .086, .0165), (-.031, .070, .0150)):
        b = WR + AD * .078 + HZ * z; c = .20
        F.append(([b + AD * -.03 + HZ * -z * .25, b, b + AD * L * .5 - HN * L * .06, b + AD * L * .95 - HN * L * .30], [r * 1.06, r * 1.05, r, r * .86]))
    t = WR + AD * .020 + HZ * .030; F.append(([t, t + AD * .024 + HZ * .024 - HN * .006, t + AD * .060 + HZ * .031 - HN * .018], [.0185, .0175, .0145])); return F
HP = hand_pts()
if (HN @ V(1, 0, 0)) < 0: HN = -HN; HP = hand_pts()
def f_hand(p):
    q = abx(p); l = np.column_stack([(q - WR) @ AD, (q - WR) @ HZ, (q - WR) @ HN])
    d = box(l, V(.045, 0, 0), (.042, .043, .0185), .0175); d = smin(d, ellip(l, V(.03, .024, -.010), V(.034, .022, .018)), .012)
    d = smin(d, chain(q, [WR - AD * .05, WR + AD * .012], [.034, .0325], zs=1), .022)
    for P, r in HP: d = smin(d, chain(q, P, r), .0075)
    for z in (.031, 0, -.031): d = d - .0022 * np.exp(-(np.linalg.norm(l - V(.078, z, .017), axis=1) / .010) ** 2)
    return d

# ---------- colour helpers ----------
SK = lin('#F7B587'); RED = lin('#EA7F5C'); LIP = lin('#E79474')
def skin_col(v, hand=False):
    q = abx(v); c = np.tile(SK, (len(v), 1)); g = lambda c0, r: np.exp(-(np.linalg.norm((q - c0) / r, axis=1)) ** 2)
    if hand:
        l = np.column_stack([(q - WR) @ AD, (q - WR) @ HZ, (q - WR) @ HN]); w = .55 * ss(.12, .165, l[:, 0]) + .45 * np.exp(-((l[:, 0] - .078) / .012) ** 2) * (l[:, 2] > 0) + .25 * (l[:, 2] < -.008)
    else:
        w = .55 * g(V(.135, 1.405, .17), V(.075, .055, .1)) + .75 * g(EC + V(.02, 0, .02), V(.05, .065, .05)) * (1 + .5 * ss(-.002, .02, -f_ear(v) + .0))
        w += .42 * g(V(.262, 1.63, 0), V(.07, .06, .2)) + .35 * g(V(0, 1.23, .16), V(.07, .04, .08)) + .3 * g(V(.08, 1.44, .2), V(.06, .03, .06)) + .28 * g(V(0, 1.14, .04), V(.1, .06, .1))
    w = np.clip(w + .07 * noise(v, 17), 0, .95); c = mix(c, RED, w[:, None])
    if not hand:
        fr = np.random.default_rng(5); fp = np.column_stack([fr.normal(0, .115, 46), fr.normal(1.425, .022, 46)]); fp = fp[np.abs(fp[:, 0]) > .03]
        for x, y in fp: k = np.exp(-(((v[:, 0] - x) ** 2 + (v[:, 1] - y) ** 2) / (fr.uniform(.0022, .0038) ** 2))) * (v[:, 2] > .1); c = mix(c, lin('#C98358'), (.45 * k)[:, None])
    return c * (1 + .035 * noise(v, 40))[:, None]

PARTS = []
def add(name, mat, geo, col, bind, uvs=5., extra=None): PARTS.append(dict(name=name, mat=mat, v=geo[0], t=geo[1], n=geo[2], col=np.broadcast_to(col(geo[0]) if callable(col) else col, geo[0].shape).copy(), bind=bind, uvs=uvs, **(extra or {})))
def flat(h, amt=.06, f=30): return lambda v: lin(h) * (1 + amt * noise(v, f))[:, None]

def build(q=1., lite=False):
    T = lambda n: int(n * q)
    print('skin'); add('head', 'skin', mesh(f_skin, (-.33, .965, -.27), (.33, 1.88, .30), .0042, T(26000)), None, 'head', 6.)
    PARTS[-1]['col'] = skin_col(PARTS[-1]['v'])
    print('hands')
    v, t, n = mesh(f_hand, (.40, .54, -.075), (.64, .84, .11), .0026, T(5200))
    for s in (1, -1): add('hand', 'skin', (v * [s, 1, 1], t if s > 0 else t[:, ::-1], n * [s, 1, 1]), lambda u: skin_col(u, True), 'hand', 7.)
    nail = []
    for P, r in HP:
        d = norm(P[-1] - P[-2]); o = HN if P is not HP[3][0] else norm(HN * .6 + HZ * .5); o = norm(o - d * (o @ d)); c = P[-1] + o * r[-1] * .80 + d * .001
        nail.append(ball(c, (.0088, .0072, .0036), [d, np.cross(o, d), o], 10, 6))
    v, t, n = merge(nail)
    for s in (1, -1): add('nails', 'nail', (v * [s, 1, 1], t if s > 0 else t[:, ::-1], n * [s, 1, 1]), lin('#F7CDB2'), 'hand')
    print('shirt'); add('shirt', 'cotton', mesh(f_shirt, (-.48, .64, -.16), (.48, 1.16, .17), .0050, T(26000)), None, 'shirt', 7.)
    v = PARTS[-1]['v']; PARTS[-1]['col'] = lin('#F3E6CD') * (1 + .03 * noise(v, 20) - .05 * ss(.8, .7, v[:, 1]))[:, None]
    print('yoke'); add('yoke', 'suede', mesh(f_yoke, (-.24, .91, -.16), (.24, 1.16, .17), .0036, T(15000)), flat('#6E2A10', .16, 26), 'shirt', 6.)
    v, t, n = mesh(f_cuff, (.33, .69, -.08), (.52, .85, .08), .003, T(3000))
    for s in (1, -1): add('cuff', 'suede', (v * [s, 1, 1], t if s > 0 else t[:, ::-1], n * [s, 1, 1]), flat('#6E2A10', .16, 26), 'shirt', 6.)
    print('jeans'); add('jeans', 'denim', mesh(f_jeans, (-.22, .05, -.16), (.22, .73, .15), .0046, T(24000)), None, 'jeans', 6.5)
    v = PARTS[-1]['v']; q_ = abx(v); fade = .8 * np.exp(-((q_[:, 0] - .1) / .05) ** 2 - ((v[:, 1] - .46) / .14) ** 2) * (v[:, 2] > 0) + .45 * np.exp(-((v[:, 1] - .36) / .05) ** 2) * (v[:, 2] > 0) + .4 * np.exp(-((v[:, 1] - .62) / .05) ** 2) * (v[:, 2] < -.05) + .5 * ss(.075, .064, v[:, 1])
    PARTS[-1]['col'] = mix(np.tile(lin('#22345C'), (len(v), 1)), lin('#7C9BCB'), np.clip(fade * .62 + .06 * noise(v, 34), 0, 1)[:, None])
    print('belt'); add('belt', 'leather', mesh(f_belt, (-.2, .67, -.16), (.2, .73, .15), .0034, T(5000)), flat('#4B2412', .15, 24), 'hips', 6.)
    print('boots')
    for f, nm, col, k in ((f_upper, 'boots', flat('#5D2C14', .16, 22), 9000), (f_sole, 'soles', flat('#22130C', .1, 30), 3000)):
        v, t, n = mesh(f, (.03, -.005, -.11), (.2, .21, .22), .0032, T(k))
        for s in (1, -1): add(nm, 'boot' if nm == 'boots' else 'sole', (v * [s, 1, 1], t if s > 0 else t[:, ::-1], n * [s, 1, 1]), col, 'boot', 6.)

    # ---- collar: stands, folds over, ends in two points ----
    print('collar')
    th = np.linspace(.40, 2 * np.pi - .40, 72); G = []
    f_out = lambda p: smin(f_shirt0(p) - .010, f_neck(p) - .010, .01)
    for a in th:
        fr = max(np.cos(a), 0); near = min(a - .40, 2 * np.pi - .40 - a); pt = np.exp(-(near / .42) ** 2); d = V(np.sin(a), 0, np.cos(a) * .96); y0 = 1.092 - .034 * fr
        L = .046 + .052 * pt; row = [d * .080 + V(0, y0, -.004), d * .083 + V(0, y0 + .022, -.004), d * .0855 + V(0, y0 + .040, -.004), d * .0905 + V(0, y0 + .046, -.004), d * .096 + V(0, y0 + .041, -.004)]
        for s in np.linspace(.2, 1, 9):
            sw = V(np.sign(np.sin(a)) * .018 * pt * s, 0, 0); row.append(d * (.096 + .62 * L * s) + sw + V(0, y0 + .041 - .80 * L * s, -.004))
        G.append(row)
    G = np.array(G); g = G[:, 4:].reshape(-1, 3)
    for _ in range(12): dd = f_out(g); g += grad(f_out, g) * np.maximum(.004 - dd, 0)[:, None]
    G[:, 4:] = g.reshape(G[:, 4:].shape); add('collar', 'suede', shell(G, .0062), flat('#792F13', .16, 26), 'collar', 6.)
    cn = vnormals(*(lambda a, b: (a, b))(G.reshape(-1, 3), np.array([[i * 14 + j, (i + 1) * 14 + j, (i + 1) * 14 + j + 1] for i in range(71) for j in range(13)]))).reshape(G.shape)
    if (cn[36, 8] @ V(0, .3, -1)) < 0: cn = -cn
    gold = []; edge = lambda j, k0, k1: np.vstack([G[k0:k1, j]])
    path = np.vstack([G[1, 5:12], G[1:-1, 12], G[-2, 11:4:-1]]); pn = np.vstack([cn[1, 5:12], cn[1:-1, 12], cn[-2, 11:4:-1]]); gold += stitches(path + pn * .0036, pn, .0105, .0036, .001)

    # ---- yoke piping and fringe ----
    print('fringe'); suede = lambda p: f_shirt0(p) - .0075
    def around(x, back): return V(x, float(yoke_y(np.array([x]), np.array([-1. if back else 1.]))[0]), 0)
    pipe, fr = [], []
    for back, xs in ((0, np.linspace(.043, .176, 24)), (0, np.linspace(-.176, -.043, 24)), (1, np.linspace(-.176, .176, 50))):
        P = np.array([around(x, back) for x in xs]); D = np.tile(V(0, 0, -1 if back else 1), (len(xs), 1)); S = cast(suede, P, D, .3); N = grad(suede, S)
        pipe.append(tube(S + N * .0012, .0046, 7)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]
        for s in np.arange(.006, L[-1], .0098):
            c = np.array([np.interp(s, L, S[:, i]) for i in range(3)]); n = norm(np.array([np.interp(s, L, N[:, i]) for i in range(3)])); n = norm(n * [1, .0, 1]); ln = rng.uniform(.102, .122); path = []; tx = np.cross(V(0, 1, 0), n)
            lean = rng.normal(0, .05); g = c.copy()
            for k in range(8):
                u = k / 7; g = c + V(0, -ln * u - .001, 0) + tx * lean * ln * u * u
                for _ in range(5): dd = f_shirt(g[None])[0]; g = g + n * max(.0075 + .003 * u - dd, 0)
                path.append(g)
            path = np.array(path); T_, N_, B_ = frames(path); w = .0036 * np.array([1, 1.05, 1.08, 1.1, 1.1, 1.08, 1.0, .55]); r0 = []
            for k in range(8): r0 += [path[k] + tx * w[k] + n * .0011, path[k] - tx * w[k] + n * .0011, path[k] - tx * w[k] - n * .0011, path[k] + tx * w[k] - n * .0011]
            t = [[a * 4 + b, (a + 1) * 4 + b, (a + 1) * 4 + (b + 1) % 4] for a in range(7) for b in range(4)] + [[a * 4 + b, (a + 1) * 4 + (b + 1) % 4, a * 4 + (b + 1) % 4] for a in range(7) for b in range(4)] + [[28, 29, 30], [28, 30, 31]]
            r0 = np.array(r0); t = np.array(t); nn = vnormals(r0, t); mid = np.repeat(path, 4, 0)
            if ((r0 - mid) * nn).sum() < 0: t = t[:, ::-1]; nn = -nn
            fr.append((r0, t, nn, np.repeat(np.linspace(0, 1, 8), 4), rng.uniform(.82, 1.15)))
    add('piping', 'thread', merge(pipe), lin('#D9962E'), 'shirt')
    g = merge([f[:3] for f in fr]); tip = np.concatenate([f[3] for f in fr]); sh = np.concatenate([np.full(len(f[0]), f[4]) for f in fr])
    add('fringe', 'suede', g, None, 'fringe', 6., dict(tip=tip)); PARTS[-1]['col'] = lin('#C9782F') * (sh * mix(.72, 1.06, tip))[:, None]
    for a, b in ((.048, .172), (-.172, -.048)):
        xs = np.linspace(a, b, 30); P = np.array([around(x, 0) + V(0, .011, 0) for x in xs]); S = cast(suede, P, np.tile(V(0, 0, 1.), (30, 1)), .3); gold += stitches(S, grad(suede, S), .0105, .0036, .001)
    xs = np.linspace(-.17, .17, 60); P = np.array([around(x, 1) + V(0, .011, 0) for x in xs]); S = cast(suede, P, np.tile(V(0, 0, -1.), (60, 1)), .3); gold += stitches(S, grad(suede, S), .0105, .0036, .001)
    for s in (1, -1):
        ys = np.linspace(.965, 1.045, 16); P = np.column_stack([s * (.047 + np.maximum(ys - .955, 0) * .16), ys, 0 * ys]); S = cast(suede, P, np.tile(V(0, 0, 1.), (16, 1)), .3); gold += stitches(S, grad(suede, S), .0105, .0036, .001)
        for al in (.326, .378):
            a = np.linspace(0, 2 * np.pi, 40); o = SH + AD * al; dr = np.cos(a)[:, None] * HZ + np.sin(a)[:, None] * HN; S = cast(f_cuff, np.tile(o, (40, 1)), dr, .15); N = dr * side(s); gold += stitches(S * side(s), N, .0115, .0036, .001)
    # ---- brass: shirt studs, cuff snaps, buckle, rivets ----
    print('metal'); brass = []
    def stud(c, n, r=.0092):
        t = norm(np.cross(n, V(0, 1, .01))); A = [t, np.cross(n, t), n]; brass.append(ball(c, (r, r, r * .42), A, 18, 9)); a = np.linspace(0, 2 * np.pi, 19)[:-1]
        brass.append(tube(c + r * .82 * (np.cos(a)[:, None] * t + np.sin(a)[:, None] * A[1]) + n * r * .26, r * .17, 6, closed=True))
    for y in (1.012, .956, .900, .844, .788): c = cast(f_shirt, V(0, y, 0), V(0, 0, 1), .3)[0]; stud(c + V(0, 0, .001), grad(f_shirt, c[None])[0])
    for s in (1, -1):
        for dz in (.35,): d = norm(HN * np.cos(dz) + HZ * np.sin(dz)); c = cast(f_cuff, SH + AD * .352, d, .15)[0]; stud(c * side(s), d * side(s), .0078)
    bc = cast(f_belt, V(0, .700, 0), V(0, 0, 1), .3)[0]
    def f_buckle(p):
        q = p - bc - V(0, 0, .0045); plate = box(q, 0, (.037, .0265, .0040), .0038) ; plate = np.maximum(plate, np.hypot(np.maximum(np.abs(q[:, 0]) - .022, 0), np.maximum(np.abs(q[:, 1]) - .012, 0)) - .0148)
        rim = np.abs(np.hypot(np.maximum(np.abs(q[:, 0]) - .022, 0), np.maximum(np.abs(q[:, 1]) - .012, 0)) - .0125); d = smin(plate, np.hypot(rim, q[:, 2] - .004) - .0022, .001)
        m = np.column_stack([np.abs(q[:, 0]), q[:, 1], q[:, 2] - .0042]); M = chain(m, [(.0150, -.0095, 0), (.0135, .003, 0), (.0095, .0072, 0), (.0045, .0040, 0), (0, -.0030, 0)], [.0044, .0046, .0046, .0042, .0036])
        return smin(d, M, .0008)
    add('buckle', 'brass', mesh(f_buckle, bc - V(.045, .034, .008), bc + V(.045, .034, .016), .0011, T(5000), .0008), lin('#E2A83C'), 'hips')
    # ---- jeans detail: pockets, seams, loops ----
    cu = lin('#C98A3C'); dst = []; legs = lambda p: f_jeans(p)
    def onleg(P, D): S = cast(legs, P, D, .3); return S, grad(legs, S, .004)
    for s in (1, -1):
        a = np.linspace(0, 1, 18); x = s * mix(.062, .142, a); y = .682 - .052 * np.sin(a * np.pi / 2) ** 1.5; S, N = onleg(np.column_stack([x, y, 0 * x]), np.tile(V(0, 0, 1.), (18, 1))); dst += stitches(S, N, .0098, .0034, .0009); S2, N2 = onleg(np.column_stack([x, y - .009, 0 * x]), np.tile(V(0, 0, 1.), (18, 1))); dst += stitches(S2, N2, .0098, .0034, .0009)
        o = np.array([(-.034, .036), (.034, .036), (.032, -.024), (0, -.042), (-.032, -.024), (-.034, .036)]); pp = np.vstack([np.linspace(o[i], o[i + 1], 14) for i in range(5)])
        P = np.column_stack([s * .078 + pp[:, 0], .622 + pp[:, 1], 0 * pp[:, 0]]); S, N = onleg(P, np.tile(V(0, 0, -1.), (len(P), 1))); dst += stitches(S, N, .0098, .0034, .0009)
        for off in (.004, -.004):
            y = np.linspace(.60, .10, 80); P = np.column_stack([np.full(80, s * .1), y, np.full(80, off)]); S, N = onleg(P, np.tile(V(s, 0, 0.), (80, 1))); dst += stitches(S, N, .0115, .0036, .0009)
        a = np.linspace(0, 2 * np.pi, 46); P = np.tile(V(s * .107, .083, 0), (46, 1)); S = cast(legs, P, np.column_stack([np.cos(a), 0 * a, np.sin(a)]), .105); N = grad(legs, S, .004); dst += stitches(S, N, .0110, .0036, .0009)
        for (x, y) in ((.062, .680), (.140, .632)): S, N = onleg(V(s * x, y, 0)[None], V(0, 0, 1)[None]); brass.append(ball(S[0] + N[0] * .001, (.0042, .0042, .002), [norm(np.cross(V(0, 1, 0), N[0])), V(0, 1, 0), N[0]], 10, 6))
    loops = []
    for a in (.62, -.62, 2.3, -2.3, np.pi):
        d = V(np.sin(a), 0, np.cos(a)); ys = np.array([.678, .680, .690, .700, .710, .7195, .721]); S = cast(f_belt, np.column_stack([0 * ys, np.clip(ys, .684, .716), 0 * ys]), np.tile(d, (7, 1)), .3); S[:, 1] = ys; S += d * np.array([-.013, .000, .0030, .0034, .0030, .000, -.013])[:, None]
        w = np.cross(V(0, 1, 0), d); loops.append(shell(np.stack([S - w * .0065, S - w * .0022, S + w * .0022, S + w * .0065]), .0034))
    add('loops', 'denim', merge(loops), lin('#31477A'), 'hips', 6.5); add('stitch', 'thread', merge(dst), cu, 'jeans')
    # belt stitching and boot embroidery
    bst = []
    for y in (.6865, .7135): a = np.linspace(0, 2 * np.pi, 120); D = np.column_stack([np.sin(a), 0 * a, np.cos(a)]); S = cast(f_belt, np.tile(V(0, y, 0), (120, 1)), D, .3); bst += stitches(S, D, .0108, .0036, .0009)
    add('beltStitch', 'thread', merge(bst), cu, 'hips'); bt = []
    def boot_pt(x, z):
        c, s_ = np.cos(.10), np.sin(.10); X = x * c + z * s_ + .108; Z = -x * s_ + z * c; return np.column_stack([X, 0 * X, Z])
    for off in (0, .010):
        a = np.linspace(-1, 1, 40); P = boot_pt(a * .046, .118 - off - .030 * a * a); S = cast(f_upper, P, np.tile(V(0, 1., 0), (40, 1)), .17); bt += stitches(S, grad(f_upper, S), .0088, .0032, .0009)
    for k in range(3):
        a = np.linspace(-1, 1, 24); P = boot_pt(a * .020, .080 - .013 * k - .018 * (1 - np.abs(a)) ** 1.0 + .0); S = cast(f_upper, P, np.tile(V(0, 1., 0), (24, 1)), .17); bt += stitches(S, grad(f_upper, S), .0082, .003, .0009)
    a = np.linspace(0, 2 * np.pi, 90)[:-1]; z = np.where(np.cos(a) > 0, .06 + .128 * np.cos(a), .06 + .128 * np.cos(a)); x = np.sin(a) * .052; ww = [boot_pt(np.array([xx]), np.array([zz]))[0] for xx, zz in zip(x, z)]
    v, t, n = merge(bt)
    for s in (1, -1): add('bootStitch', 'thread', (v * [s, 1, 1], t if s > 0 else t[:, ::-1], n * [s, 1, 1]), lin('#D9A04A'), 'boot')
    add('goldStitch', 'thread', merge(gold), lin('#E0A544'), 'shirtsoft'); add('brass', 'brass', merge(brass), lin('#E2A83C'), 'near')

    # ---- eyes ----
    print('eyes')
    for s in (1, -1):
        c = EYE * side(s); nu, nv = 40, 26; yaw = .26 * s; R = np.array([[np.cos(yaw), 0, -np.sin(yaw)], [0, 1, 0], [np.sin(yaw), 0, np.cos(yaw)]])
        u = np.linspace(0, 2 * np.pi, nu + 1)[:-1]; w = np.linspace(0, 1.75, nv); S = np.array([[np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)] for b in w for a in u])
        v = (S * ER) @ R + c; n = norm((S / ER) @ R); t = np.array([[i * nu + j, (i + 1) * nu + j, (i + 1) * nu + (j + 1) % nu] for i in range(nv - 1) for j in range(nu)] + [[i * nu + j, (i + 1) * nu + (j + 1) % nu, i * nu + (j + 1) % nu] for i in range(1, nv - 1) for j in range(nu)])
        r2 = np.minimum(w / 1.75, 1); UV = np.array([[.5 + .5 * np.sin(b) * np.cos(a), .5 - .5 * np.sin(b) * np.sin(a)] for b in w for a in u]); add('eye' + ('L' if s > 0 else 'R'), 'eye' + ('L' if s > 0 else 'R'), (v, t, n), lin('#FFFFFF'), 'headhard', None, dict(uv=UV))
        cs = 1.035; add('cornea', 'cornea', ((S[:14 * nu] * ER * cs) @ R + c, t[t.max(1) < 14 * nu], n[:14 * nu]), lin('#FFFFFF'), 'headhard')
        # lids: a skin-thick shell over the eyeball that can slide shut
        def lid(open_, up, th=.0052, m=26, k=12):
            out = []; edge = []
            for i in range(m + 1):
                a = i / m * np.pi; X = -np.cos(a) * 1.0; row = []; hh = np.sin(a) ** .9
                y_edge = open_ + (-.10 if up else .05) * (1 - hh); y0 = 1.02 * up - .0 if up else -1.02
                for j in range(k + 1):
                    f = j / k; yy = mix(1. if up else -1., y_edge, f); cx = X * np.sqrt(max(1 - yy * yy * .98, .0)); zz = np.sqrt(max(1 - cx * cx - yy * yy, 0)); row.append(((cx, yy, zz) * (ER + th)))
                out.append(row)
            return np.array(out) @ R + c
        def lidmesh(G, Gs):
            thk = .0066; v, t, n = shell(G, thk); T2 = [shell(g_, thk) for g_ in Gs]; mid = G.mean((0, 1)) - (c - V(0, 0, .02))
            if ((v[:G.shape[0] * G.shape[1]] - c) * n[:G.shape[0] * G.shape[1]]).sum() < 0: t = t[:, ::-1]; n = -n; T2 = [(a_, b_, -c_) for a_, b_, c_ in T2]
            return (v, t, n), dict(mv=[a_ - v for a_, _, _ in T2], mn=[c_ - n for _, _, c_ in T2])
        up, ups = lid(.40, 1), [lid(k_, 1) for k_ in (.0, -.40, -.80)]; g, x = lidmesh(up, ups)
        lidc = lambda v_, s=s: mix(lin('#EC8FF2'), lin('#FFC4FA'), ss(.2, .9, (v_[:, 1] - 1.507) / .07)[:, None]); add('lid', 'lid', g, lidc, 'headhard', 7., x)
        for G0, G1s, r in ((up[:, -1], [g_[:, -1] for g_ in ups], .0040),):
            d = norm(G0 - c) * .0022; tb = tube(G0 + d, np.r_[.0015, np.full(len(G0) - 2, r), .0015], 7); tbs = [tube(G1 + norm(G1 - c) * .0022, np.r_[.0015, np.full(len(G0) - 2, r), .0015], 7) for G1 in G1s]; add('lash', 'lash', tb, lin('#1B1016'), 'headhard', None, dict(mv=[b_[0] - tb[0] for b_ in tbs], mn=[b_[2] - tb[2] for b_ in tbs]))
        a = np.linspace(0, 2 * np.pi, 49)[:-1]; bb = np.linspace(.5, 2.2, 90); ring = []
        for a0 in a:
            M_ = (np.column_stack([np.sin(bb) * np.cos(a0), np.sin(bb) * np.sin(a0), np.cos(bb)]) * (ER + .0012)) @ R + c; ins = np.nonzero(f_head(M_) < 0)[0]; ring.append(M_[ins[0]] if len(ins) else M_[-1])
        ring = np.array(ring); ring = sum(np.roll(ring, k, 0) for k in (-1, 0, 1)) / 3; add('liner', 'lash', tube(ring + norm(ring - c) * .0006, .0034, 7, closed=True), lin('#1B1016'), 'headhard')

    # ---- zipper mouth ----
    print('zipper'); HW = .103; Y = 1.337; fh = lambda p: f_head(p); teeth, tape = [], []
    def face(x, y): S = cast(fh, V(x, y, 0), V(0, 0, 1), .4)[0]; return S, norm(V(1, 0, .9) * grad(fh, S[None], .02)[0])
    xs = np.linspace(-HW, HW, 27); top = []
    for x in np.linspace(-HW - .004, HW + .004, 40):
        S, N = face(x, Y); S = S + N * .0025; e = ss(HW + .005, HW - .010, abs(x)); top.append([S + V(0, dy * (.35 + .65 * e), 0) - N * (.0022 if abs(dy) > .017 else 0) for dy in (-.0205, -.0180, -.009, 0, .009, .0180, .0205)])
    add('tape', 'tape', shell(np.array(top), .003), lin('#2B2630'), 'headhard')
    for i, x in enumerate(xs[:-1]):
        S, N = face(x + HW / 27, Y); u = 1 if i % 2 else -1; tx = norm(np.cross(V(0, 1, 0), N)); c = S + N * .0058 + V(0, u * .0056, 0)
        A = np.array([tx, V(0, 1, 0), N]); q0 = np.array([(a, b, d) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)], float); fb = lambda p, c=c, A=A: box((p - c) @ A.T, 0, (.0032, .0074, .0030), .0011)
        g = q0 * [.0032, .0074, .0030]; o = [];
        for sc, dz in ((1.0, -.003), (1.0, .0016), (.72, .0032)): o.append(np.array([(-.0034 * sc, -.0098 * (sc * .5 + .5), dz), (.0034 * sc, -.0098 * (sc * .5 + .5), dz), (.0034 * sc, .0098 * (sc * .5 + .5), dz), (-.0034 * sc, .0098 * (sc * .5 + .5), dz)]))
        o = np.vstack(o); t = []
        for r in (0, 4):
            for k in range(4): l = (k + 1) % 4; t += [[r + k, r + l, r + 4 + l], [r + k, r + 4 + l, r + 4 + k]]
        t += [[8, 9, 10], [8, 10, 11]]; t = np.array(t); vv = o[t].reshape(-1, 3); fn = norm(np.cross(vv[1::3] - vv[::3], vv[2::3] - vv[::3])); teeth.append((vv @ A + c, np.arange(len(vv)).reshape(-1, 3), np.repeat(fn, 3, 0) @ A))
    S, N = face(.088, Y); tx = norm(np.cross(V(0, 1, 0), N)); A = np.array([tx, V(0, 1, 0), N]); o = S + N * .010
    def f_slide(p):
        q = (p - o) @ A.T; d = box(q, 0, (.0185, .0175, .0064), .0050); d = smax(d, -box(q, V(0, 0, 0), (.03, .0125, .0022), .001), .001); br = chain(q, [(-.006, 0, .005), (-.004, 0, .0115), (.007, 0, .0115), (.009, 0, .005)], [.0034] * 4); return smin(d, br, .002)
    add('teeth', 'steel', merge(teeth), lin('#EDEFF2'), 'headhard'); add('slider', 'steel', mesh(f_slide, o - .026, o + .026, .0011, T(2600), .0008), lin('#C4C7CE'), 'headhard')
    def f_pull(p):
        q = (p - o) @ A.T - V(.004, 0, .0105); ring = np.hypot(np.hypot(q[:, 0], np.maximum(np.abs(q[:, 1] + .006) - .004, 0)) - .0068, q[:, 2]) - .0021; pl = box(q, V(0, -.031, 0), (.0098 , .0185, .0024), .0022); pl = smax(pl, -(np.hypot(q[:, 0], np.maximum(np.abs(q[:, 1] + .038) - .004, 0)) - .0046), .0012); return smin(ring, pl, .002)
    add('pull', 'steel', mesh(f_pull, o - V(.03, .07, .02), o + V(.03, .02, .035), .0011, T(2600), .0008), lin('#D3D6DB'), 'pull')

    # ---- hair: 1,000-odd tapered locks grown from guide curves ----
    print('hair'); C = V(0, 1.56, 0); f_h = lambda p: f_head(p); locks = []; hr = np.random.default_rng(16)
    guides = []
    rows = 23
    for i in range(rows):
        u = i / (rows - 1); a = np.radians(mix(168, 57, u)); wid = mix(.030, .066, ss(0, .35, u)) * mix(1, .92, ss(.75, 1, u))
        for x in np.linspace(-wid, wid, 5 if 1 < i < rows - 1 else 3) + hr.normal(0, .005, 5 if 1 < i < rows - 1 else 3):
            aa = a + hr.normal(0, .03); d = norm(V(x * 4.2, np.sin(aa), np.cos(aa))); r = cast(f_h, C, d, .45)[0]; n = grad(f_h, r[None], .02)[0]
            back, front = ss(.32, .05, u), ss(.62, .95, u); mid = 1 - max(back, front); side_ = x / wid
            g = back * V(.05 + side_ * .2, .62, -.78) + mid * V(.10 + .30 * (1 - u) + side_ * .10, 1.0, mix(-.42, .30, u)) + front * V(-.50 + side_ * .20, .52, .62)
            g = norm(g + n * .35 + hr.normal(0, .09, 3)); ln = back * .115 + mid * mix(.185, .165, u) + front * mix(.215, .275, hr.uniform()); ln *= hr.uniform(.84, 1.14)
            bend = back * V(0, -.35, -.25) + mid * V(-.05, -.18, .12) + front * V(-.40, -1.50, -.06); guides.append((r, g, bend, ln, front, u))
    guides_n = len(guides)
    for r, g, bend, ln, front, u in guides:
        m = 6 if lite else 9; s = np.linspace(0, 1, m); P = r - norm(r - C) * .006 + g * (ln * s)[:, None] + bend * (ln * s ** 2 * .75)[:, None]
        for it in range(14): d = f_h(P); lift = mix(.004, .016, s) ; P[1:] += (grad(f_h, P, .01) * np.maximum(lift - d, 0)[:, None])[1:]
        T_, N_, B_ = frames(P); K = 4 if lite else 11; ph = hr.uniform(0, 6.28)
        for k in range(K):
            a = ph + k * 2.4; rad = .0185 * np.sqrt((k + .5) / K); L = hr.uniform(.78, 1.0) if k else 1.05; end = np.clip(s * L, 0, 1); Q = np.array([np.interp(end, s, P[:, i]) for i in range(3)]).T
            spread = rad * (1 - .15 * s) * np.clip(1.25 - s ** 1.6, .10, 1)[:]; off = (np.cos(a) * N_ + np.sin(a) * B_) * spread[:, None]; wob = .0022 * np.sin(s * 7 + a)[:, None] * N_ * s[:, None]; Q = Q + off + wob
            for it in range(4): d = f_h(Q); Q[2:] += (grad(f_h, Q, .01) * np.maximum(.0035 - d, 0)[:, None])[2:]
            w = (.0150 if lite else .0088) * hr.uniform(.8, 1.2) * np.clip((1 - s ** 2.2), .03, 1) * np.clip(.55 + s * 3, 0, 1); geo = tube(Q, w, 4, .55, caps=False); shade = hr.uniform(.75, 1.35); locks.append((geo, np.repeat(s, 4), shade, front))
    g = merge([l[0] for l in locks]); s = np.concatenate([l[1] for l in locks]); sh = np.concatenate([np.full(len(l[0][0]), l[2]) for l in locks])
    add('hair', 'hair', g, None, 'hair', None, dict(tip=s, uv=np.column_stack([np.tile(np.arange(4) / 4, len(s) // 4) * .06, s * .5]))); PARTS[-1]['col'] = lin('#25232B') * (sh * mix(.42, 1.25, s))[:, None]
    # shaved fade on the scalp around the hair line
    H = PARTS[0]; from scipy.spatial import cKDTree
    d, _ = cKDTree(np.array([g_[0] for g_ in guides])).query(H['v']); fade = ss(.034, .006, d) * .93; H['col'] = mix(H['col'], lin('#3A2A28'), fade[:, None])
    if lite: PARTS[:] = [p for p in PARTS if p['name'] not in ('stitch', 'beltStitch', 'bootStitch', 'goldStitch', 'nails')]
    print(guides_n, 'guides', len(locks), 'locks')
    return PARTS
