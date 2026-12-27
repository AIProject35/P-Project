"""Personnages Rocketbox (Microsoft, licence MIT) : squelette réduit à 28 os, corps et gestes d'acteurs.
   Repère : x devant, y gauche, z haut, en mètres."""
import os, glob
import numpy as np
R = os.environ.get('ROCKETBOX', '/home/user/microsoft/microsoft-rocketbox') + '/Assets/'
FANS = ['Adults/Female_Adult_01', 'Adults/Male_Adult_06', 'Adults/Female_Adult_08', 'Adults/Male_Adult_04', 'Adults/Male_Adult_01', 'Adults/Female_Adult_12', 'Adults/Male_Adult_05', 'Adults/Male_Adult_10', 'Adults/Female_Adult_04', 'Adults/Male_Adult_12', 'Professions/Delivery_Male_01', 'Adults/Female_Adult_17', 'Adults/Male_Adult_09', 'Adults/Male_Adult_18', 'Children/Male_Child_01', 'Adults/Male_Adult_16', 'Adults/Female_Adult_14', 'Adults/Male_Adult_13', 'Adults/Male_Adult_17', 'Adults/Male_Adult_20']
JOUEURS = ['Professions/Sports_Male_02', 'Professions/Sports_Male_03']
TOUS = FANS + JOUEURS
OS = ['Pelvis', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [f'{c} {n}' for c in 'LR' for n in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger0', 'Finger2', 'Finger21')] + [f'{c} {n}' for c in 'LR' for n in ('Thigh', 'Calf', 'Foot', 'Toe0')]
IX = {n: i for i, n in enumerate(OS)}
PARENT = [-1, 0, 1, 2, 3, 4] + sum(([3 if k == 0 else 6 + q * 7 + (k - 1 if k < 4 else 3 if k < 6 else 5) for k in range(7)] for q in (0, 1)), []) + sum(([0 if k == 0 else 20 + q * 4 + k - 1 for k in range(4)] for q in (0, 1)), [])
def vers(n):
    """os d'origine -> os gardé"""
    n = n.split(' ', 1)[1] if ' ' in n else n
    if n in IX: return IX[n]
    if 'Finger' in n:
        c, f = n.split(' '); f = f[6:]; return IX[f'{c} Finger0'] if f[0] == '0' else IX[f'{c} Finger21'] if len(f) > 1 else IX[f'{c} Finger2']
    return IX['Head']
fbx = lambda a: f"{R}Avatars/{a}/Export/{a.split('/')[1]}.fbx"
def tex(a, k):
    f = glob.glob(f'{R}Avatars/{a}/Textures/*_{k}.tga'); return f[0] if f else None
def geste(n):
    f = glob.glob(f'{R}Animations/*/{n}.max.fbx'); s = [x for x in f if 'static' in x]; return (s or f)[0]

def armature(bpy, f):
    av = set(bpy.data.objects); bpy.ops.wm.fbx_import(filepath=f); n = [o for o in bpy.data.objects if o not in av]; return [o for o in n if o.type == 'ARMATURE'][0], [o for o in n if o.type == 'MESH'], n
M4 = lambda m: np.array([list(r) for r in m], float)
def ortho(m):
    m = m.copy(); m[:3, :3] /= np.linalg.norm(m[:3, :3], axis=0, keepdims=True); return m
def quat(R_):
    from mathutils import Matrix
    q = Matrix(R_[:3, :3].tolist()).to_quaternion(); return np.array([q.x, q.y, q.z, q.w])
def mat(q):
    x, y, z, w = np.asarray(q) / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])

def repos(bpy, a):
    """Repos d'un personnage : matrices des 28 os (mètres) et maillages."""
    arm, me, tout = armature(bpy, fbx(a)); W = M4(arm.matrix_world); B = {b.name.split(' ', 1)[-1]: ortho(W @ M4(b.matrix_local)) for b in arm.data.bones}; return np.stack([B[n] for n in OS]), arm, me

def lire_geste(bpy, nom, n, i0=0., i1=1.):
    """n images d'un geste : rotations locales (28 quaternions) et position du bassin rapportée à sa hauteur au repos."""
    arm, me, tout = armature(bpy, geste(nom)); ac = arm.animation_data.action; f0, f1 = ac.frame_range; sc = bpy.context.scene; Q, P = [], []; W = None
    for t in np.linspace(f0 + (f1 - f0) * i0, f0 + (f1 - f0) * i1, n):
        sc.frame_set(int(t), subframe=float(t % 1)); W = M4(arm.matrix_world); G = [ortho(W @ M4(arm.pose.bones['Bip01 ' + k].matrix)) for k in OS]; Q.append([quat(np.linalg.inv(G[PARENT[i]]) @ G[i] if PARENT[i] >= 0 else G[i]) for i in range(28)]); P.append(G[0][:3, 3])
    for o in tout: bpy.data.objects.remove(o)
    return np.array(Q), np.array(P)

def poser(rep, q, p):
    """Matrices de déformation (28, 4, 4) pour le squelette au repos rep, les rotations locales q et la position du bassin p."""
    G = []
    for i in range(28):
        L = np.eye(4); L[:3, :3] = mat(q[i]); L[:3, 3] = p if PARENT[i] < 0 else (np.linalg.inv(rep[PARENT[i]]) @ rep[i])[:3, 3]; G.append(L if PARENT[i] < 0 else G[PARENT[i]] @ L)
    return np.stack([g @ np.linalg.inv(r) for g, r in zip(G, rep)])
