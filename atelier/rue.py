"""Matières de la rue (ambientCG, CC0) rangées en une image chacune : rouge et vert = relief, bleu = clarté.   python -I rue.py <dossier des zips ouverts> <assets>"""
import sys, numpy as np
from PIL import Image
S, OUT = sys.argv[1:3]
for nom, sortie, n in (('Asphalt031', 'bitume', 1024), ('PavingStones128', 'pave', 1024), ('Bricks075A', 'brique', 512), ('Plaster001', 'enduit', 512)):
    o = lambda k: Image.open(f'{S}/{nom}/{nom}_1K-JPG_{k}.jpg').convert('RGB').resize((n, n), Image.LANCZOS); c = np.asarray(o('Color'), np.float32) / 255; N = np.asarray(o('NormalGL'), np.float32) / 255; l = (c ** 2.2) @ (.2126, .7152, .0722); print(nom, 'couleur moyenne', (c ** 2.2).mean((0, 1)).round(3), 'écart', l.std().round(3)); l = np.clip(l / l.mean() * .5, 0, 1)
    Image.fromarray(np.uint8(np.stack([N[..., 0], N[..., 1], l], -1) * 255 + .5)).save(f'{OUT}/{sortie}.webp', quality=80, method=6)
