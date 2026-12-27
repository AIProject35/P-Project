"""Public et joueurs pour le temps réel, à partir des personnages Rocketbox (Microsoft, licence MIT).
   ROCKETBOX=<dépôt> python gens.py <assets du site> <dossier temporaire> <étape>
   étapes : gestes <reste> <pas> | corps <reste> <pas> | matieres | planche <a|l> | assembler"""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import acteurs as A
OUT, TMP, ETAPE = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(TMP, exist_ok=True); NI = 24; R90 = np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
# nom : (geste, durée de boucle cherchée en secondes, geste des jambes s'il diffère)
GESTES = dict(assis1=('m_sit_chair_idle_neutral_01', 4, 6), assis2=('f_sit_chair_idle_look_around', 4, 6), assis3=('m_sit_chair_idle_relaxed_01', 4, 6), assisbravo=('m_claphands_01', 1.2, 2.4), bravo=('m_claphands_02', 1.2, 2.4), debout=('m_idle_neutral_01', 3, 5), joie1=('m_cheer_01', 1.5, 3), joie2=('m_cheer_02', 1.5, 3), joie3=('m_cheer_04', 1.5, 3), joie4=('f_cheer_03', 1.5, 3), joie5=('m_cheer_05', 1.5, 3), course=('m_run_fast_01', .4, .9), trot=('m_run_slow_01', .6, 1.1), marche=('m_walk_neutral_01', .8, 1.4), attente=('m_idle_neutral_02', 3, 5))
NG = list(GESTES); MAINS = [A.IX[f'{c} {n}'] for c in 'LR' for n in ('Hand', 'Finger0', 'Finger2', 'Finger21')]

