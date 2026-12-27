"""Arbres pour le temps réel : planche de vues d'un vrai modèle Poly Haven (CC0), 8 orientations × 2 hauteurs de vue.
   python arbres.py <a.gltf,b.gltf> <assets>     sorties : arbres.webp (couleur + découpe), arbres-n.webp (relief + creux)"""
import sys, os, math
import bpy, numpy as np
from mathutils import Vector
from PIL import Image
GL, OUT = sys.argv[1].split(','), sys.argv[2]; C = 256; EL = (6, 48); TMP = os.environ.get('TMP_ARBRES', '/tmp'); planche = np.zeros((C * 2 * len(GL), C * 8, 4), np.float32); relief = np.zeros((C * 2 * len(GL), C * 8, 4), np.float32); infos = []
for gi, f in enumerate(GL):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); S = bpy.context.scene; ob = [o for o in S.objects if o.type == 'MESH']; pts = np.array([o.matrix_world @ Vector(c) for o in ob for c in o.bound_box]); lo, hi = pts.min(0), pts.max(0); ctr = Vector((lo + hi) / 2); h = hi[2] - lo[2]; ray = max(math.hypot(*(hi - lo)[:2]) / 2 * .78, h / 2); infos.append((round(float(h), 2), round(float(ray), 2)))
    S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = False; S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = C; S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER' if False else 'OPEN_EXR'; S.render.image_settings.color_depth = '32'; S.render.image_settings.color_mode = 'RGBA'
    S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); S.cycles.max_bounces = 3; S.cycles.transparent_max_bounces = 16
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2 * ray; cam.data.clip_end = 500; S.collection.objects.link(cam); S.camera = cam
    # trois passes : matière à la lumière du ciel (creux compris), couleur seule, relief
    mats = [m for m in bpy.data.materials if m.use_nodes]
    def passe(nom, faire):
        sauve = []
        for m in mats:
            nt = m.node_tree; sortie = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None); b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not sortie or not b: continue
            l = sortie.inputs[0].links[0]; sauve.append((nt, l.from_socket, sortie, [])); faire(nt, b, sortie, sauve[-1][3])
        R = []
        for e in EL:
            for a in range(8):
                d = Vector((math.cos(a * math.pi / 4) * math.cos(math.radians(e)), math.sin(a * math.pi / 4) * math.cos(math.radians(e)), math.sin(math.radians(e)))); cam.location = ctr + d * 120; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); p = f'{TMP}/{nom}{gi}{e}{a}.exr'; S.render.filepath = p; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); q = np.empty(C * C * 4, np.float32); im.pixels.foreach_get(q); bpy.data.images.remove(im); R.append(q.reshape(C, C, 4)[::-1])
        for nt, so, sortie, neufs in sauve:
            for n in neufs: nt.nodes.remove(n)
            nt.links.new(so, sortie.inputs[0])
        return R
    def ombrer(nt, b, s, neufs):                                              # blanc mat troué : occlusion du ciel
        d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.8, .8, .8, 1); neufs.append(d); decoupe(nt, b, d.outputs[0], s, neufs)
    def couleur(nt, b, s, neufs):
        e = nt.nodes.new('ShaderNodeEmission'); neufs.append(e); i = b.inputs['Base Color']
        if i.links: nt.links.new(i.links[0].from_socket, e.inputs[0])
        else: e.inputs[0].default_value = i.default_value
        decoupe(nt, b, e.outputs[0], s, neufs)
    def normale(nt, b, s, neufs):
        g = nt.nodes.new('ShaderNodeNewGeometry'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = v.inputs[2].default_value = (.5, .5, .5); e = nt.nodes.new('ShaderNodeEmission'); neufs += [g, v, e]; nt.links.new(g.outputs['Normal'], v.inputs[0]); nt.links.new(v.outputs[0], e.inputs[0]); decoupe(nt, b, e.outputs[0], s, neufs)
    def decoupe(nt, b, so, s, neufs):
        i = b.inputs['Alpha']
        if not i.links: nt.links.new(so, s.inputs[0]); return
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader'); neufs += [t, x]; nt.links.new(i.links[0].from_socket, x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(so, x.inputs[2]); nt.links.new(x.outputs[0], s.inputs[0])
    AO, CO, NO = passe('o', ombrer), passe('c', couleur), passe('n', normale)
    for k in range(16):
        y, x = (gi * 2 + k // 8) * C, k % 8 * C; al = CO[k][..., 3:]; dm = lambda q: q[..., :3] / np.maximum(q[..., 3:], 1e-3); planche[y:y + C, x:x + C] = np.concatenate([dm(CO[k]), al], -1); relief[y:y + C, x:x + C] = np.concatenate([dm(NO[k]), np.clip(dm(AO[k])[..., :1] / .8, 0, 1)], -1)
    print(os.path.basename(f), infos[-1], 'couleur', planche[gi * 2 * C:(gi * 2 + 1) * C][planche[gi * 2 * C:(gi * 2 + 1) * C, :, 3] > .5][:, :3].mean(0).round(3))
import cv2
def etaler(rgb, a):                                                            # la couleur déborde sous la découpe : pas de liseré
    w = (a > .3).astype(np.float32); o = rgb * w[..., None]
    for s in (2, 6, 18): f = cv2.GaussianBlur(o, (0, 0), s); g = cv2.GaussianBlur(w, (0, 0), s); m = w < .5; o[m] = (f / np.maximum(g, 1e-4)[..., None])[m]; w = np.maximum(w, (g > .02).astype(np.float32))
    return o
a = planche[..., 3]; rgb = np.clip(etaler(planche[..., :3], a), 0, 1) ** (1 / 2.2)
Image.fromarray(np.uint8(np.concatenate([rgb, a[..., None]], -1) * 255 + .5)).save(OUT + '/arbres.webp', quality=84, method=6, alpha_quality=80, exact=True)
n = etaler(relief[..., :3], a); ao = etaler(relief[..., 3:].repeat(3, -1), a)[..., 0]
# relief rangé en deux voies (x, y), z se retrouve ; la troisième garde les creux
Image.fromarray(np.uint8(np.clip(np.stack([n[..., 0], n[..., 1], ao], -1), 0, 1) * 255 + .5)).save(OUT + '/arbres-n.webp', quality=80, method=6); print(infos)
