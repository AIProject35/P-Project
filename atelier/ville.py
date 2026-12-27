"""La ville autour du stade : immeubles, rues, voitures, textures du sol.   python ville.py <assets>"""
import sys, math, json
import numpy as np, cv2
from rangement import ranger
from PIL import Image, ImageDraw
OUT = sys.argv[1]; rng = np.random.default_rng(3); R = 2300; px = 4096; k = px / (2 * R)
flou = lambda a, r: cv2.GaussianBlur(a.astype(np.float32), (0, 0), r); T = lambda p: ((np.asarray(p)[..., 0] + R) * k, (R - np.asarray(p)[..., 1]) * k)
graines = rng.uniform(-R, R, (34, 2)); graines = graines[np.linalg.norm(graines, axis=1) > 420]; th = rng.uniform(0, np.pi / 2, len(graines)); G = rng.uniform(62, 105, (len(graines), 2)); pres = lambda p: np.linalg.norm(p[:, None] - graines[None], axis=2).argmin(1); fleuve = lambda x: -760 + 190 * np.sin(x / 620 + .6) + .16 * x
B, rues = [], []
for i, (s, a, g) in enumerate(zip(graines, th, G)):
    M = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); nx, ny = int(900 / g[0]), int(900 / g[1])
    for ax in (0, 1):
        for q in range(-(nx, ny)[ax], (nx, ny)[ax] + 1):
            t = np.linspace(-900, 900, 260); l = np.column_stack([np.full(260, q * g[0]), t] if ax == 0 else [t, np.full(260, q * g[1])]) @ M.T + s; ok = (pres(l) == i) & (np.linalg.norm(l, axis=1) > 250) & (np.abs(l).max(1) < R)
            if ok.sum() > 6: rues.append((l[ok], 9 if q % 3 else 15))
    qx, qy = np.meshgrid(np.arange(-nx, nx), np.arange(-ny, ny)); cen = np.column_stack([(qx.ravel() + .5) * g[0], (qy.ravel() + .5) * g[1]]); w = cen @ M.T + s; ok = (pres(w) == i) & (np.linalg.norm(w, axis=1) > 300) & (np.abs(w).max(1) < R)
    for cc in cen[ok]:
        iw, ih = g[0] - 17, g[1] - 17; dp = rng.uniform(11, 15); base = rng.uniform(13, 27)
        if rng.random() < .07: continue
        for sd in range(4):
            L = iw if sd % 2 == 0 else ih - 2 * dp; m = max(1, int(L / rng.uniform(16, 27))); e = np.linspace(-L / 2, L / 2, m + 1)
            for u0, u1 in zip(e[:-1], e[1:]):
                if rng.random() < .05: continue
                mid, hw, o, sg = (u0 + u1) / 2, (u1 - u0) / 2 - .15, (ih if sd % 2 == 0 else iw) / 2 - dp / 2, 1 if sd < 2 else -1; c = np.array([mid, sg * o]) if sd % 2 == 0 else np.array([sg * o, mid]); hf = (hw, dp / 2) if sd % 2 == 0 else (dp / 2, hw); B.append((*(M @ (cc + c) + s), *hf, base + rng.normal(0, 2.4), a))
for c, n, h in (((560, 1150), 34, (70, 210)), ((-1250, 620), 14, (55, 120)), ((1300, -500), 12, (50, 110))):
    for p in rng.normal(c, 190, (n, 2)): B.append((*p, rng.uniform(11, 19), rng.uniform(11, 19), rng.uniform(*h), rng.uniform(0, 1.5)))
for a in np.arange(8) / 8 * 2 * np.pi + .3: t = np.linspace(246, R * 1.3, 220); l = np.column_stack([np.cos(a + .06 * np.sin(t / 400)) * t, np.sin(a + .06 * np.sin(t / 400)) * t]); rues.append((l[np.abs(l).max(1) < R], 24))
t = np.linspace(0, 2 * np.pi, 300); rues.append((np.column_stack([np.cos(t) * 252, np.sin(t) * 252]), 26))
B = np.array(B); B = B[(np.abs(B[:, 1] - fleuve(B[:, 0])) > 78) & (np.hypot(B[:, 0], B[:, 1]) > 285)]; mk = Image.new('L', (px, px)); dm = ImageDraw.Draw(mk)
for l, w in rues:
    if w >= 24: dm.line([tuple(q) for q in np.column_stack(T(l))], fill=255, width=int((w + 13) * k))
