// Les personnages : corps réels (Rocketbox, Microsoft, licence MIT), squelette de 28 os et gestes d'acteurs rangés dans une texture lue par la carte graphique.
import { T, octets } from './monde.js';

export async function acteurs() {
  const [bin, d] = await Promise.all([octets('gens'), fetch('assets/gens.json').then(r => r.json())]), NO = d.os, NI = d.ni, clip = Object.fromEntries(d.gestes.map((g, i) => [g.nom, i]));
  const gestes = d.gestes.map(g => ({ ...g, Q: new Int16Array(bin, g.q, NI * NO * 4), P: new Float32Array(bin, g.p, NI * 3) }));
  const m4 = (x, y, z, w, a, b, c, o, i) => { const l = 1 / Math.hypot(x, y, z, w); x *= l; y *= l; z *= l; w *= l; o[i] = 1 - 2 * (y * y + z * z); o[i + 1] = 2 * (x * y - z * w); o[i + 2] = 2 * (x * z + y * w); o[i + 3] = a; o[i + 4] = 2 * (x * y + z * w); o[i + 5] = 1 - 2 * (x * x + z * z); o[i + 6] = 2 * (y * z - x * w); o[i + 7] = b; o[i + 8] = 2 * (x * z - y * w); o[i + 9] = 2 * (y * z + x * w); o[i + 10] = 1 - 2 * (x * x + y * y); o[i + 11] = c };
  const mul = (A, a, B, b, O, o) => { for (let r = 0; r < 3; r++) { const x = A[a + r * 4], y = A[a + r * 4 + 1], z = A[a + r * 4 + 2]; for (let c = 0; c < 4; c++) O[o + r * 4 + c] = x * B[b + c] + y * B[b + 4 + c] + z * B[b + 8 + c] + (c === 3 ? A[a + r * 4 + 3] : 0) } };
  const inv = (A, a, O, o) => { for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) O[o + r * 4 + c] = A[a + c * 4 + r]; for (let r = 0; r < 3; r++) O[o + r * 4 + 3] = -(O[o + r * 4] * A[a + 3] + O[o + r * 4 + 1] * A[a + 7] + O[o + r * 4 + 2] * A[a + 11]) };
  const PUBLIC = ['assis1', 'assis2', 'assis3', 'assisbravo', 'bravo', 'debout', 'joie1', 'joie2', 'joie3', 'joie4', 'joie5', 'marche'], JEU = ['attente', 'marche', 'trot', 'course', 'tir', 'plongeon', 'joie1', 'joie5'];
  let nb = 0; const gens = d.gens.map((g, i) => { const base = {}; for (const c of g.joueur ? JEU : PUBLIC) base[c] = nb++; return { ...g, i, base } });
  const L = NO * 3 * 2, H = Math.ceil(nb / 2) * NI, D = new Float32Array(L * H * 4), rep = new Float32Array(NO * 12), ri = new Float32Array(NO * 12), loc = new Float32Array(NO * 12), G = new Float32Array(NO * 12), t = new Float32Array(12), S = new Float32Array(12);
  for (const g of gens) { const R = new Float32Array(bin, g.rep, NO * 7); for (let b = 0; b < NO; b++) { m4(...R.subarray(b * 7, b * 7 + 7), rep, b * 12); inv(rep, b * 12, ri, b * 12) } for (let b = 0; b < NO; b++) if (d.parent[b] >= 0) mul(ri, d.parent[b] * 12, rep, b * 12, loc, b * 12);
    const e = rep[11] / d.ref; for (const c in g.base) { const { Q, P } = gestes[clip[c]], s = c.startsWith('assis') ? Math.sqrt(e) : e, n = g.base[c], x0 = (n % 2) * NO * 3, y0 = (n >> 1) * NI; for (let k = 0; k < NI; k++) for (let b = 0; b < NO; b++) { const q = (k * NO + b) * 4, p = d.parent[b]; m4(Q[q], Q[q + 1], Q[q + 2], Q[q + 3], p < 0 ? P[k * 3] * s : loc[b * 12 + 3], p < 0 ? P[k * 3 + 1] * s : loc[b * 12 + 7], p < 0 ? P[k * 3 + 2] * s : loc[b * 12 + 11], t, 0); if (p < 0) G.set(t, b * 12); else mul(G, p * 12, t, 0, G, b * 12); mul(G, b * 12, ri, b * 12, S, 0); D.set(S, ((y0 + k) * L + x0 + b * 3) * 4) } } }
  const os = new T.DataTexture(D, L, H, T.RGBAFormat, T.FloatType); os.minFilter = os.magFilter = T.NearestFilter; os.generateMipmaps = false; os.needsUpdate = true;
  const al = x => x + (4 - x % 4) % 4;
  // géométrie d'une personne, prête à être répétée
  const lire = ({ v, t: nt, o }) => { let p = o; const li = (Ty, k, n) => { const a = new Ty(bin, p, n * k); p = al(p + n * k * Ty.BYTES_PER_ELEMENT); return a }; return { v, V: li(Int16Array, 3, v), N: li(Int8Array, 3, v), Uv: li(Uint16Array, 2, v), M: li(Uint8Array, 2, v), B: li(Uint8Array, 4, v), W: li(Uint8Array, 4, v), I: li(Uint16Array, 3, nt) } };
  // corps en tenue + tête d'une autre personne
  const greffe = (c, h) => { const n = new Int32Array(c.v).fill(-1), g = []; let v = 0; for (let i = 0; i < c.v; i++) if (!c.M[i * 2]) { n[i] = v++; g.push(i) } const j = (k, w) => { const a = new c[k].constructor((v + h.v) * w); g.forEach((i, m) => { for (let q = 0; q < w; q++) a[m * w + q] = c[k][i * w + q] }); a.set(h[k], v * w); return a }, I = []; for (let i = 0; i < c.I.length; i += 3) if (n[c.I[i]] >= 0 && n[c.I[i + 1]] >= 0 && n[c.I[i + 2]] >= 0) I.push(n[c.I[i]], n[c.I[i + 1]], n[c.I[i + 2]]); h.I.forEach(i => I.push(i + v)); return { v: v + h.v, V: j('V', 3), N: j('N', 3), Uv: j('Uv', 2), M: j('M', 2), B: j('B', 4), W: j('W', 4), I: new Uint16Array(I) } };
  const forme = (g, niv, tete) => { const { V, N, Uv, M, B, W, I } = tete ? greffe(lire(g[niv]), lire(tete)) : lire(g[niv]), q = new T.InstancedBufferGeometry();
    q.setAttribute('position', new T.BufferAttribute(Float32Array.from(V, x => x / 1e4), 3)); q.setAttribute('normal', new T.BufferAttribute(N, 3, true)); q.setAttribute('uv', new T.BufferAttribute(Uv, 2, true)); q.setAttribute('aM', new T.BufferAttribute(M, 2)); q.setAttribute('aO', new T.BufferAttribute(B, 4)); q.setAttribute('aW', new T.BufferAttribute(W, 4, true)); q.setIndex(new T.BufferAttribute(I, 1)); q.instanceCount = 0; return q };
  return { gens, os, forme, tetes: d.tetes, NI, duree: c => gestes[clip[c]].T, rangs: d.rangs, lum: d.gens.map(g => g.lum) };
}