if ETAPE in ('gestes', 'corps'):
    import bpy
    reste, pas = int(sys.argv[4]), int(sys.argv[5]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
if ETAPE == 'gestes':
    for g in ([x for x in NG if x in sys.argv[6:]] or NG)[reste::pas]:
        nom, t0, t1 = GESTES[g]; arm, me, tout = A.armature(bpy, A.geste(nom)); f0, f1 = arm.animation_data.action.frame_range; fps = sc.render.fps; N = int(f1 - f0) + 1; Q, P = [], []
        for f in range(N):
            sc.frame_set(int(f0) + f); W = A.M4(arm.matrix_world); G_ = [A.ortho(W @ A.M4(arm.pose.bones['Bip01 ' + k].matrix)) for k in A.OS]; Q.append([A.quat(np.linalg.inv(G_[A.PARENT[i]]) @ G_[i] if A.PARENT[i] >= 0 else G_[i]) for i in range(28)]); P.append(G_[0][:3, 3])
        Q, P = np.array(Q), np.array(P)
        for f in range(1, N): s = np.sign((Q[f] * Q[f - 1]).sum(-1, keepdims=True)); Q[f] *= np.where(s == 0, 1, s)
        if g in ('course', 'trot', 'marche'): P[:, :2] -= np.linspace(0, 1, N)[:, None] * (P[-1, :2] - P[0, :2])
        best = None; fade = 4 if N > 40 else 1                                                # la boucle la plus naturelle : début et fin de même posture et même élan
        for a in range(fade, N, 1):
            for b in range(a + int(t0 * 30), min(N, a + int(t1 * 30) + 1)):
                e = sum(np.abs(Q[a - k] - Q[b - k]).sum() + 4 * np.abs(P[a - k] - P[b - k]).sum() for k in (0, fade // 2, fade)); mv = np.abs(np.diff(Q[a:b:3], axis=0)).sum() / (b - a); e = e - (6 * mv if g.startswith(('joie', 'bravo', 'assisbravo')) else 0)
                if best is None or e < best[0]: best = (e, a, b)
        _, a, b = best; T = (b - a) / 30; q, p = [], []
        for k in range(NI):
            x = a + (b - a) * k / NI; i = int(x); u = x - i; q0 = Q[i] * (1 - u) + Q[min(i + 1, N - 1)] * u; p0 = P[i] * (1 - u) + P[min(i + 1, N - 1)] * u; w = max(0, 1 - (b - x) / fade)
            if w > 0: y = max(0, x - (b - a)); j = int(y); v = y - j; q1 = Q[j] * (1 - v) + Q[j + 1] * v; q1 = q1 * np.sign((q1 * q0).sum(-1, keepdims=True)); q0 = q0 * (1 - w) + q1 * w; p0 = p0 * (1 - w) + (P[j] * (1 - v) + P[j + 1] * v) * w
            q.append(q0 / np.linalg.norm(q0, axis=-1, keepdims=True)); p.append(p0)
        p = np.array(p); p[:, :2] -= p[:, :2].mean(0); np.savez(f'{TMP}/geste_{g}.npz', Q=np.array(q), P=p, T=T); print(g, 'boucle', a, b, 'sur', N, round(T, 2), 's', np.array(p).mean(0).round(2), flush=True)
    sys.exit()

def grille(X): a, b = X.shape[:2]; return X.reshape(-1, 3), [[i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1] for i in range(a - 1) for j in range(b - 1)], np.stack(np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b), indexing='ij'), -1).reshape(-1, 2)
ECHARPES = {1, 3, 6, 9, 13, 15, 19}                                          # numéros des personnes qui portent l'écharpe
if ETAPE == 'corps':
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.max_bounces = 2; sc.render.threads_mode = 'FIXED'; sc.render.threads = 1; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N_ = lambda n: t.nodes.new('ShaderNode' + n)
    tc, se, ra, bg, ou = N_('TexCoord'), N_('SeparateXYZ'), N_('ValToRGB'), N_('Background'), N_('OutputWorld'); t.links.new(tc.outputs['Generated'], se.inputs[0]); mr = N_('MapRange'); mr.inputs[1].default_value = -1; t.links.new(se.outputs[2], mr.inputs[0]); t.links.new(mr.outputs[0], ra.inputs[0]); e = ra.color_ramp.elements; e[0].position = .38; e[0].color = (.10, .10, .10, 1); e[1].position = .85; e[1].color = (1.25, 1.25, 1.25, 1); t.links.new(ra.outputs[0], bg.inputs[0]); t.links.new(bg.outputs[0], ou.inputs[0]); blanc = bpy.data.materials.new('b')
    for i in ([int(x) for x in sys.argv[6:]] or range(len(A.TOUS)))[reste::pas]:
        a = A.TOUS[i]; t0 = time.time(); rep, arm, me = A.repos(bpy, a); src = me[0]; mw = A.M4(src.matrix_world); d = src.data; n = len(d.vertices); V = np.empty(n * 3); d.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; W = np.zeros((n, 28)); vg = {v.index: A.vers(v.name) for v in src.vertex_groups}
        for v in d.vertices:
            for e in v.groups: W[v.index, vg[e.group]] += e.weight
        W /= np.maximum(W.sum(1, keepdims=True), 1e-6); d.calc_loop_triangles(); lt = np.array([q.loops for q in d.loop_triangles]); lv = np.empty(len(d.loops), int); d.loops.foreach_get('vertex_index', lv); uv = np.empty(len(d.loops) * 2); d.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); mi = np.array([q.material_index for q in d.loop_triangles]); kd = [2 if 'opacity' in m.name else 1 if 'head' in m.name else 0 for m in d.materials]; M = np.array(kd)[mi]
        rr = np.stack([R90 @ r for r in rep]); V = V @ R90[:3, :3].T; P = [(k, lv[lt[M == k]], uv[lt[M == k]]) for k in (0, 1, 2) if (M == k).any()]
        extra = []
        if i in ECHARPES:
            nk = rr[A.IX['Neck']][:3, 3]; dos = V[(np.abs(V[:, 1]) < .05) & (np.abs(V[:, 2] - nk[2] + .20) < .05)][:, 0].max(); th = np.linspace(0, 2 * np.pi, 29); ee = np.linspace(-1, 1, 6); X = np.zeros((29, 6, 3)); cou = V[np.abs(V[:, 2] - nk[2] - .02) < .02]; cou = cou[np.abs(cou[:, 1]) < .12]; c0 = np.array([(cou[:, 0].max() + cou[:, 0].min()) / 2, 0]); rx, ry = max(.075, (cou[:, 0].max() - cou[:, 0].min()) / 2) + .018, max(.07, min(.10, cou[:, 1].max())) + .018
            for j, q in enumerate(th): X[j] = np.stack([c0[0] + np.cos(q) * (rx + .020 * (1 - ee * ee)), np.sin(q) * (ry + .020 * (1 - ee * ee)), nk[2] + .015 + ee * .045 - .035 * np.cos(q) + .006 * np.sin(5 * q)], 1)
            extra.append((grille(X), 'Neck'))
            for sg, L in ((1, .46), (-1, .38)):
                X = np.zeros((9, 4, 3)); ww = np.linspace(-1, 1, 4)
                for j, q in enumerate(np.linspace(0, 1, 9)): z = nk[2] - .03 - q * L; sel = V[(np.abs(V[:, 2] - z) < .03) & (np.abs(V[:, 1] - sg * .07) < .05)]; x = sel[:, 0].max() if len(sel) else dos; X[j] = np.stack([np.full(4, x + .016 + .003 * np.sin(6 * q)), sg * (.066 + .01 * q) + ww * .055, np.full(4, z)], 1)
                X[:, :, 0] = np.maximum(X[:, :, 0], np.minimum.accumulate(X[:, :, 0][::-1], 0)[::-1]); extra.append((grille(X), 'Spine2'))
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]        # le modèle d'origine ne doit pas faire d'ombre
        def alleger(k, F, U, cible, fin):
            ix, inv = np.unique(F, return_inverse=True); F2 = inv.reshape(-1, 3); m = bpy.data.meshes.new('d'); m.from_pydata(V[ix].tolist(), [], F2.tolist()); u = m.uv_layers.new(); u.data.foreach_set('uv', U.reshape(-1, 2).astype(np.float32).ravel()); o = bpy.data.objects.new('d', m); sc.collection.objects.link(o)
            for b in range(28): g = o.vertex_groups.new(name=str(b)); [g.add([int(j)], float(W[ix[j], b]), 'REPLACE') for j in np.nonzero(W[ix, b] > .004)[0]]
            main = W[ix][:, MAINS].sum(1); g = o.vertex_groups.new(name='main'); [g.add([int(j)], 1., 'REPLACE') for j in np.nonzero(main > .5)[0]]; nm = int((main[F2] > .5).any(1).sum())
            if fin and k == 0: cible += nm        # de près, la main garde toutes ses facettes
            if len(F2) > cible:
                mo = o.modifiers.new('d', 'DECIMATE'); mo.ratio = cible / len(F2); mo.use_collapse_triangulate = True
                if fin and k == 0: mo.vertex_group = 'main'; mo.invert_vertex_group = True; mo.vertex_group_factor = 1000
            m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); v = np.array([q.co for q in m.vertices]); L = np.array([q.loops for q in m.loop_triangles]); l2 = np.empty(len(m.loops), int); m.loops.foreach_get('vertex_index', l2); u2 = np.empty(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', u2); w2 = np.zeros((len(v), 28))
            for q in m.vertices:
                for e in q.groups:
                    if e.group < 28: w2[q.index, e.group] = e.weight
            bpy.data.objects.remove(o); return v, l2[L], u2.reshape(-1, 2)[L], w2
        for niv, q in [x for x in (('pres', (2000, 2400, 640)), ('loin', (330, 210, 40))) if x[0] in os.environ.get('NIV', 'pres loin')]:
            VV, FF, UU, MM, WW, nn = [], [], [], [], [], 0
            for k, F, U in P:
                if niv == 'loin' and k == 2 and len(F) < 60: continue
                v, f, u, w2 = alleger(k, F, U, q[k], niv == 'pres'); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); f, u = f[ar > 1e-9], u[ar > 1e-9]; VV.append(v); FF.append(f + nn); UU.append(u); MM.append(np.full(len(f), k)); WW.append(w2); nn += len(v)
            for (v, f4, u), os_ in extra:
                f = np.array([[q[0], q[1], q[2]] for q in f4] + [[q[0], q[2], q[3]] for q in f4]); 
                if niv == 'loin': f = f.reshape(2, -1, 3)[:, ::1].reshape(-1, 3)
                w2 = np.zeros((len(v), 28)); w2[:, A.IX[os_]] = 1 if os_ == 'Neck' else 0
                if os_ == 'Neck': w2[:, A.IX['Neck']] = .5; w2[:, A.IX['Spine2']] = .5
                else: s = np.clip((v[:, 2] - rr[A.IX['Spine1']][2, 3]) / .2, 0, 1); w2[:, A.IX['Spine2']] = s; w2[:, A.IX['Spine1']] = 1 - s
                VV.append(v); FF.append(f + nn); UU.append(u[f]); MM.append(np.full(len(f), 3)); WW.append(w2); nn += len(v)
            Vn, F, U, Mt, Wn = map(np.concatenate, (VV, FF, UU, MM, WW)); m = bpy.data.meshes.new('p'); m.from_pydata(Vn.tolist(), [], F.tolist()); o = bpy.data.objects.new('p', m); sc.collection.objects.link(o); m.materials.append(blanc); m.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); c = m.color_attributes.new('lum', 'FLOAT_COLOR', 'POINT'); m.color_attributes.active_color = c
            sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True; sc.render.bake.use_pass_color = False; bpy.ops.object.bake(type='DIFFUSE'); L = np.empty(len(Vn) * 4, np.float32); m.color_attributes['lum'].data.foreach_get('color', L); L = np.clip(L.reshape(-1, 4)[:, 0] / 1.2, 0, 1); Nn = np.empty(len(Vn) * 3, np.float32); m.vertices.foreach_get('normal', Nn); Nn = Nn.reshape(-1, 3); bpy.data.objects.remove(o)
            cle = np.column_stack([F.ravel(), np.round(np.clip(U.reshape(-1, 2), 0, 1) * 65535).astype(int), Mt.repeat(3)]); u, ix = np.unique(cle, axis=0, return_inverse=True); j = u[:, 0]; o4 = np.argsort(-Wn, axis=1)[:, :4]; w4 = np.take_along_axis(Wn, o4, 1); w4 /= w4.sum(1, keepdims=True); np.savez(f'{TMP}/{niv}_{i}.npz', V=Vn[j], N=Nn[j], L=L[j], U=u[:, 1:3], M=u[:, 3], B=o4[j], W=w4[j], F=ix.reshape(-1, 3), rep=rr); print(niv, i, a, len(u), len(F), round(L.min(), 2), round(L.max(), 2), round(time.time() - t0, 1), flush=True)
        # région « haut du vêtement » sur la texture du corps, pour la teinte aux couleurs du club
        k, F, U = P[0]; dom = W[F].sum(1).argmax(1); hb = np.isin(dom, [A.IX[x] for x in ('Spine', 'Spine1', 'Spine2', 'Neck', 'L Clavicle', 'R Clavicle', 'L UpperArm', 'R UpperArm', 'L Forearm', 'R Forearm')]); np.savez(f'{TMP}/haut_{i}.npz', U=U[hb], z=V[F[hb]][:, :, 2].mean(1), tout=U); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    sys.exit()

