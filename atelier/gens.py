"""Spectateurs pour le temps réel : maillages allégés avec ombrage cuit, et planche de silhouettes pour la foule lointaine.
   python gens.py <dossier assets> <dossier temporaire>"""
import sys, os, json, math, time
import numpy as np
from rangement import ranger
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, geo
OUT, TMP = sys.argv[1], sys.argv[2]; os.makedirs(TMP, exist_ok=True)
MAT = dict(top=0, skin=1, hair=2, pants=3, scarf=4, phone=5, black=6)
POSES = [('sit', 0, 3), ('sit', 1, 4), ('sitclap', 0, 2), ('sitphone', 1, 6), ('stand', 2, 7), ('up', 1, 5), ('up', 0, 9), ('fist', 1, 8), ('scarf', 0, 10)]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.max_bounces = 2
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); A = lambda n: t.nodes.new('ShaderNode' + n)
tc, se, ra, bg, ou = A('TexCoord'), A('SeparateXYZ'), A('ValToRGB'), A('Background'), A('OutputWorld'); t.links.new(tc.outputs['Generated'], se.inputs[0]); mr = A('MapRange'); mr.inputs[1].default_value = -1; t.links.new(se.outputs[2], mr.inputs[0]); t.links.new(mr.outputs[0], ra.inputs[0])
e = ra.color_ramp.elements; e[0].position = .38; e[0].color = (.10, .10, .10, 1); e[1].position = .85; e[1].color = (1.25, 1.25, 1.25, 1); t.links.new(ra.outputs[0], bg.inputs[0]); t.links.new(bg.outputs[0], ou.inputs[0])
white = bpy.data.materials.new('b'); white.use_nodes = True
def maille(V, F, name):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def alleger(V, F, cible):
    if len(F) <= cible: return V, F
    o = maille(V, F, 'd'); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = cible / len(F); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
    v = np.array([q.co for q in me.vertices]); f = np.array([q.vertices for q in me.loop_triangles]); bpy.data.objects.remove(o); return v, f
def proto(pose, hat, seed, k):
    P = []
    key = f'{TMP}/h_{pose}_{hat}_{seed}.npy'
    if not os.path.exists(key): np.save(key, np.array([(v, f, m) for v, f, m in geo.human(pose, hat, .021, seed)], dtype=object), allow_pickle=True)
    part = dict(top=.34, skin=.30, hair=.10, pants=.20, scarf=.12, phone=1, black=1); V, F, M, n = [], [], [], 0
    for v, f, m in np.load(key, allow_pickle=True):
        v, f = alleger(np.asarray(v, float), np.asarray(f), max(12, int(k * part[m]))); V.append(v); F.append(f + n); M.append(np.full(len(v), MAT[m])); n += len(v)
    V, F, M = np.concatenate(V), np.concatenate(F), np.concatenate(M)
    if np.einsum('ij,ij->', V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])) < 0: F = F[:, ::-1]
    o = maille(V, F, 'p'); me = o.data; me.materials.append(white); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); a = me.color_attributes.new('lum', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a
    sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True; sc.render.bake.use_pass_color = False; bpy.ops.object.bake(type='DIFFUSE')
    L = np.empty(len(V) * 4, np.float32); me.color_attributes['lum'].data.foreach_get('color', L); L = np.clip(L.reshape(-1, 4)[:, 0], 0, 1.2) / 1.2; Nn = np.empty(len(V) * 3, np.float32); me.vertices.foreach_get('normal', Nn) if hasattr(me.vertices[0], 'normal') else None; bpy.data.objects.remove(o); return V, F, Nn.reshape(-1, 3), M, L
blob, head, near = b'', [], []
for niv, k in (('pres', 2300), ('loin', 380)):
    for pose, hat, seed in POSES:
        t0 = time.time(); V, F, Nn, M, L = proto(pose, hat, seed, k); assert len(V) < 65536; d = dict(niv=niv, pose=pose, v=len(V), t=len(F), o=len(blob))
        for a in (np.round(V * 10000).astype('<i2'), np.round(Nn * 127).astype(np.int8), np.column_stack([M, np.round(L * 255)]).astype(np.uint8), F.astype('<u2')): b = a.tobytes(); blob += b + b'\0' * (-len(b) % 4)
        head.append(d); near.append((V, F, M, L)) if niv == 'pres' else None; print(niv, pose, len(V), len(F), round(L.min(), 2), round(L.max(), 2), round(time.time() - t0, 1), flush=True)
ranger(OUT + '/gens-formes.json', blob); json.dump(head, open(OUT + '/gens.json', 'w')); print('gens-formes.json', len(blob) // 1024, 'Ko')
# planche : 5 postures x 4 hauteurs x 8 orientations, masques (haut, peau, cheveux) + ombrage
TW, TH = 64, 112; AT = [0, 2, 4, 5, 8]; EL = [-12, 14, 42, 68]; cols, rows = 16, 10; W, Hh = 1.30, 1.30 * TH / TW
VV, FF, C1, C2, n = [], [], [], [], 0
for i, pi in enumerate(AT):
    V, F, M, L = near[pi]
    for e_, el in enumerate(EL):
        for a_ in range(8):
            q = i * 32 + e_ * 8 + a_; az = a_ * math.pi / 4; c, s = math.cos(-az), math.sin(-az); P = V.copy(); P[:, :2] = V[:, :2] @ np.array([[c, s], [-s, c]]); zc = Hh / 2 - .06; x, y, z = P[:, 1], -P[:, 0], P[:, 2] - zc            # vue depuis +X : écran x = y monde, profondeur = -x
            t_ = math.radians(el); sx, sy, dep = x, z * math.cos(t_) + y * math.sin(t_), y * math.cos(t_) - z * math.sin(t_); cx, cy = (q % cols + .5) * W, -(q // cols + .5) * Hh
            VV.append(np.column_stack([sx + cx, sy + cy, -dep])); FF.append(F + n); n += len(V); masque = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 0]], float)[M.astype(int)]; C1.append(masque); C2.append(np.repeat(L[:, None], 3, 1))