ma = np.array(mk); u, v = T(B[:, :2]); B = B[ma[np.clip(v, 0, px - 1).astype(int), np.clip(u, 0, px - 1).astype(int)] == 0]
route, lamp = Image.new('L', (px, px)), Image.new('L', (px, px)); dr, dl = ImageDraw.Draw(route), ImageDraw.Draw(lamp); V = []
for l, w in rues:
    dr.line([tuple(z) for z in np.column_stack(T(l))], fill=255, width=max(2, int(w * k))); seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(l, axis=0), axis=1))]
    if seg[-1] < 40: continue
    at = lambda tt: np.column_stack([np.interp(tt, seg, l[:, 0]), np.interp(tt, seg, l[:, 1])])
    for side in (-1, 1):
        tt = np.arange(8, seg[-1], 27.); p = at(tt); d = at(tt + 2) - at(tt - 2); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6
        for z in np.column_stack(T(p + side * np.column_stack([-d[:, 1], d[:, 0]]) * w * .36)): dl.ellipse([z[0] - 1.5, z[1] - 1.5, z[0] + 1.5, z[1] + 1.5], fill=255)
        e = np.arange(0, seg[-1] - 50, 100.) if w >= 15 else [0.]                                     # tronçons droits pour les voitures
        for t0 in e:
            t1 = min(seg[-1], t0 + 100 if w >= 15 else seg[-1]); p, q = at(np.array([t0, t1])); d = (q - p) / (np.linalg.norm(q - p) + 1e-6); o = side * np.array([d[1], -d[0]]) * w * .19
            for _ in range(rng.poisson((t1 - t0) / (17 if w >= 24 else 38 if w >= 15 else 120))): V.append((*(p + o), *(q + o)) if side > 0 else (*(q + o), *(p + o)))
rd, W = np.array(route) / 255., np.array(lamp) / 255.; halo = flou(W, 5) * 2.6 + flou(W, 16) * 1.3; E = np.stack([(W * 1.6 + halo * rd + halo * .16) * c for c in (1., .50, .17)], -1)
yy, xx = np.mgrid[0:px, 0:px]; X, Y = xx / k - R, R - yy / k; rv = np.abs(Y - fleuve(X)) < 58; E[rv] = 0
for bx in (-1300, -640, 60, 560, 1240): E[rv & (np.abs(X - bx) < 7)] = (.9, .5, .2)
sol = np.where(rd > .5, .030, .018)[..., None] * np.array([1., .98, 1.02]) + flou(rng.random((px, px)), 3)[..., None] * .006; sol[rv] = (.004, .006, .012); img = np.clip(sol + E * .42, 0, 1) ** (1 / 2.2); Image.fromarray(np.uint8(img * 255)).resize((2048, 2048), Image.LANCZOS).save(OUT + '/sol.webp', quality=82, method=6)
# le parvis, plus fin : dalles, allées, lampadaires, passants
n = 2048; S = 262.; kk = n / (2 * S); yy, xx = np.mgrid[0:n, 0:n]; X, Y = xx / kk - S, S - yy / kk; r = np.hypot(X, Y); a = np.arctan2(Y, X); lum = np.zeros((n, n), np.float32); H = []
for rr, nn in ((150, 60), (180, 76), (212, 92)):
    aa = np.arange(nn) / nn * 2 * np.pi; H += [(np.cos(q) * rr, np.sin(q) * rr) for q in aa]
for x, y in H: lum[int((S - y) * kk), int((x + S) * kk)] = 1
dalles = .034 + .010 * ((np.floor(X / 3) + np.floor(Y / 3)) % 2) + flou(rng.random((n, n)), 1.5) * .02; dalles *= np.where((np.abs(X % 3 - 1.5) > 1.42) | (np.abs(Y % 3 - 1.5) > 1.42), .55, 1); C = dalles[..., None] * np.array([1., .95, .93]); flaque = flou(lum, 4.2 * kk) * 2100
C += np.stack([flaque * dalles / .04 * c for c in (.20, .105, .042)], -1) * .9; pet = np.random.default_rng(5); q = 5200; rr, aa = pet.uniform(114, 240, q), pet.uniform(0, 2 * np.pi, q); u, v = ((np.cos(aa) * rr + S) * kk).astype(int), ((S - np.sin(aa) * rr) * kk).astype(int); C[v, u] = pet.uniform(.02, .30, (q, 1)) * np.array([1, .8, .7])
Image.fromarray(np.uint8(np.clip(C, 0, 1) ** (1 / 2.2) * 255)).save(OUT + '/parvis.webp', quality=82, method=6)
V = np.array(V); V = V[rng.permutation(len(V))[:5200]]; A = pet.uniform(0, 2 * np.pi, 760); Rr = pet.choice([165, 196, 230], 760) + pet.normal(0, 3, 760); ar = [np.column_stack([np.cos(A) * Rr, np.sin(A) * Rr])]
for _ in range(2600): l, w = rues[rng.integers(len(rues))]; ar.append(l[rng.integers(len(l))][None] + rng.normal(0, w * .42, (1, 2)))
ar = np.concatenate(ar); ar = ar[np.abs(ar[:, 1] - fleuve(ar[:, 0])) > 64]
D = [np.round(B * [5, 5, 20, 20, 20, 5000]).astype('<i2'), np.round(V * 5).astype('<i2'), np.round(ar * 5).astype('<i2'), np.round(np.array(H) * 5).astype('<i2')]; ranger(OUT + '/ville-formes.json', b''.join(d.tobytes() for d in D)); json.dump(dict(immeubles=len(B), voitures=len(V), arbres=len(ar), lampes=len(H)), open(OUT + '/ville.json', 'w')); print(len(B), len(V), len(ar), sum(d.nbytes for d in D) // 1024, 'Ko')
