"""Terre vue de l'espace : cartes Solar System Scope (CC BY 4.0, d'après la NASA), rangées pour le site.   python -I terre.py <dossier des cartes> <assets>"""
import sys, numpy as np
from PIL import Image
S, OUT = sys.argv[1:3]; o = lambda n: Image.open(f'{S}/{n}').convert('RGB')
o('earth_night_4096.jpg').save(f'{OUT}/terre-nuit.webp', quality=82, method=6)
j = np.asarray(o('earth_day_4096.jpg').resize((2048, 1024), Image.LANCZOS)); Image.fromarray(j).save(f'{OUT}/terre-jour.webp', quality=78, method=6)
r = np.asarray(o('earth_bump_roughness_clouds_4096.jpg').resize((2048, 1024), Image.LANCZOS)); Image.fromarray(r).save(f'{OUT}/terre-relief.webp', quality=78, method=6)
