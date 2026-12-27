# prolonge le masque de teinte jusqu'à l'ourlet du vêtement (il s'arrêtait en dents de scie)
import sys, json, numpy as np, cv2
from PIL import Image
src, out, ap, base = sys.argv[1:5]; D = json.load(open(base + '/gens.json')); BIN = open(base + '/gens-formes.json', 'rb').read()
import base64
BIN = BIN if BIN[:1] not in b'"[{' else base64.b64decode(json.loads(BIN) if BIN[:1] == b'"' else json.loads(BIN)[0] if BIN[:1] == b'[' else next(iter(json.loads(BIN).values())))
def lire(m):
    v, nt, p = m['v'], m['t'], m['o']; O = {}
    for k, ty, w, n in (('V', '<i2', 3, v), ('N', 'i1', 3, v), ('Uv', '<u2', 2, v), ('M', 'u1', 2, v), ('B', 'u1', 4, v), ('W', 'u1', 4, v), ('I', '<u2', 3, nt)):
        a = np.frombuffer(BIN, ty, w * n, p).reshape(-1, w); O[k] = a; p += a.nbytes; p += (4 - p % 4) % 4
    return O
im = np.array(Image.open(src).convert('RGBA')); H, W = im.shape[:2]; T = 512; av = []; HEMS = {4: .02, 5: .012, 12: .015}
for r in range(5):
    for c in range(0, 8, 2):
        t = im[r*T:(r+1)*T, c*T:(c+1)*T]; a = (t[..., 3] > 128).astype(np.uint8)
        if a.sum() < 2000: continue
        HEM = HEMS.get(r * 4 + c // 2, .085); G = lire(D['gens'][r * 4 + c // 2]['pres']); Z = np.full((T, T), -1, np.float32); uv = G['Uv'] / 65535 * [W, H]; uv = np.stack([uv[:, 0], H - uv[:, 1]], 1); uv -= [c * T, r * T]
        for tri in G['I']:
            if G['M'][tri[0], 0] == 0: cv2.fillConvexPoly(Z, np.round(uv[tri]).astype(np.int32), float(G['V'][tri, 2].mean() / 1e4))
        Z = np.where(Z < 0, cv2.dilate(Z, np.ones((5, 5), np.uint8)), Z); z0 = np.percentile(Z[(a > 0) & (Z > 0)], .7); lab = cv2.cvtColor(t[..., :3], cv2.COLOR_RGB2LAB).astype(np.float32); m = a.copy(); m0 = m.copy()
        for k in range(46):
            w = cv2.blur(m.astype(np.float32), (25, 25)); mu = cv2.blur(lab * m[..., None], (25, 25)) / np.maximum(w, 1e-4)[..., None]
            bord = (cv2.dilate(m, np.ones((3, 3), np.uint8)) > 0) & (m == 0); d = np.sqrt((((lab - mu) * [.55, 1.6, 1.6]) ** 2).sum(-1)); ok = bord & (d < 17) & ((Z > z0 - HEM) | (Z < 0)); n = int(ok.sum()); m[ok] = 1
            if not n: break
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); m = np.maximum(m * (Z > z0 - HEM), m0)
        g = (cv2.GaussianBlur(m.astype(np.float32), (3, 3), 0) * 255).round().astype(np.uint8)
        print(r * 4 + c // 2, 'bas %.2f' % z0, int(m0.sum()), '+', int(m.sum() - m0.sum())); v = t[..., :3].copy(); v[m0 > 0] = v[m0 > 0] // 2 + np.array([110, 0, 0], np.uint8); v[(m > 0) & (m0 == 0)] = [0, 255, 0]; av.append(v)
        t[..., 3] = np.maximum(t[..., 3], g)
while len(av) % 6: av.append(np.zeros((T, T, 3), np.uint8))
Image.fromarray(np.vstack([np.hstack(av[i:i+6]) for i in range(0, len(av), 6)])).resize((1536, 256 * (len(av) // 6))).save(ap)
Image.fromarray(im).save(out, quality=86, method=6, exact=True)
