"""Voiture pour le temps réel, à partir de « Car Concept » (Eric Chadwick, Darmstadt Graphics Group, CC-BY 4.0 ; modèle d'origine d'Unity Fan, domaine public).
   python voitures.py <CarConcept.glb> <assets du site>
   Repère de sortie : avant vers +x, haut z, mètres. Matières : 0 carrosserie, 1 noir, 2 vitre, 3 chrome, 4 pneu, 5 jante, 6 phare, 7 feu arrière, 8 clignotant, 9 plaque, 10 dessous."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from rangement import ranger
GLB, OUT = sys.argv[1:3]
MAT = {'Paint 1 Carmine': 0, 'Paint 2 Carmine': 1, 'Material_2': 1, 'Glass': 2, 'Mirror': 3, 'Rim1': 5, 'Rim2': 5, 'Disc': 3, 'Brake': 1, 'Tireside': 4, 'Tiretread': 4, 'Headlight': 6, 'Brakelight': 7, 'Signallight': 8, 'License': 9, 'Mechanical': 10}
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=GLB)
P, N, F, M, R = [], [], [], [], []; n = 0; noms = set()
for o in bpy.context.scene.objects:
    if o.type != 'MESH' or 'nterior' in o.name or 'ogo' in o.name: continue
    me = o.data; me.calc_loop_triangles(); W = np.array(o.matrix_world); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; no = np.array([c.vector for c in me.corner_normals]) @ np.linalg.inv(W[:3, :3]); no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9
    lt = np.array([t.loops for t in me.loop_triangles]); vt = np.array([t.vertices for t in me.loop_triangles]); mi = [MAT.get(me.materials[t.material_index].name.split('.')[0], -1) for t in me.loop_triangles]; roue = 'Wheel' in o.name or 'Mesh_' in o.name; noms.add(o.name)
    P.append(co[vt].reshape(-1, 3)); N.append(no[lt].reshape(-1, 3)); M.append(np.array(mi)); R.append(np.full(len(mi), int(roue)))
P, N, M, R = map(np.concatenate, (P, N, M, R)); g = M >= 0; g3 = np.repeat(g, 3); P, N, M, R = P[g3], N[g3], M[g], R[g]
P = np.stack([-P[:, 1], P[:, 0], P[:, 2]], 1); N = np.stack([-N[:, 1], N[:, 0], N[:, 2]], 1); P[:, 0] -= (P[:, 0].min() + P[:, 0].max()) / 2; T3 = P.reshape(-1, 3, 3); roues = []; ctr = T3.mean(1); q = R == 1
av = ctr[q, 0] > 0
for a in (True, False): b = T3[q][av == a].reshape(-1, 3); roues.append([round(float((b[:, 0].min() + b[:, 0].max()) / 2), 4), round(float((b[:, 2].min() + b[:, 2].max()) / 2), 4), round(float((b[:, 2].max() - b[:, 2].min()) / 2), 4)])
print('voiture', len(M), 'triangles, taille', np.ptp(P, 0).round(2), 'roues', roues, sorted(x for x in noms if 'ogo' in x.lower()))
# occlusion : 40 rayons par point, sol compris
S = np.array([[-6, -6, 0], [6, -6, 0], [6, 6, 0], [-6, 6, 0]], float); bvh = BVHTree.FromPolygons([Vector(p) for p in np.concatenate([P, S])], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(M))] + [(len(P), len(P) + 1, len(P) + 2, len(P) + 3)])
rng = np.random.default_rng(3); D_ = rng.normal(size=(40, 3)); D_ /= np.linalg.norm(D_, axis=1, keepdims=True)
def ao(p, n):
    o = Vector(p + n * .012); s = 0; t = 0
    for d in D_:
        c = float(d @ n)
        if c < 0: d, c = -d, -c
        t += c; s += c * (bvh.ray_cast(o, Vector(d), 1.6)[0] is None)
    return s / t
# triangles visibles de dehors : au moins un rayon s'échappe
DV = np.array([[math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)] for e in (.03, .3, .75, 1.25) for a in np.arange(12) / 12 * 6.2832 + e])
def visible(t):
    n = np.cross(t[1] - t[0], t[2] - t[0]); l = np.linalg.norm(n)
    if l < 1e-10: return False
    n /= l; c = t.mean(0)
    for p in (c, c * .4 + t[0] * .6, c * .4 + t[1] * .6, c * .4 + t[2] * .6):
        for d in DV:
            s = 1. if d @ n > 0 else -1.
            if bvh.ray_cast(Vector(p + n * s * .0015), Vector(d), 9.)[0] is None: return True
    return False
import hashlib; vf = OUT + '/visible-' + hashlib.md5(T3.tobytes()).hexdigest()[:8] + '.npy'
if not os.path.exists(vf): np.save(vf, np.array([visible(t) for t in T3]))
g = np.load(vf) | (M == 2) | (M == 6) | (M == 7); print('visibles', int(g.sum()), 'sur', len(g)); T3, M, R = T3[g], M[g], R[g]; N = N.reshape(-1, 3, 3)[g].reshape(-1, 3)
def alleger(cible):
    out = [[], [], [], [], []]
    for m in range(11):
        for r in (0, 1):
            k = (M == m) & (R == r)
            if not k.any() or cible[m] == 0: continue
            q = T3[k].reshape(-1, 3); nq = N.reshape(-1, 3, 3)[k].reshape(-1, 3); _, i0, inv = np.unique(np.round(q / 3e-4).astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); f = inv.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
            me = bpy.data.meshes.new('a'); me.from_pydata(q[i0], [], f.tolist()); o = bpy.data.objects.new('a', me); bpy.context.scene.collection.objects.link(o); x = o.modifiers.new('d', 'DECIMATE'); x.ratio = min(1, cible[m] / len(f)); x.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); V = np.array([v.co for v in e.vertices]); e.calc_loop_triangles(); fe = np.array([t.vertices for t in e.loop_triangles]); o.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(o)
            fn = np.cross(V[fe[:, 1]] - V[fe[:, 0]], V[fe[:, 2]] - V[fe[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; t = cKDTree(q); _, j = t.query(V[fe].reshape(-1, 3), k=24); no = nq[j]; dot = np.einsum('ijk,ik->ij', no, np.repeat(fn, 3, 0)); best = np.argmax(dot > .6, 1); nn = np.where((dot > .6).any(1)[:, None], no[np.arange(len(j)), best], np.repeat(fn, 3, 0)); vv = V[fe].reshape(-1, 3); cle = np.concatenate([np.round(vv / 1e-4), np.round(nn * 12)], 1).astype(int); _, i0, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True); b = sum(map(len, out[0])); out[0].append(vv[i0]); out[1].append(nn[i0]); out[2].append(np.full(len(i0), m)); out[3].append(np.full(len(i0), r)); out[4].append(inv.reshape(-1, 3) + b)
    V, Nn, Mm, Rr, Ff = map(np.concatenate, out); A = np.array([ao(p, k) for p, k in zip(V, Nn)]); return V, Nn, Mm, Rr, Ff, A
def enveloppe(cible, cible_roue):                                             # de loin : une seule peau, la matière est relue sur le modèle fin
    out = [[], [], [], [], []]; Nt = N.reshape(-1, 3, 3)
    for r, c in ((0, cible), (1, cible_roue)):
        k = R == r; q = T3[k].reshape(-1, 3); me = bpy.data.meshes.new('e'); me.from_pydata(q, [], np.arange(len(q)).reshape(-1, 3).tolist()); o = bpy.data.objects.new('e', me); bpy.context.scene.collection.objects.link(o)
        x = o.modifiers.new('s', 'SOLIDIFY'); x.thickness = .03; x = o.modifiers.new('v', 'REMESH'); x.mode = 'VOXEL'; x.voxel_size = .022; x = o.modifiers.new('d', 'DECIMATE'); dg = bpy.context.evaluated_depsgraph_get(); x.ratio = 1.; n0 = len(o.evaluated_get(dg).to_mesh().polygons) * 2; x.ratio = min(1, c / n0); dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); V = np.array([v.co for v in e.vertices]); e.calc_loop_triangles(); f = np.array([t.vertices for t in e.loop_triangles]); bpy.data.objects.remove(o)
        fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12; ce = T3[k].mean(1); t = cKDTree(ce); _, j = t.query(V[f].mean(1), k=9); mm = M[k][j]; nf = np.cross(T3[k][:, 1] - T3[k][:, 0], T3[k][:, 2] - T3[k][:, 0]); ar = np.linalg.norm(nf, axis=1); mat = np.array([np.bincount(a, weights=ar[b] + 1e-7, minlength=11).argmax() for a, b in zip(mm, j)])
        t = cKDTree(q); vv = V[f].reshape(-1, 3); _, j = t.query(vv, k=16); no = Nt[k].reshape(-1, 3)[j]; dot = np.einsum('ijk,ik->ij', no, np.repeat(fn, 3, 0)); best = np.argmax(dot > .5, 1); nn = np.where((dot > .5).any(1)[:, None], no[np.arange(len(j)), best], np.repeat(fn, 3, 0)); m3 = np.repeat(mat, 3); cle = np.concatenate([np.round(vv / 1e-4), np.round(nn * 6), m3[:, None]], 1).astype(int); _, i0, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True); b = sum(map(len, out[0])); out[0].append(vv[i0]); out[1].append(nn[i0]); out[2].append(m3[i0]); out[3].append(np.full(len(i0), r)); out[4].append(inv.reshape(-1, 3) + b)
    V, Nn, Mm, Rr, Ff = map(np.concatenate, out); return V, Nn, Mm, Rr, Ff, np.array([ao(p, k) for p, k in zip(V, Nn)])
blob = b''; tete = dict(roues=roues, niveaux=[])
def poser(a):
    global blob
    o = len(blob); b = a.tobytes(); blob += b + b'\0' * (-len(b) % 4); return o
#             carrosserie noir vitre chrome pneu jante phare feu clign plaque dessous
for cible in ([2600, 700, 420, 160, 420, 900, 120, 120, 40, 12, 60], None):
    V, Nn, Mm, Rr, Ff, A = alleger(cible) if cible else enveloppe(1150, 260); print(len(V), 'points', len(Ff), 'triangles', 'ao', A.min().round(2), A.mean().round(2)); d = dict(v=len(V), t=len(Ff), o=poser(np.round(V * 8000).astype('<i2')))
    for q in (np.round(np.clip(Nn, -1, 1) * 127).astype(np.int8), np.column_stack([Mm + 16 * Rr, np.round(A * 255)]).astype(np.uint8), Ff.astype('<u2')): poser(q)
    tete['niveaux'].append(d)
ranger(OUT + '/voiture-formes.json', blob); json.dump(tete, open(OUT + '/voiture.json', 'w'), separators=(',', ':')); print(len(blob) // 1024, 'Ko')