o = maille(np.concatenate(VV), np.concatenate(FF), 'planche'); me = o.data; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); mt = bpy.data.materials.new('v'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); at = nt.nodes.new('ShaderNodeAttribute'); em = nt.nodes.new('ShaderNodeEmission'); oo = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(at.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], oo.inputs[0]); me.materials.append(mt)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(cols * W, rows * Hh); cam.location = (cols * W / 2, -rows * Hh / 2, 50); sc.render.resolution_x, sc.render.resolution_y = cols * TW * 2, rows * TH * 2; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
for nm, C in (('m', C1), ('l', C2)):
    a = me.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT'); C = np.concatenate(C); a.data.foreach_set('color', np.column_stack([C, np.ones(len(C))]).astype(np.float32).ravel()); at.attribute_name = nm; sc.render.filepath = f'{TMP}/planche_{nm}.png'; bpy.ops.render.render(write_still=True)
from PIL import Image; import cv2
m, l = [np.array(Image.open(f'{TMP}/planche_{q}.png')).astype(float) for q in 'ml']; m, l = [cv2.resize(q, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for q in (m, l)]; al = m[..., 3]
def bord(im, a):                                                            # étale les couleurs hors silhouette pour des bords propres
    im = im.copy(); ok = (a > 100).astype(np.uint8)
    for _ in range(6): k = cv2.dilate(ok, np.ones((3, 3), np.uint8)); s = cv2.blur(im * ok[..., None].astype(float), (3, 3)); c = cv2.blur(ok.astype(float), (3, 3)); new = (k > 0) & (ok == 0); im[new] = (s[new] / np.maximum(c[new], 1e-6)[:, None]); ok = k
    return im
M_ = bord(m[..., :3], al); L_ = bord(l[..., :1].repeat(3, 2), al)[..., 0]
Image.fromarray(np.uint8(np.clip(M_, 0, 255))).save(OUT + '/foule-m.webp', quality=90, method=6); Image.fromarray(np.uint8(np.clip(np.dstack([L_, al, L_ * 0]), 0, 255))).save(OUT + '/foule-l.webp', quality=88, method=6); print('planche', m.shape, os.path.getsize(OUT + '/foule-m.webp') // 1024, os.path.getsize(OUT + '/foule-l.webp') // 1024)
