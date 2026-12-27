"""Géométrie pure (numpy) : contour du stade, tribunes, foule, ballon, filet. Unités : mètres."""
import numpy as np

# ---------- contour du stade : rectangle arrondi, décalé de d vers l'extérieur ----------
A0, B0, R0 = 42.0, 60.5, 20.0          # demi-largeur, demi-longueur, rayon au 1er rang
SEGS = [                                # (type, nb de blocs)
    ('E', 5), ('NE', 2), ('N', 3), ('NW', 2), ('W', 5), ('SW', 2), ('S', 3), ('SE', 2)]

def seg_eval(seg, s, d):
    """Point et normale sortante sur un segment, s dans [0,1], sens trigonométrique."""
    s = np.asarray(s, float); d = np.asarray(d, float)
    hx, hy = A0 - R0, B0 - R0
    r = R0 + d
    o = np.ones_like(s)
    if seg == 'E': return np.stack([(hx + r) * o, -hy + 2 * hy * s], -1), np.stack([o, 0 * o], -1)
    if seg == 'W': return np.stack([-(hx + r) * o, hy - 2 * hy * s], -1), np.stack([-o, 0 * o], -1)
    if seg == 'N': return np.stack([hx - 2 * hx * s, (hy + r) * o], -1), np.stack([0 * o, o], -1)
    if seg == 'S': return np.stack([-hx + 2 * hx * s, -(hy + r) * o], -1), np.stack([0 * o, -o], -1)
    a0, cx, cy = {'NE': (0, hx, hy), 'NW': (np.pi / 2, -hx, hy), 'SW': (np.pi, -hx, -hy), 'SE': (1.5 * np.pi, hx, -hy)}[seg]
    a = a0 + s * np.pi / 2
    n = np.stack([np.cos(a), np.sin(a)], -1)
    return np.array([cx, cy]) + (r * n.T).T if np.ndim(r) == 0 else np.array([cx, cy]) + n * r[..., None], n

def seg_len(seg, d):
    if seg in 'EW': return 2 * (B0 - R0)
    if seg in 'NS': return 2 * (A0 - R0)
    return (R0 + d) * np.pi / 2

def ring(d, per=(20, 14)):
    """Contour fermé ; même paramétrage quel que soit d (permet de tendre des surfaces)."""
    P, N, U = [], [], []
    u = 0
    for seg, _ in SEGS:
        n = per[0] if len(seg) == 1 else per[1]
        s = np.arange(n) / n
        p, nn = seg_eval(seg, s, d)
        P.append(p); N.append(nn); U.append(u + s * seg_len(seg, 0)); u += seg_len(seg, 0)
    return np.concatenate(P), np.concatenate(N), np.concatenate(U), u

def sweep(profile, per=(20, 14)):
    """Profil [(d,z),...] balayé sur tout le contour. Renvoie sommets, quads, uv(m le long, m du profil)."""
    V, UV = [], []
    acc = 0; last = None
    for d, z in profile:
        p, _, u, tot = ring(d, per)
        V.append(np.column_stack([p, np.full(len(p), z)]))
        if last is not None: acc += np.hypot(d - last[0], z - last[1])
        last = (d, z)
        UV.append(np.column_stack([u, np.full(len(p), acc)]))
    n, m = len(V[0]), len(profile)
    V = np.concatenate(V)
    i = np.arange(n); j = (i + 1) % n
    F = np.concatenate([np.column_stack([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i]) for k in range(m - 1)])
    uv = np.concatenate(UV)[F]                      # par coin
    wrap = F[:, 1] % n == 0
    uv[wrap, 1, 0] = tot; uv[wrap, 2, 0] = tot
    return V, F, uv

# ---------- gradins ----------
LOW = dict(n=26, d0=0.0, z0=1.2, tread=0.80, rise=0.40)
UPP = dict(n=32, d0=17.8, z0=15.0, tread=0.78, rise=0.56)
ROOF = dict(din=5.0, zin=41.5, dout=48.0, zout=37.0)

def tier_profile(t):
    pr = [(t['d0'], t['z0'] - 1.1), (t['d0'], t['z0'])]
    for k in range(t['n']):
        d = t['d0'] + (k + 1) * t['tread']; z = t['z0'] + k * t['rise']
        pr += [(d, z), (d, z + t['rise'])]
    return pr

def seats(rng):
    """Toutes les places : position, angle, bloc, rang, étage, segment."""
    out = []
    block = 0
    for ti, t in enumerate((LOW, UPP)):
        block = 100 * (ti + 1)
        for seg, nb in SEGS:
            for b in range(nb):
                block += 1
                for k in range(t['n']):
                    d = t['d0'] + (k + .55) * t['tread']; z = t['z0'] + k * t['rise']
                    L = seg_len(seg, d) / nb
                    m = int((L - 1.3) / .52)
                    off = (np.arange(m) - (m - 1) / 2) * .52
                    s = (b + .5) / nb + off / seg_len(seg, d)
                    p, n = seg_eval(seg, s, d)
                    ang = np.arctan2(-n[:, 1], -n[:, 0])
                    out.append(np.column_stack([p, np.full(m, z), ang, np.full(m, block), np.full(m, k + 1), np.full(m, ti), s]))
    return np.concatenate(out)

