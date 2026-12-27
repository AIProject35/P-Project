"""Un joueur au repos, avec ses articulations, animé ensuite dans la carte graphique.   python joueur.py <assets>"""
import sys, os, json
import numpy as np
from rangement import ranger
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from geo import _smin, _ell, _capsule, _mesh
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def maillot(P):
    f = _smin(_ell(P, (0, 0, 1.29), (.118, .182, .235)), _ell(P, (0, 0, 1.04), (.112, .150, .17)), .10); f = _smin(f, _capsule(P, (-.01, -.15, 1.435), (-.01, .15, 1.435), .070, .070), .06)
    for q in (-1, 1): f = _smin(f, _capsule(P, (0, q * .185, 1.42), (0, q * .245, 1.235), .066, .070), .03)
    return f
def short(P):
    f = _ell(P, (0, 0, .945), (.122, .165, .125))
    for q in (-1, 1): f = _smin(f, _capsule(P, (0, q * .085, .90), (.005, q * .112, .665), .092, .100), .04)
    return f
def peau(P):
    f = _ell(P, (.035, 0, 1.685), (.098, .078, .122)); f = _smin(f, _ell(P, (.08, 0, 1.625), (.055, .05, .055)), .04); f = _smin(f, _capsule(P, (0, 0, 1.50), (.015, 0, 1.62), .055, .05), .03)
    for q in (-1, 1):
        f = np.minimum(f, _smin(_capsule(P, (0, q * .245, 1.235), (0, q * .272, 1.13), .046, .040), _capsule(P, (0, q * .272, 1.13), (.02, q * .300, .90), .042, .029), .02)); f = _smin(f, _ell(P, (.03, q * .305, .845), (.040, .022, .055)), .02)
        f = np.minimum(f, _smin(_capsule(P, (0, q * .110, .72), (.012, q * .115, .52), .074, .054), _capsule(P, (.012, q * .115, .52), (.0, q * .115, .42), .054, .052), .03))
    return f
def poil(P):
    f = _ell(P, (.017, 0, 1.707), (.108, .090, .124)); return np.maximum(f, 1.675 - P[..., 2] + (P[..., 0] - .035) * .9 - .03)
def bas(P):
    f = 1e9
    for q in (-1, 1): f = np.minimum(f, _smin(_capsule(P, (.005, q * .115, .44), (-.005, q * .115, .10), .056, .042), _ell(P, (-.028, q * .115, .335), (.045, .045, .10)), .03))
    return f
def pied(P):
    f = 1e9
    for q in (-1, 1): f = np.minimum(f, _smin(_ell(P, (-.01, q * .115, .06), (.062, .044, .050)), _capsule(P, (.02, q * .116, .045), (.165, q * .122, .034), .043, .034), .03))
    return np.maximum(f, .004 - P[..., 2])
def alleger(V, F, n):
    me = bpy.data.meshes.new('d'); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new('d', me); sc.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n / len(F)); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); v = np.array([q.co for q in me.vertices]); f = np.array([q.vertices for q in me.loop_triangles]); bpy.data.objects.remove(o); return v, f
P = [(maillot, 0, 460, .85, 1.62, .016), (peau, 1, 620, .35, 1.85, .013), (poil, 2, 130, 1.5, 1.9, .015), (short, 3, 260, .5, 1.12, .018), (bas, 4, 170, .02, .55, .014), (pied, 5, 130, -.02, .16, .011)]; V, F, M, n = [], [], [], 0
for f, m, t, z0, z1, h in P:
    v, q = alleger(*[np.asarray(a) for a in _mesh(f, (-.3, -.45, z0), (.35, .45, z1), h)], t); s = np.einsum('ij,ij->', v[q[:, 0]], np.cross(v[q[:, 1]], v[q[:, 2]])); q = q[:, ::-1] if s < 0 else q; V.append(v); F.append(q + n); M.append(np.full(len(v), m)); n += len(v)
V, F, M = np.concatenate(V), np.concatenate(F), np.concatenate(M); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
x, y, z = V.T; bras = ((M == 0) & (np.abs(y) > .15) & (z > 1.1)) | ((M == 1) & (np.abs(y) > .2) & (z > .75)); jambe = (z < 1.02) & ~bras & (M != 0); w1 = np.where(bras, np.where(M == 1, 1, ss(.165, .225, np.abs(y))), np.where(jambe, ss(1.0, .80, z) * np.where(M == 3, ss(0, .05, np.abs(y)), 1), 0)); w2 = np.where(bras, ss(1.17, 1.09, z), np.where(jambe, ss(.56, .47, z), 0))
O = np.column_stack([np.sign(y) * 100, np.where(bras, 2, np.where(jambe, 1, 0)), w1 * 120, w2 * 120]).round().astype(np.int8); D = [np.round(V * 10000).astype('<i2'), np.round(N * 127).astype(np.int8), M.astype(np.uint8), O, F.astype('<u2')]; b = b''
for d in D: b += d.tobytes(); b += b'\0' * (-len(b) % 4)
ranger(sys.argv[1] + '/joueur-formes.json', np.array([len(V), len(F)], '<u4').tobytes() + b); print(len(V), len(F), len(b) // 1024, 'Ko')
