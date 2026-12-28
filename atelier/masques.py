"""Sépare la couleur et le masque de gens.webp et arbres.webp (à lancer après gens.py et arbres.py).
Safari multiplie les couleurs par la transparence en ouvrant une image : là où le masque vaut 0, la couleur devient noire
(bras et genoux noirs sur iPhone). On livre donc une image opaque (couleur) et une image à part (masque).
   python masques.py <assets>     sorties : gens.webp, gens-m.webp, arbres.webp, arbres-m.webp"""
import os, sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R = sys.argv[1]
for nom, qc, qm in (('gens', 86, 60), ('arbres', 88, 75)):
    im = Image.open(f'{R}/{nom}.webp')
    if im.mode != 'RGBA': print(nom, 'déjà séparé'); continue
    a = np.array(im); im.close()
    Image.fromarray(a[..., 3]).convert('RGB').save(f'{R}/{nom}-m.webp', quality=qm, method=5)
    Image.fromarray(a[..., :3]).save(f'{R}/{nom}.webp', quality=qc, method=6)
    print(nom, os.path.getsize(f'{R}/{nom}.webp') // 1024, 'Ko, masque', os.path.getsize(f'{R}/{nom}-m.webp') // 1024, 'Ko')