def blocks():
    """Pour chaque bloc : numéro, segment, étage, contour 3D des sièges, place type."""
    res = []
    for ti, t in enumerate((LOW, UPP)):
        num = 100 * (ti + 1)
        for seg, nb in SEGS:
            for b in range(nb):
                num += 1
                s0, s1 = b / nb, (b + 1) / nb
                d0, d1 = t['d0'] + .2, t['d0'] + t['n'] * t['tread']
                z0, z1 = t['z0'] + .5, t['z0'] + t['n'] * t['rise'] + .5
                k = 6 if len(seg) == 2 else 1
                ss = np.linspace(s0, s1, k + 1)
                a, _ = seg_eval(seg, ss, d0); c, _ = seg_eval(seg, ss[::-1], d1)
                poly = np.concatenate([np.column_stack([a, np.full(k + 1, z0)]), np.column_stack([c, np.full(k + 1, z1)])])
                row = 14 if ti == 0 else 12
                d = t['d0'] + (row - .45) * t['tread']
                p, n = seg_eval(seg, np.array([(s0 + s1) / 2]), d)
                res.append(dict(num=num, seg=seg, tier=ti, poly=poly, row=row,
                                eye=np.array([p[0, 0], p[0, 1], t['z0'] + (row - 1) * t['rise'] + 1.28]), n=n[0]))
    return res

# ---------- silhouettes humaines par champ de distance ----------
def _capsule(P, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1)
    return np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)

def _ell(P, c, r):
    q = (P - np.array(c)) / np.array(r)
    k = np.linalg.norm(q, axis=-1)
    return (k - 1) * min(r)

