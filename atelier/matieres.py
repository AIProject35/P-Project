"""Matières photographiées (Poly Haven, ambientCG, CC0) mises au format du site.   python matieres.py <dossier téléchargé> <assets>"""
import sys, zipfile, os
import numpy as np, cv2
S, O = sys.argv[1:3]; ecrire = lambda n, im, q=84: (cv2.imwrite(f'{O}/{n}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, q]), print(n, im.shape, os.path.getsize(f'{O}/{n}.webp') // 1024, 'Ko'))
def z(f, k): a = zipfile.ZipFile(f); return cv2.imdecode(np.frombuffer(a.read(next(q for q in a.namelist() if k in q and q.endswith('.jpg'))), np.uint8), 1)
im = cv2.imread(f'{S}/ciel_4k.hdr', -1).astype(np.float32); h = im.shape[0]; im = im[:int(h * .56)]; im = cv2.resize(im, (4096, int(4096 * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA); m = np.median(im); x = im / m * .5
x = x / (1 + x * .42); ecrire('ciel', np.uint8(np.clip(x, 0, 1) ** (1 / 2.2) * 255), 86)
for n, f in (('facade-a', 'Facade017'), ('facade-b', 'Facade012')): c, e = [z(f'{S}/fac/{f}.zip', k).astype(np.float32) / 255 for k in ('_Color', '_Emission')]; c, e = c ** 2.2, e ** 2.2; ecrire(n, np.uint8(np.clip(c * .05 + e * .95, 0, 1) ** (1 / 2.2) * 255), 82)
g = z(f'{S}/gra/Grass001.zip', '_Color').astype(np.float32); g = g / g.mean((0, 1)) * 128; ecrire('herbe', np.uint8(np.clip(g, 0, 255)), 80); ecrire('herbe-n', z(f'{S}/gra/Grass001.zip', '_NormalGL'), 82)
b = cv2.imread(f'{S}/beton.jpg').astype(np.float32); b = cv2.cvtColor(np.uint8(np.clip(b / b.mean() * 128, 0, 255)), cv2.COLOR_BGR2GRAY); ecrire('beton', b, 80)
t = cv2.imread(f'{S}/tissu.jpg'); ecrire('tissu', cv2.resize(t, (512, 512), interpolation=cv2.INTER_AREA), 84)