from PIL import Image, ImageDraw, ImageFont
import cv2
C, NX, NY = 512, 8, 6; TX, TY = NX * C, NY * C; NT = len(A.TOUS); org = lambda k: (k % NX * C, k // NX * C)
OPA = [i for i, a in enumerate(A.TOUS) if A.tex(a, 'opacity_color')]; assert len(OPA) <= 14, OPA
SANS = {8, 19}                                                              # vêtements qui gardent toujours leur couleur
case_op = lambda i: (lambda q: (org(NX * NY - 1)[0] + (q - 12) * 256, org(NX * NY - 1)[1] + 256) if q > 11 else (org(2 * NT + q // 4)[0] + q % 2 * 256, org(2 * NT + q // 4)[1] + q // 2 % 2 * 256))(OPA.index(i)); ECH = org(NX * NY - 1)
def etendre(rgb, ok):
    from scipy.ndimage import distance_transform_edt
    i = distance_transform_edt(~ok, return_distances=False, return_indices=True); return rgb[i[0], i[1]]
red = lambda im, w, h=None: np.array(Image.fromarray(im).resize((w, h or w), Image.LANCZOS))
def polys(U, n):
    m = Image.new('L', (n, n)); d = ImageDraw.Draw(m)
    for t in U: d.polygon([(u * n, (1 - v) * n) for u, v in t], fill=255)
    return np.array(m) > 0
def peau(rgb, ref):
    """vraisemblance « peau » d'après la couleur, comparée au visage de la même personne"""
    f = rgb.astype(float) + 4; r = ref.astype(float) + 4; return np.hypot(np.log(f[..., 0] / f[..., 1]) - math.log(r[0] / r[1]), np.log(f[..., 1] / f[..., 2]) - math.log(r[1] / r[2]))
def propre(im):
    """maillot : retire les marques et numéros du modèle d'origine, imprime « VIRAGE »"""
    s = im.shape[0] / 800; q = lambda *r: [int(v * s) for v in r]; m = np.zeros(im.shape[:2], np.uint8); hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV).astype(int); rouge = (hsv[..., 1] > 90) & (hsv[..., 2] > 60)
    x0, y0, x1, y1 = q(342, 482, 458, 538); m[y0:y1, x0:x1] = rouge[y0:y1, x0:x1] * 255
    clair = im.astype(int).sum(2) > 170
    for r in ((338, 160, 462, 330), (118, 112, 156, 156), (646, 144, 682, 156), (356, 455, 388, 468), (222, 338, 236, 374), (920, 112, 956, 156), (1446, 144, 1482, 156)):
        x0, y0, x1, y1 = q(*r)
        if x1 <= im.shape[1]: m[y0:y1, x0:x1] = clair[y0:y1, x0:x1] * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=max(1, round(s))); im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA); p = Image.fromarray(im); f = ImageFont.truetype(os.environ['POLICE'], int(46 * s)); t = Image.new('L', (int(300 * s), int(60 * s))); d = ImageDraw.Draw(t); d.text((0, 0), 'VIRAGE', font=f, fill=255); t = t.crop(t.getbbox()).resize((int(106 * s), int(34 * s)), Image.LANCZOS); p.paste((196, 24, 10), (int(347 * s), int(494 * s)), t); return np.array(p)
if ETAPE == 'matieres':
    P = np.zeros((TY, TX, 4), np.uint8); P[..., 3] = 255; vue = []
    for i, a in enumerate(A.TOUS):
        z = np.load(f'{TMP}/haut_{i}.npz'); b = np.array(Image.open(A.tex(a, 'body_color')).convert('RGB')); h = np.array(Image.open(A.tex(a, 'head_color')).convert('RGB')); n = b.shape[0]; ref = np.median(h[int(.30 * n):int(.42 * n), int(.40 * n):int(.60 * n)].reshape(-1, 3), 0); joueur = a in A.JOUEURS; g_ = float(np.clip((ref[1] / ref[2]) / 1.36, 1, 1.35))
        if g_ > 1.02: pb = np.clip((.34 - peau(b, ref)) / .1, 0, 1); b = b.astype(float); b[..., 2] *= 1 + (g_ - 1) * pb; b = np.uint8(np.clip(b, 0, 255)); h = np.uint8(np.clip(h * np.array([1, 1, g_]), 0, 255)); print('peau', a, round(g_, 2)); ref = ref * [1, 1, g_]
        if joueur: b = propre(b)
        b1 = red(b, 1024); d = peau(b1, ref); tout = polys(z['tout'], 1024)
        if joueur: v = b1.astype(int); m = (d > .34) | (v.max(2) < 62); yy, xx = np.mgrid[0:1024, 0:1024] / 1024; m &= (yy < .70) | (np.abs(xx - .5) < .19 - np.maximum(0, yy - .78) * 1.35); m &= ~((v[..., 0] > 130) & (v[..., 1] < 70))
        else: m = polys(z['U'], 1024) & (d > (.16 if ref.mean() > 110 else .22))
        c_ = np.log(b1.astype(float) + 4); k = np.stack([c_[..., 0] - c_[..., 1], c_[..., 1] - c_[..., 2]], -1); md = np.median(k[m], 0) if m.sum() > 5000 else np.zeros(2)
        if np.hypot(*md) > .55 and i not in SANS: m |= tout & (np.hypot(*(k - md).transpose(2, 0, 1)) < .30) & (d > .16)
        m = cv2.medianBlur(m.astype(np.uint8) * 255, 9); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); m = cv2.GaussianBlur(etendre(m, cv2.erode(tout.astype(np.uint8), np.ones((3, 3))) > 0), (0, 0), 1.6) * (i not in SANS); x, y = org(2 * i); P[y:y + C, x:x + C] = np.dstack([red(etendre(b1, cv2.erode(tout.astype(np.uint8), np.ones((3, 3))) > 0), C), red(m.astype(np.uint8), C)])
        noir = h.astype(int).sum(2) > 6; x, y = org(2 * i + 1); P[y:y + C, x:x + C, :3] = red(etendre(red(h, 1024), red(noir.astype(np.uint8) * 255, 1024) > 128), C)
        if i in OPA: o = np.array(Image.open(A.tex(a, 'opacity_color')).convert('RGBA').resize((1024, 1024), Image.BOX)); x, y = case_op(i); P[y:y + 256, x:x + 256] = np.dstack([red(etendre(o[..., :3], o[..., 3] > 110), 256), np.array(Image.fromarray(o[..., 3]).resize((256, 256), Image.BOX))])
        vue.append(np.where(P[org(2 * i)[1]:org(2 * i)[1] + C, org(2 * i)[0]:org(2 * i)[0] + C, 3:4] > 128, [255, 0, 255], P[org(2 * i)[1]:org(2 * i)[1] + C, org(2 * i)[0]:org(2 * i)[0] + C, :3])[::2, ::2])
    e = Image.new('L', (2048, 1024), 0); d = ImageDraw.Draw(e)                 # écharpe : rouge = motif clair, vert = mailles
    for x0 in (90, 210, 330, 1658, 1778, 1898): d.rectangle([x0, 0, x0 + 60, 1024], fill=255)
    d.rectangle([0, 0, 2048, 90], fill=255); d.rectangle([0, 934, 2048, 1024], fill=255); f = ImageFont.truetype(os.environ['POLICE'], 560); t = Image.new('L', (2600, 700)); ImageDraw.Draw(t).text((0, 0), 'VIRAGE', font=f, fill=255); t = t.crop(t.getbbox()).resize((1080, 560), Image.LANCZOS); e.paste(t, (484, 232)); e = np.array(e.resize((512, 256), Image.BOX)).astype(float); yy, xx = np.mgrid[0:256, 0:512]; tri = .80 + .20 * np.sin(xx * 1.57 + np.abs((yy % 8) - 4) * .8); x, y = ECH; P[y:y + 256, x:x + 512, :3] = np.dstack([e, 255 * tri, 0 * e]).astype(np.uint8)
    lums = []                                                               # clarté moyenne du haut, pour teindre sans perdre les plis
    for i in range(NT): x, y = org(2 * i); q = P[y:y + C, x:x + C].astype(float) / 255; k = q[..., 3] > .6; lums.append(round(float(np.mean((q[k][:, :3] ** 2.2) @ [.2126, .7152, .0722])), 4) if k.sum() > 2000 and i not in SANS else 0)
    json.dump(lums, open(TMP + '/lum.json', 'w')); print(lums)
    im = Image.fromarray(P); im.save(TMP + '/matieres.png', compress_level=1); im.save(OUT + '/gens.webp', quality=80, method=4, exact=True); print('matières', im.size, os.path.getsize(OUT + '/gens.webp') // 1024, 'Ko'); Image.fromarray(np.concatenate([np.concatenate(vue[k:k + 11], 1) for k in (0, 11)], 0).astype(np.uint8)).save(TMP + '/masques.jpg'); sys.exit()

# gestes : repère du site, bassin rapporté à la taille de chacun ; « assisbravo » mêle les jambes d'une personne assise et les bras de quelqu'un qui applaudit
from scipy.spatial.transform import Rotation as Ro
GE = {g: dict(np.load(f'{TMP}/geste_{g}.npz')) for g in NG}; b_, s_ = GE['assisbravo'], GE['assis1']; bras = [i for i, n in enumerate(A.OS) if n not in ('Pelvis', 'Spine', 'Spine1', 'Spine2') and not n[2:] in ('Thigh', 'Calf', 'Foot', 'Toe0')]; qa = s_['Q'][np.zeros(NI, int)].copy(); qa[:, bras] = b_['Q'][:, bras]; GE['assisbravo'] = dict(Q=qa, P=s_['P'][np.zeros(NI, int)], T=b_['T'])
for g in GE.values(): g['Q'] = g['Q'].copy(); g['Q'][:, 0] = (Ro.from_matrix(R90[:3, :3]) * Ro.from_quat(g['Q'][:, 0])).as_quat(); g['P'] = g['P'] @ R90[:3, :3].T
# deux gestes de football, composés à partir d'une personne debout : la frappe et le plongeon du gardien
def tourne(rep, q, os_, axe, deg):
    G_ = []
    for i in range(28): r = Ro.from_quat(q[i]); G_.append(r if A.PARENT[i] < 0 else G_[A.PARENT[i]] * r)
    i = A.IX[os_]; p = G_[A.PARENT[i]] if A.PARENT[i] >= 0 else Ro.identity(); q[i] = (p.inv() * Ro.from_rotvec(np.radians(deg) * np.array(axe, float)) * p * Ro.from_quat(q[i])).as_quat()
base_, LAT = GE['attente'], (0, 1, 0); ss = lambda x: x * x * (3 - 2 * x); QT, PT, QP, PP = [], [], [], []
for k in range(NI):
    u = k / (NI - 1); q, p = base_['Q'][0].copy(), base_['P'][0].copy(); c = ss(min(1, u / .62)); d_ = ss(max(0, (u - .5) / .5)); tourne(None, q, 'Pelvis', LAT, 14 - 26 * c); tourne(None, q, 'R Thigh', LAT, 58 - 128 * c + 18 * d_); tourne(None, q, 'R Calf', LAT, 88 * (1 - ss(min(1, u / .55))) + 4); tourne(None, q, 'L Thigh', LAT, -34 + 40 * c); tourne(None, q, 'L Calf', LAT, 26 - 14 * c); tourne(None, q, 'L UpperArm', (1, 0, 0), 62); tourne(None, q, 'L UpperArm', LAT, 40 - 74 * c); tourne(None, q, 'R UpperArm', (1, 0, 0), -38); tourne(None, q, 'R UpperArm', LAT, -40 + 82 * c); tourne(None, q, 'Spine1', LAT, 6 + 12 * d_); p[2] -= .05; QT.append(q); PT.append(p)
    q, p = base_['Q'][0].copy(), base_['P'][0].copy(); c = ss(u); acc = np.sin(min(1, u * 2.2) * np.pi) * .8 + .2 * (1 - u); tourne(None, q, 'Pelvis', LAT, 12 * acc)
    for s_c, sg in (('L', 1), ('R', -1)): tourne(None, q, f'{s_c} UpperArm', (1, 0, 0), sg * (25 + 118 * c)); tourne(None, q, f'{s_c} UpperArm', LAT, -28 * c); tourne(None, q, f'{s_c} Thigh', LAT, -46 * acc - (26 if sg < 0 else 4) * c); tourne(None, q, f'{s_c} Calf', LAT, 74 * acc + (44 if sg < 0 else 10) * c)
    p[2] -= .14 * acc; QP.append(q); PP.append(p)
GE['tir'] = dict(Q=np.array(QT), P=np.array(PT), T=1.); GE['plongeon'] = dict(Q=np.array(QP), P=np.array(PP), T=1.); NG = NG + ['tir', 'plongeon']
haut_ = [i for i, n in enumerate(A.OS) if n != 'Pelvis' and n[2:] not in ('Thigh', 'Calf', 'Foot', 'Toe0')]; q3 = GE['assis1']['Q'][np.zeros(NI, int)].copy(); q3[:, haut_] = GE['assis3']['Q'][:, haut_]; GE['assis3'].update(Q=q3, P=GE['assis1']['P'][np.zeros(NI, int)])
for g, d_ in (('assis1', 21), ('assis2', 24), ('assis3', 23), ('assisbravo', 18)):
    for q in GE[g]['Q']:
        for c in 'LR': tourne(None, q, c + ' Calf', LAT, d_); tourne(None, q, c + ' Foot', LAT, -d_ * .8)
REF = np.load(f'{TMP}/pres_4.npz')['rep'][0][2, 3]
def os_poses(rep, g, k):
    q, p = GE[g]['Q'][k], GE[g]['P'][k].copy(); e = rep[0][2, 3] / REF; p *= math.sqrt(e) if g.startswith('assis') else e; return A.poser(rep, q, p)
def deformer(z, g, k):
    M = os_poses(z['rep'], g, k); T_ = np.einsum('ij,ijkl->ikl', z['W'], M[z['B']]); return np.einsum('ikl,il->ik', T_[:, :3, :3], z['V']) + T_[:, :3, 3]
def uv_atlas(i, U, M):
    u, v = U[:, 0] / 65535, 1 - U[:, 1] / 65535; o = np.stack([u, v], 1)
    for m in np.unique(M):
        w, h, (x, y) = (C, C, org(2 * i)) if m == 0 else (C, C, org(2 * i + 1)) if m == 1 else (256, 256, case_op(i)) if m == 2 else (512, 256, ECH); j = M == m; e = 2.5; o[j] = np.stack([x + e + u[j] * (w - 2 * e), y + e + v[j] * (h - 2 * e)], 1)
    return np.stack([o[:, 0] / TX, 1 - o[:, 1] / TY], 1)
# planche : 18 rangées (personne, geste, image) x 4 hauteurs x 8 orientations
RANGS = [(0, 'assis1', 2), (1, 'assis2', 9), (2, 'assisbravo', 3), (3, 'assis3', 5), (4, 'assis1', 14), (5, 'assis2', 18), (6, 'assisbravo', 15), (7, 'assis3', 12), (14, 'assis1', 8), (9, 'bravo', 4), (10, 'debout', 6), (11, 'bravo', 14), (12, 'debout', 16), (13, 'joie5', 8), (15, 'joie1', 6), (16, 'joie2', 10), (17, 'joie3', 12), (18, 'joie4', 14)]
TW, TH = 64, 112; EL = [-12, 14, 42, 68]; LA, HA = 1.30, 1.30 * TH / TW
if ETAPE == 'planche':
    import bpy
    quoi, r0, r1 = sys.argv[4], int(sys.argv[5]), int(sys.argv[6]); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 1; VV, FF, UU, AA, n = [], [], [], [], 0
    for r, (i, g, k) in enumerate(RANGS[r0:r1]):
        z = dict(np.load(f'{TMP}/pres_{i}.npz')); V0 = deformer(z, g, k); U = uv_atlas(i, z['U'], z['M']); att = np.column_stack([z['L'], z['M'] == 0, z['M'] == 2, z['M'] == 3]).astype(float)
        for q in range(32):
            el, a_ = EL[q // 8], q % 8; az = a_ * math.pi / 4; c, s = math.cos(-az), math.sin(-az); P = V0.copy(); P[:, :2] = P[:, :2] @ np.array([[c, s], [-s, c]]); x, y, zz = P[:, 1], -P[:, 0], P[:, 2] - (HA / 2 - .06); t_ = math.radians(el); VV.append(np.column_stack([np.clip(x, -LA * .495, LA * .495) + (q + .5) * LA, np.clip(zz * math.cos(t_) + y * math.sin(t_), -HA * .497, HA * .497) - (r + .5) * HA, -(y * math.cos(t_) - zz * math.sin(t_))])); FF.append(z['F'] + n); UU.append(U); AA.append(att); n += len(P)
    V, F, U, At = map(np.concatenate, (VV, FF, UU, AA)); me = bpy.data.meshes.new('pl'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * 3); me.update(calc_edges=True); u = me.uv_layers.new(); u.data.foreach_set('uv', U[F.ravel()].astype(np.float32).ravel()); o = bpy.data.objects.new('pl', me); sc.collection.objects.link(o)
    for nm, j in (('v', 0), ('corps', 1), ('meche', 2), ('ech', 3)): a = me.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', At[:, j].astype(np.float32))
    mt = bpy.data.materials.new('v'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); N = lambda k: nt.nodes.new('ShaderNode' + k); K = nt.links.new
    def att(nm): a = N('Attribute'); a.attribute_name = nm; return a.outputs[2]
    def ma(op, a, b): m = N('Math'); m.operation = op; [K(x, m.inputs[j]) if not isinstance(x, (int, float)) else setattr(m.inputs[j], 'default_value', x) for j, x in enumerate((a, b))]; return m.outputs[0]
    im = N('TexImage'); im.image = bpy.data.images.load(TMP + '/matieres.png'); im.image.colorspace_settings.name = 'Non-Color'; im.image.alpha_mode = 'CHANNEL_PACKED'; em, tr_, mx, oo = N('Emission'), N('BsdfTransparent'), N('MixShader'), N('OutputMaterial'); op = ma('SUBTRACT', 1, ma('MULTIPLY', att('meche'), ma('SUBTRACT', 1, im.outputs[1])))
    if quoi == 'a': K(im.outputs[0], em.inputs[0])
    else: cc = N('CombineColor'); K(att('v'), cc.inputs[0]); K(ma('ADD', ma('MULTIPLY', att('corps'), im.outputs[1]), att('ech')), cc.inputs[1]); K(cc.outputs[0], em.inputs[0])
    K(op, mx.inputs[0]); K(tr_.outputs[0], mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); K(mx.outputs[0], oo.inputs[0]); me.materials.append(mt); R_ = r1 - r0
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(32 * LA, R_ * HA); cam.location = (32 * LA / 2, -R_ * HA / 2, 50); sc.render.resolution_x, sc.render.resolution_y = 32 * TW * 2, R_ * TH * 2; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 8; sc.cycles.pixel_filter_type = 'BOX' if hasattr(sc.cycles, 'pixel_filter_type') else ''; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.compression = 10; sc.render.filepath = f'{TMP}/planche_{quoi}_{r0:02d}.png'; t0 = time.time(); bpy.ops.render.render(write_still=True); print('planche', quoi, r0, len(F), round(time.time() - t0, 1)); sys.exit()

if ETAPE == 'assembler':
    from rangement import ranger
    from scipy.spatial import cKDTree
    LUMS = json.load(open(TMP + '/lum.json')); blob = b''; tete = dict(gestes=[], gens=[], rangs=[[i, 0 if g.startswith('assis') else 1 if g in ('bravo', 'debout') else 2] for i, g, k in RANGS], ni=NI, os=28, parent=A.PARENT, ref=float(REF))
    def poser_(a):
        global blob
        o = len(blob); b = a.tobytes(); blob += b + b'\0' * (-len(b) % 4); return o
    for g in NG: tete['gestes'].append(dict(nom=g, T=round(float(GE[g]['T']), 3), q=poser_(np.round(GE[g]['Q'] * 32767).astype('<i2')), p=poser_(GE[g]['P'].astype('<f4'))))
    for i, a in enumerate(A.TOUS):
        d = dict(joueur=int(a in A.JOUEURS), lum=LUMS[i]); z = np.load(f'{TMP}/pres_{i}.npz'); d['rep'] = poser_(np.concatenate([Ro.from_matrix(z['rep'][:, :3, :3]).as_quat(), z['rep'][:, :3, 3]], 1).astype('<f4'))
        for niv in ('pres', 'loin'):
            z = np.load(f'{TMP}/{niv}_{i}.npz'); V, F = z['V'].copy(), z['F'];
            if (z['M'] == 3).any(): di, _ = cKDTree(V[z['M'] == 3]).query(V); V -= z['N'] * (.026 * np.clip(1.5 - di / .03, 0, 1) * (z['M'] == 0))[:, None]      # le vêtement passe sous l'écharpe
            assert len(V) < 65536; w = np.round(z['W'] * 255).astype(int); w[:, 0] += 255 - w.sum(1); d[niv] = dict(v=len(V), t=len(F), o=poser_(np.round(V * 10000).astype('<i2')))
            for q in (np.round(z['N'] * 127).astype(np.int8), np.round(uv_atlas(i, z['U'], z['M']) * 65535).astype('<u2'), np.column_stack([z['M'], np.round(z['L'] * 255)]).astype(np.uint8), z['B'].astype(np.uint8), w.astype(np.uint8), F.astype('<u2')): poser_(q)
        tete['gens'].append(d)
    PM = np.array(Image.open(TMP + '/matieres.png'))
    def teint(i, k): x, y = org(2 * i + k); q = PM[y:y + C, x:x + C, :3].astype(float); q = q[int(.30 * C):int(.42 * C), int(.40 * C):int(.60 * C)] if k else q[int(.62 * C):int(.74 * C), int(.05 * C):int(.20 * C)]; return (np.median(q.reshape(-1, 3), 0) / 255) ** 2.2
    def bord(V, F, garde):                                                 # bord ouvert d'un morceau (couture du cou)
        _, u = np.unique(np.round(V / 2e-4).astype(int), axis=0, return_inverse=True); u = u.ravel(); f = F[garde[F].all(1)]; e = np.sort(u[f][:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), 1); q, n = np.unique(e, axis=0, return_counts=True); return np.isin(u, q[n == 1])
    tete['tetes'] = []
    for n, i in enumerate([20, 1, 21, 3, 9, 4, 15, 7, 13, 19, 12]):
        c = 20 + n % 2; K = dict(np.load(f'{TMP}/pres_{c}.npz')); z = dict(np.load(f'{TMP}/pres_{i}.npz')); V = z['V'].copy(); m = (z['M'] == 1) | (z['M'] == 2)
        if i != c:
            bc = bord(K['V'], K['F'], K['M'] == 0) & (K['M'] == 0) & (K['V'][:, 2] > 1.40) & (np.abs(K['V'][:, 1]) < .16); bt = bord(V, z['F'], z['M'] == 1) & (z['M'] == 1) & (V[:, 2] < 1.62); cible = K['V'][bc]; t = cKDTree(cible); _, j = t.query(V[bt]); dep = cible[j] + [0, 0, -.004] - V[bt]; q = cKDTree(V[bt]); di, jj = q.query(V, k=4); w = 1 / (di + .004) ** 2; w /= w.sum(1, keepdims=True); f = np.exp(-(di[:, 0] / .035) ** 2) * (V[:, 2] < 1.60); V += np.einsum('ij,ijk->ik', w, dep[jj]) * f[:, None]; print('tête', i, 'sur', c, 'couture', round(float(np.abs(dep).max()), 3), int(bt.sum()), int(bc.sum()))
        ix = np.cumsum(m) - 1; F = ix[z['F'][m[z['F']].all(1)]]; w = np.round(z['W'][m] * 255).astype(int); w[:, 0] += 255 - w.sum(1); d = dict(de=i, corps=c, v=int(m.sum()), t=len(F), peau=[round(float(q), 3) for q in np.clip(teint(i, 1) / teint(c, 0), .12, 1.5)], o=poser_(np.round(V[m] * 10000).astype('<i2'))); tete['tetes'].append(d)
        for q in (np.round(z['N'][m] * 127).astype(np.int8), np.round(uv_atlas(i, z['U'], z['M'])[m] * 65535).astype('<u2'), np.column_stack([z['M'], np.round(z['L'] * 255)]).astype(np.uint8)[m], z['B'][m].astype(np.uint8), w.astype(np.uint8), F.astype('<u2')): poser_(q)
    ranger(OUT + '/gens-formes.json', blob); json.dump(tete, open(OUT + '/gens.json', 'w'), separators=(',', ':')); print('formes', len(blob) // 1024, 'Ko')
    lit = lambda q: np.concatenate([cv2.resize(np.array(Image.open(f'{TMP}/planche_{q}_{r:02d}.png')).astype(np.float32), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) for r in (0, 9)], 0); a, l = lit('a'), lit('l'); al = a[..., 3]; ok = al > 90; ec = (a[..., 2] < 34) & (a[..., 1] > 95) & (l[..., 1] > 90); pt = np.clip(a[..., 0:1] / np.maximum(a[..., 1:2], 1), 0, 1); a[..., :3] = np.where(ec[..., None], (np.array([206, 26, 20]) * (1 - pt) + np.array([226, 222, 215]) * pt) * a[..., 1:2] / 255, a[..., :3]); l[..., 1] = np.where(ec, 0, l[..., 1]); u8 = lambda x: np.uint8(np.clip(x, 0, 255)); aa, ll = etendre(a[..., :3], ok), etendre(l[..., :3], ok); Image.fromarray(u8(aa)).save(OUT + '/foule-m.webp', quality=84, method=6); Image.fromarray(u8(np.dstack([ll[..., 0], al, ll[..., 1]]))).save(OUT + '/foule-l.webp', quality=84, method=6); print('planche', a.shape, [os.path.getsize(OUT + f'/foule-{q}.webp') // 1024 for q in 'ml'])