def _smin(a, b, k=.05):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def _mesh(fn, lo, hi, step):
    from skimage.measure import marching_cubes
    ax = [np.arange(l, h, step) for l, h in zip(lo, hi)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    f = fn(P)
    if f.min() > 0: return np.zeros((0, 3)), np.zeros((0, 3), int)
    v, t, _, _ = marching_cubes(f, 0, spacing=(step,) * 3)
    return v + np.array(lo), t[:, ::-1]

def human(pose='stand', hat=0, step=.026, seed=0):
    """Renvoie [(sommets, triangles, matière)] ; regarde vers +X. Matières : skin, hair, top, pants, phone, scarf."""
    r = np.random.default_rng(seed)
    sit = pose.startswith('sit')
    hip = .52 if sit else .93
    sh = hip + .50
    lean = r.uniform(.0, .10) + (.08 if sit else 0)
    S = lambda x, y, z: (x, y, z)
    chest = (lean * .7, 0, sh - .14); neck = (lean, 0, sh + .06)
    head = (lean + .03, r.uniform(-.015, .015), sh + .235)
    arms = {}
    if pose in ('stand', 'sit'):
        for q in (-1, 1): arms[q] = [(lean, q * .19, sh - .02), (lean - .02, q * .27, sh - .30), (lean + .17, q * .20, sh - .47 if not sit else sh - .42)]
    if pose in ('clap', 'sitclap'):
        for q in (-1, 1): arms[q] = [(lean, q * .19, sh - .02), (lean + .10, q * .27, sh - .26), (lean + .32, q * .04, sh - .10)]
    if pose == 'up':
        for q in (-1, 1): arms[q] = [(lean, q * .20, sh), (lean + .06, q * .34, sh + .22), (lean + .04, q * .27, sh + .50)]
    if pose == 'fist':
        arms[1] = [(lean, .20, sh), (lean + .10, .30, sh + .23), (lean + .10, .24, sh + .50)]
        arms[-1] = [(lean, -.19, sh - .02), (lean - .02, -.29, sh - .28), (lean + .14, -.24, sh - .44)]
    if pose in ('phone', 'sitphone'):
        for q in (-1, 1): arms[q] = [(lean, q * .19, sh - .02), (lean + .20, q * .25, sh - .08), (lean + .36, q * .05, sh + .20)]
    if pose == 'scarf':
        for q in (-1, 1): arms[q] = [(lean, q * .20, sh), (lean + .06, q * .36, sh + .20), (lean + .05, q * .40, sh + .47)]
    def top(P):
        f = _smin(_ell(P, chest, (.135, .205, .24)), _ell(P, (lean * .3, 0, hip + .16), (.13, .175, .22)), .10)
        f = _smin(f, _capsule(P, (lean, -.15, sh), (lean, .15, sh), .075, .075), .06)
        for q in arms:
            a, b, c = arms[q]
            f = _smin(f, _capsule(P, a, b, .066, .052), .035); f = _smin(f, _capsule(P, b, c, .052, .040), .02)
        return f
    def skin(P):
        f = _ell(P, head, (.098, .078, .122)); f = _smin(f, _ell(P, (head[0] + .045, head[1], head[2] - .06), (.055, .05, .055)), .04)
        f = _smin(f, _capsule(P, neck, (head[0] - .02, 0, head[2] - .06), .055, .05), .03)
        for q in arms:
            b, c = np.array(arms[q][1]), np.array(arms[q][2]); e = c + (c - b) / np.linalg.norm(c - b) * .07
            u = (c - b) / np.linalg.norm(c - b); w = np.cross(u, (1., .2, 0)); w = w / (np.linalg.norm(w) + 1e-6)
            f = np.minimum(f, _capsule(P, c, c + u * .055, .030, .036))
            for i, l in enumerate((.050, .062, .058, .044)): f = _smin(f, _capsule(P, c + u * .07 + w * (i - 1.5) * .021, c + u * (.075 + l) + w * (i - 1.5) * .025, .0125, .0105), .008)
            f = _smin(f, _capsule(P, c + u * .03 + w * .03, c + u * .085 + w * .062, .014, .011), .008)
        return f
    def hair(P):
        up = .02 + (.012 if hat else 0)
        f = _ell(P, (head[0] - .018, head[1], head[2] + up), (.108, .090, .122 + (.004 if hat else 0)))
        cut = (head[2] + (.005 if hat else -.01)) - P[..., 2] + (P[..., 0] - head[0]) * (.15 if hat else .9) - (.0 if hat else .03)
        f = np.maximum(f, cut)
        if hat == 2: f = np.minimum(f, _ell(P, (head[0] - .02, 0, head[2] + .165), (.034, .034, .034)))
        return f
    def pants(P):
        f = 1e9
        for q in (-1, 1):
            if sit: j = [(0, q * .09, hip), (.42, q * .12, hip - .02), (.40, q * .12, .06)]
            else: j = [(0, q * .09, hip), (.02, q * .11, .48), (-.02, q * .12, .06)]
            f = np.minimum(f, _smin(_capsule(P, j[0], j[1], .085, .062), _capsule(P, j[1], j[2], .062, .045), .03))
            f = np.minimum(f, _capsule(P, (j[2][0], j[2][1], .045), (j[2][0] + .15, j[2][1], .035), .045, .035))
        return f
    zt = sh + .70
    def neckscarf(P):
        q = P - np.array([lean + .005, 0, sh + .085]); rr = np.linalg.norm(q[..., :2] * np.array([1, .92]), axis=-1)
        f = np.hypot(rr - .085, (q[..., 2] + q[..., 0] * .25) * .62) - .036
        return _smin(f, _capsule(P, (lean + .10, .04, sh + .05), (lean + .15, .06, sh - .30), .034, .040), .02)
    out = [(*_mesh(top, (-.32, -.55, hip - .12), (.55, .55, zt), step), 'top'),
           (*_mesh(skin, (-.32, -.55, hip - .1), (.60, .55, zt + .05), step * .8), 'skin'),
           (*_mesh(hair, (-.25, -.2, sh + .05), (.3, .2, sh + .50), step * .7), 'hair'),
           (*_mesh(pants, (-.25, -.3, -.03), (.65, .3, hip + .12), step * 1.3), 'pants')]
    if seed % 3 == 0: out.append((*_mesh(neckscarf, (-.25, -.25, sh - .4), (.35, .25, sh + .2), step * .8), 'scarf'))
    if seed % 4 == 1: out[0] = (*_mesh(lambda P: _smin(top(P), _ell(P, (lean - .10, 0, sh + .04), (.075, .12, .10)), .04), (-.32, -.55, hip - .12), (.55, .55, zt), step), 'top')
    box = lambda c, h: (np.array(c) + np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * np.array(h),
                        np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]]))
    if 'phone' in pose:
        c = np.array(arms[1][2]) + np.array([.055, -.05, .09])
        out.append((*box(c, (.005, .078, .038)), 'black'))
        out.append((*box(c - np.array([.0062, 0, 0]), (.0006, .072, .034)), 'phone'))
    if pose == 'scarf':
        y = np.linspace(-.62, .62, 26); z0 = arms[1][2][2] + .05
        zc = z0 - .06 * (1 - (y / .4) ** 2) * (np.abs(y) < .4) - np.clip(np.abs(y) - .4, 0, 1) * 1.5
        xo = lean + .05 + .015 * np.sin(y * 14)
        V = np.concatenate([np.column_stack([xo, y, zc]), np.column_stack([xo + .01, y, zc - .19])]); n = 26; i = np.arange(n - 1)
        out.append((V, np.concatenate([np.column_stack([i, i + 1, i + n + 1]), np.column_stack([i, i + n + 1, i + n])]), 'scarf'))
    return out