// lecture du squelette : geste n (numéro), temps en tours de boucle
export const POSE = (fin = true) => /* glsl */`
uniform highp sampler2D uOs; attribute vec2 aM; attribute vec4 aO, aW;
mat4x3 os1(int b, int x, int y) { vec4 a = texelFetch(uOs, ivec2(x + b * 3, y), 0), c = texelFetch(uOs, ivec2(x + b * 3 + 1, y), 0), d = texelFetch(uOs, ivec2(x + b * 3 + 2, y), 0); return mat4x3(a.x, c.x, d.x, a.y, c.y, d.y, a.z, c.z, d.z, a.w, c.w, d.w); }
mat4x3 melos(int x, int y) { return os1(int(aO.x), x, y) * aW.x + os1(int(aO.y), x, y) * aW.y${fin ? ' + os1(int(aO.z), x, y) * aW.z + os1(int(aO.w), x, y) * aW.w' : ' + os1(int(aO.x), x, y) * (aW.z + aW.w)'}; }
mat4x3 geste(float n, float tours) { int k = int(n + .5), x = (k - (k / 2) * 2) * 84, y = (k / 2) * 24; float f = fract(tours) * 24.; int a = int(f); ${fin ? 'int b = a + 1; if (b > 23) b = 0; return melos(x, y + a) * (1. - fract(f)) + melos(x, y + b) * fract(f);' : 'return melos(x, y + a);'} }`;