# ---------- ballon : icosaèdre tronqué, coutures creusées ----------
def ball(radius=.11, sub=6):
    ph = (1 + 5 ** .5) / 2
    ico = np.array([(s1, s2 * ph, 0) for s1 in (-1, 1) for s2 in (-1, 1)]); ico = np.concatenate([ico, ico[:, [2, 0, 1]], ico[:, [1, 2, 0]]])
    ico /= np.linalg.norm(ico[0])
    D = np.linalg.norm(ico[:, None] - ico[None], axis=-1); e = np.sort(np.unique(D.round(5)))[1]
    tri = [(i, j, k) for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12) if abs(D[i, j] - e) < .01 and abs(D[j, k] - e) < .01 and abs(D[i, k] - e) < .01]
    V, F = ico.copy(), np.array(tri)
    c = V[F].mean(1); nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fl = (nn * c).sum(1) < 0; F[fl] = F[fl][:, ::-1]
    hexn = c / np.linalg.norm(c, axis=1)[:, None]; hh = np.linalg.norm(c, axis=1)[0]
    ed = [(i, j) for i in range(12) for j in range(12) if i != j and abs(D[i, j] - e) < .01]
    tv = np.array([ico[i] + (ico[j] - ico[i]) / 3 for i, j in ed]); hp = max((tv @ ico[0]))
    for _ in range(sub):
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); U, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel()
        m = V[U].mean(1); m /= np.linalg.norm(m, axis=1)[:, None]; n0 = len(V); f = len(F)
        a, b, c_ = n0 + inv[:f], n0 + inv[f:2 * f], n0 + inv[2 * f:]
        V = np.concatenate([V, m]); F = np.concatenate([np.column_stack([F[:, 0], a, c_]), np.column_stack([F[:, 1], b, a]), np.column_stack([F[:, 2], c_, b]), np.column_stack([a, b, c_])])
    t = np.concatenate([hp / np.maximum(V @ ico.T, 1e-3), hh / np.maximum(V @ hexn.T, 1e-3)], 1)
    o = np.sort(t, 1); pent = (t.argmin(1) < 12).astype(float); gap = o[:, 1] - o[:, 0]
    g = np.clip(gap / .045, 0, 1); prof = 1 - (1 - g) ** 3
    return V * (radius * (.972 + .028 * prof))[:, None], F, pent, np.clip(gap / .012, 0, 1)

# ---------- filet : cordes, avec déformation sous l'impact ----------
def net_lines(cell=.12, dep=2.0, W=3.72, H=2.47, y0=52.5):
    L = []
    s = lambda a, b, n: np.linspace(a, b, n)
    xs = np.arange(-W, W + .01, cell); zs = np.arange(0.02, H + .01, cell); ds = np.arange(0, dep + .01, cell)
    n = 40
    for x in xs: L.append(np.column_stack([np.full(n * 2, x), np.r_[s(y0 + .06, y0 + dep, n), np.full(n, y0 + dep)], np.r_[np.full(n, H), s(H, .02, n)]]))
    for z in zs: L.append(np.column_stack([np.r_[np.full(n, -W), s(-W, W, n * 2), np.full(n, W)], np.r_[s(y0 + .06, y0 + dep, n), np.full(n * 2, y0 + dep), s(y0 + dep, y0 + .06, n)], np.full(n * 4, z)]))
    for d in ds: L.append(np.column_stack([np.r_[np.full(n, -W), s(-W, W, n * 2), np.full(n, W)], np.full(n * 4, y0 + max(d, .06)), np.r_[s(.02, H, n), np.full(n * 2, H), s(H, .02, n)]]))
    return L

def net_deform(P, hit, amp, y0=52.5, dep=2.0, H=2.47):
    """Creux du filet : amp en mètres au point d'impact ; léger ventre naturel au repos."""
    Q = P.copy()
    back = np.clip((P[:, 1] - y0) / dep, 0, 1) ** 2
    sag = np.sin(np.clip(P[:, 2] / H, 0, 1) * np.pi)
    Q[:, 1] += back * sag * .10
    top = P[:, 2] > H - .02
    Q[top, 2] -= .10 * np.sin(np.clip((P[top, 1] - y0) / dep, 0, 1) * np.pi)
    r2 = ((P[:, 0] - hit[0]) ** 2 + (P[:, 2] - hit[2]) ** 2)
    g = np.exp(-r2 / .32) * .72 + np.exp(-r2 / 1.7) * .28
    Q[:, 1] += back * amp * g
    Q[:, 2] += back * amp * .18 * g
    return Q
