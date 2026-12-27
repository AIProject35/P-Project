// Moteur : rendu HDR, halos, traînées, chargement, lumière commune du stade. Axe z vers le haut, unités en mètres.
import * as T from '../lib/three.min.js';
export { T };
// formes 3D compactes, rangées en texte pour être servies partout
export async function octets(nom) { const [t] = await (await fetch(`assets/${nom}-formes.json`)).json(), s = atob(t), o = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) o[i] = s.charCodeAt(i); return o.buffer }
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lisse = t => t * t * (3 - 2 * t), rampe = (x, a, b) => lisse(clamp((x - a) / (b - a))), mel = (a, b, t) => a + (b - a) * t;
export const mobile = matchMedia('(max-width: 760px), (max-aspect-ratio: 9/10)').matches, calme = matchMedia('(prefers-reduced-motion: reduce)').matches;

// uniformes partagés par toutes les matières
export const U = { uT: { value: 0 }, uJour: { value: 1 }, uB: { value: new Float32Array(48).fill(1) }, uJoie: { value: 0 }, uOeil: { value: new T.Vector3() }, uCentre: { value: new T.Vector3(0, 0, 1e5) }, uRayon: { value: 0 }, uRouge: { value: 0 }, uCle: { value: new T.Vector3(-46, -30, 38) }, uOmb: { value: null }, uOmbM: { value: new T.Matrix4() }, uOmbK: { value: 0 }, uOmbL: { value: new T.Vector2(.02, 140) } };

// heure bleue : la braise du couchant vient de l'ouest ; le projecteur principal (uCle) est choisi à contre-jour du spectateur
const SOIR = /* glsl */`
const vec3 SOIR = vec3(-.862, .421, .281);
float hb(vec2 i) { return fract(sin(dot(i, vec2(127.1, 311.7))) * 43758.5453); }
float bruit(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hb(i), hb(i + vec2(1., 0.)), f.x), mix(hb(i + vec2(0., 1.)), hb(i + 1.), f.x), f.y); }
float nuage(vec2 p) { return bruit(p) * .53 + bruit(p * 2.1 + 7.) * .30 + bruit(p * 4.3 + 3.) * .17; }`;
export const LUM = SOIR + /* glsl */`
uniform float uJour, uRouge; uniform vec3 uCle, uOeil;
float projo(vec3 p, vec3 n, vec3 L, float w) { vec3 d = L - p; float r2 = dot(d, d); return max(dot(n, d) * inversesqrt(r2) * (1. - w) + w, 0.) / (1. + r2 / 3000.); }
vec3 eclaireS(vec3 p, vec3 n, float s) {
  float g = smoothstep(37., 47., max(abs(p.x), abs(p.y) - 18.5));
  float nuitR = 1. - min(uRouge, 1.) * .62; vec3 c = vec3(1., .962, .89) * 2.75 * nuitR * s * projo(p, n, uCle, .05);
  c += vec3(.78, .88, 1.) * nuitR * (.62 * projo(p, n, vec3(-uCle.x, uCle.y, 38.), .15) + .72 * projo(p, n, vec3(uCle.x, -uCle.y, 38.), .15) + .50 * projo(p, n, vec3(-uCle.xy, 38.), .15) + .42 * (projo(p, n, vec3(0., 65., 38.), .15) + projo(p, n, vec3(0., -65., 38.), .15)));
  float bal = g * smoothstep(6.8, 11.8, p.z) * step(p.z, 14.4); c *= 1. - .74 * bal; c += vec3(1., .70, .42) * .13 * bal;
  vec3 b = normalize(vec3(-p.x, -p.y * .6, -p.z * .9)); c += vec3(.40, .80, .30) * .20 * g * max(dot(n, b) * .6 + .4, 0.) + vec3(.12, .34, .06) * (1. - g) * max(.35 - n.z * .65, 0.);
  c += vec3(.115, .145, .235) * (n.z * .5 + .6) * (1. - .5 * bal);
  c += vec3(1., .40, .12) * .34 * max(dot(n, SOIR) * .8 + .2, 0.) * smoothstep(8., 36., p.z);
  c += vec3(1., .06, .02) * uRouge * (.5 + 1.1 * exp(-dot(p.xy - vec2(0., sign(p.y) * 66.), p.xy - vec2(0., sign(p.y) * 66.)) / 1400.)) * (.6 + .4 * n.z);
  return c * uJour;
}
vec3 eclaire(vec3 p, vec3 n) { return eclaireS(p, n, 1.); }
// reflet d'une source : large sur une matière mate, serré sur une matière lisse
float pic(vec3 n, vec3 v, vec3 l, float a) { vec3 h = normalize(v + l); float q = max(dot(n, h), 0.), d = q * q * (a * a - 1.) + 1.; return a * a / (12.57 * d * d) * smoothstep(0., .2, dot(n, l)); }
vec3 eclat(vec3 p, vec3 n, vec3 v, float ru, float s) { float a = ru * ru, k = 0.; vec3 d = uCle - p; k += 1.35 * s * pic(n, v, normalize(d), a); d = vec3(uCle.x, -uCle.y, 38.) - p; k += .8 * pic(n, v, normalize(d), a); d = vec3(-uCle.x, uCle.y, 38.) - p; k += .5 * pic(n, v, normalize(d), a); d = vec3(-uCle.xy, 38.) - p; k += .5 * pic(n, v, normalize(d), a); return (vec3(1., .97, .93) * k + vec3(1., .10, .04) * uRouge * .3 * pic(n, v, normalize(vec3(0., sign(p.y) * 66., 14.) - p), max(a, .1))) * uJour; }
// l'air du stade : plus c'est loin, plus c'est pâle
vec3 air(vec3 c, vec3 p) { float d = distance(p, uOeil) * min(1., 46. / max(uOeil.z, 1.)), k = (1. - exp(-d / 560.)) * .92; return mix(c, (vec3(.105, .135, .20) * (.75 + .5 * smoothstep(0., 30., p.z)) + vec3(.55, .03, .015) * uRouge) * uJour, k); }`;
// vraies ombres du projecteur principal : nettes au contact, plus douces en s'éloignant
export const OMBRE = /* glsl */`
// relief tiré de la matière elle-même
vec3 bosse(vec3 p, vec3 n, float h, float k) { vec3 x = dFdx(p), y = dFdy(p), a = cross(y, n), b = cross(n, x); float d = dot(x, a); vec3 g = sign(d) * (dFdx(h) * a + dFdy(h) * b); return normalize(abs(d) * n - k * g + n * 1e-9); }
uniform highp sampler2D uOmb; uniform mat4 uOmbM; uniform float uOmbK; uniform vec2 uOmbL;
float ombre(vec3 p, vec3 n) { if (uOmbK < .01) return 1.; vec3 q = (uOmbM * vec4(p + n * .035, 1.)).xyz; vec2 b = min(q.xy, 1. - q.xy); float bord = smoothstep(.0, .04, min(b.x, b.y)); if (bord <= 0. || q.z > 1.) return 1.;
  float t = 6.2832 * fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453), z = q.z - .05 / uOmbL.y, m = 0., nb = 0.; vec2 e = vec2(cos(t), sin(t));
  for (int i = 0; i < 6; i++) { float r = sqrt((float(i) + .5) / 6.); vec2 o = e * r * .42 * uOmbL.x; e = mat2(-.7374, .6755, -.6755, -.7374) * e; float d = texture2D(uOmb, q.xy + o).r; if (d < z) { m += d; nb += 1.; } }
  if (nb < .5) return 1.; float w = clamp((z - m / nb) * uOmbL.y * .055, .018, .34) * uOmbL.x, s = 0.;
  for (int i = 0; i < 9; i++) { float r = sqrt((float(i) + .5) / 9.); s += step(z, texture2D(uOmb, q.xy + e * r * w).r); e = mat2(-.7374, .6755, -.6755, -.7374) * e; }
  return mix(1., s / 9., uOmbK * bord); }`;
export const BRUME = SOIR + /* glsl */`uniform vec3 uOeil;
vec3 horizon(vec3 d) { float s = max(dot(normalize(d.xy + 1e-5), normalize(SOIR.xy)) * .5 + .5, 0.); s *= s; return mix(vec3(.034, .050, .105), vec3(.36, .185, .215), s * s * .85); }
/* la couleur du sol perdu au loin, k = distance ; la lueur du couchant y avale l'horizon */
vec3 lointain(vec3 v, float b, float k) { float s = max(dot(normalize(v.xy + 1e-5), normalize(SOIR.xy)) * .5 + .5, 0.); s *= s; return mix(horizon(v) * mix(vec3(.46, .52, .66), vec3(.94), exp(-max(b, 0.) * 24.) * k), vec3(.030, .046, .108), smoothstep(.0, .22, b)) + mix(vec3(.030, .036, .075), vec3(1.08, .40, .125), s * s) * exp(-max(b, 0.) * 25.) * k; }
vec3 brume(vec3 c, vec3 p) { float d = distance(p, uOeil); vec3 h = lointain(p - uOeil, (uOeil.z - p.z) / d, smoothstep(900., 5600., d)); return mix(c, h, (1. - exp(-pow(d / 4300., 1.4))) * .96 * exp(-max(p.z, 0.) / 900.)); }`;

export const matiere = (vertexShader, fragmentShader, o = {}) => { const { uniforms = {}, ...r } = o; const ca = '#define ca(x) ((x) * (x))\n'; return new T.ShaderMaterial({ vertexShader: ca + vertexShader, fragmentShader: ca + fragmentShader, uniforms: { ...U, ...uniforms }, toneMapped: false, ...r }) };

// certains navigateurs ignorent l'option « flipY » : on vérifie une fois, sinon on retourne l'image dans une toile
let retourne; const saitRetourner = () => retourne ??= (async () => { try { const c = document.createElement('canvas'); c.width = 1; c.height = 2; const x = c.getContext('2d'); x.fillStyle = '#f00'; x.fillRect(0, 0, 1, 1); x.fillStyle = '#00f'; x.fillRect(0, 1, 1, 1); const b = await new Promise(r => c.toBlob(r)), i = await createImageBitmap(b, { imageOrientation: 'flipY' }); x.drawImage(i, 0, 0); return x.getImageData(0, 0, 1, 1).data[2] > 128 } catch { return false } })();
export async function image(nom, o = {}) {
  const b = await (await fetch('assets/' + nom)).blob(); let im; if (await saitRetourner()) im = await createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); else { const i = await createImageBitmap(b); im = document.createElement('canvas'); im.width = i.width; im.height = i.height; const x = im.getContext('2d'); x.scale(1, -1); x.drawImage(i, 0, -i.height) } const t = new T.Texture(im);
  t.colorSpace = o.brut ? T.NoColorSpace : T.SRGBColorSpace; t.wrapS = t.wrapT = o.bord ? T.ClampToEdgeWrapping : T.RepeatWrapping; t.minFilter = o.net ? T.LinearFilter : T.LinearMipmapLinearFilter; t.generateMipmaps = !o.net; t.anisotropy = o.aniso || 1; t.flipY = false; t.needsUpdate = true; return t;
}
export function toile(w, h, dessin, o = {}) { const c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d'); dessin(x, w, h); const t = new T.CanvasTexture(c); t.colorSpace = o.brut ? T.NoColorSpace : T.SRGBColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = o.aniso || 4; t.redessine = f => { f(x, w, h); t.needsUpdate = true }; return t }

export function creerRendu(canvas) {
  const r = new T.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'high-performance', stencil: false }); r.toneMapping = T.NoToneMapping; r.outputColorSpace = T.LinearSRGBColorSpace; r.autoClear = false; r.info.autoReset = false;
  const scene = new T.Scene(), cam = new T.PerspectiveCamera(50, 1, .12, 30000); cam.up.set(0, 0, 1); const plein = new T.Mesh(new T.PlaneGeometry(2, 2)), so = new T.Scene(), co = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); plein.frustumCulled = false; so.add(plein);
  const opt = { type: T.HalfFloatType, depthBuffer: false, generateMipmaps: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }; let base, B = [], demi = [], W = 0, H = 0, q = 1;
  const V = 'varying vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0., 1.); }', mk = (f, u) => new T.ShaderMaterial({ vertexShader: V, fragmentShader: '#define ca(x) ((x) * (x))\nvarying vec2 v;' + f, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false });
  const bas = mk(`uniform sampler2D t; uniform vec2 p; uniform float s; void main() { vec3 c = texture2D(t, v).rgb * 4.; c += texture2D(t, v + p * vec2(1.,1.)).rgb + texture2D(t, v + p * vec2(-1.,1.)).rgb + texture2D(t, v + p * vec2(1.,-1.)).rgb + texture2D(t, v - p).rgb; c /= 8.; if (s > 0.) { c = min(c, vec3(24.)); float l = max(c.r, max(c.g, c.b)); c *= smoothstep(s, s * 2.6, l); } gl_FragColor = vec4(c, 1.); }`, { t: { value: null }, p: { value: new T.Vector2() }, s: { value: 0 } });
  const haut = mk(`uniform sampler2D t, b; uniform vec2 p; uniform float k; void main() { vec3 c = texture2D(t, v + p * vec2(-1.,0.)).rgb * 2. + texture2D(t, v + p * vec2(1.,0.)).rgb * 2. + texture2D(t, v + p * vec2(0.,1.)).rgb * 2. + texture2D(t, v + p * vec2(0.,-1.)).rgb * 2. + texture2D(t, v + p).rgb + texture2D(t, v - p).rgb + texture2D(t, v + p * vec2(1.,-1.)).rgb + texture2D(t, v + p * vec2(-1.,1.)).rgb; gl_FragColor = vec4(texture2D(b, v).rgb + c / 12. * k, 1.); }`, { t: { value: null }, b: { value: null }, p: { value: new T.Vector2() }, k: { value: .9 } });
  const F = { t: { value: null }, b: { value: null }, uFuite: { value: 0 }, uHalo: { value: .5 }, uExpo: { value: 1 }, uT: U.uT, uVoile: { value: new T.Vector4(.5, .42, .5, 0) }, uTeinte: { value: new T.Vector4(0, 0, 0, 0) }, uAsp: { value: 1 }, uPoint: { value: new T.Vector2(.5, .5) }, prof: { value: null }, creux: { value: null }, doux: { value: null }, uCreux: { value: 0 }, uLent: { value: new T.Vector4(10, 0, 0, 0) }, uPl: { value: new T.Vector2(1, 1) } };
  /* l'objectif et les creux, à demi-taille, d'après la distance de chaque point */
  const PL = 'uniform highp sampler2D prof; uniform vec2 uPl; float loin(vec2 u) { return uPl.x / (uPl.y - texture2D(prof, u).r); }\n', LENT = 'uniform vec4 uLent; float flou(float z) { return min(max(abs(1. / z - 1. / uLent.x) - uLent.w, 0.) * uLent.y, uLent.z); }\n';
  const L = { prof: F.prof, uPl: F.uPl, uLent: F.uLent, uTan: { value: new T.Vector2() }, p: { value: new T.Vector2() }, t: { value: null }, uE: { value: 1 } };
  const creuser = mk(PL + `uniform vec2 uTan, p; vec3 pos(vec2 u) { float z = loin(u); return vec3((u * 2. - 1.) * uTan * z, z); }
    void main() { vec3 o = pos(v); if (o.z > 95.) { gl_FragColor = vec4(1., min(o.z, 6e4), 0., 1.); return; } vec3 a = pos(v + vec2(p.x, 0.)) - o, b = o - pos(v - vec2(p.x, 0.)), c = pos(v + vec2(0., p.y)) - o, d = o - pos(v - vec2(0., p.y)); vec3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(c.z) < abs(d.z) ? c : d)); if (dot(n, o) > 0.) n = -n;
      vec2 g = mod(gl_FragCoord.xy - .5, 4.); float k = mod(g.x * 5. + g.y * 7. + mod(g.x * g.y, 3.) * 2., 16.), f = 6.2832 * k / 16., R = mix(.42, 1.5, smoothstep(5., 60., o.z)), s = 0.; vec2 e = vec2(cos(f), sin(f)), q = min(R / (2. * o.z * uTan), vec2(.16));
      for (int i = 0; i < 10; i++) { float r = (float(i) + .35 + fract(k * .618) * .6) / 10.; vec3 w = pos(v + e * q * r) - o; float l = length(w) + 1e-4; s += max(dot(w, n) / l - .10 - .0012 * o.z / R, 0.) * (1. - smoothstep(R * .7, R * 1.6, l)); e = mat2(-.7374, .6755, -.6755, -.7374) * e; }
      gl_FragColor = vec4(mix(clamp(1. - s / 10. * 2.6, 0., 1.), 1., smoothstep(45., 95., o.z)), o.z, 0., 1.); }`, L);
  const lisser = mk(`uniform sampler2D t; uniform vec2 p; void main() { vec2 c = texture2D(t, v).rg; float s = 0., n = 0.; for (int y = -2; y < 2; y++) for (int x = -2; x < 2; x++) { vec2 g = texture2D(t, v + (vec2(float(x), float(y)) + .5) * p).rg; float w = max(0., 1. - abs(g.g - c.g) / (.12 + c.g * .03)) + 1e-3; s += g.r * w; n += w; } gl_FragColor = vec4(s / n, c.g, 0., 1.); }`, L);
  const reduire = mk(PL + LENT + `uniform sampler2D t; uniform vec2 p; void main() { vec3 c = vec3(0.); float z = 1e9; for (int i = 0; i < 4; i++) { vec2 u = v + p * vec2(i == 1 || i == 3 ? .25 : -.25, i > 1 ? .25 : -.25); vec3 g = texture2D(t, u).rgb; c += g.r >= 0. && g.g >= 0. && g.b >= 0. ? min(g, vec3(18.)) : vec3(.02); z = min(z, loin(u)); } gl_FragColor = vec4(c * .25, (z < uLent.x ? -1. : 1.) * flou(z)); }`, L);
  const fondre = mk(LENT + `uniform sampler2D t; uniform vec2 p; uniform float uE; void main() { vec4 o = texture2D(t, v); float c0 = abs(o.a) * uE, n = 1., av = o.a < 0. ? smoothstep(.4, 1.4, c0) : 0., r = .7, m = uLent.z * uE, f = .6; vec3 c = o.rgb; vec2 e = vec2(cos(f), sin(f));
      for (int i = 0; i < 44; i++) { if (r > m) break; vec4 g = texture2D(t, v + e * r * p); float a = abs(g.a) * uE; if (g.a > 0.) a = min(a, c0 * 1.6 + .2); float w = smoothstep(r - .7, r + .7, a); c += mix(c / n, g.rgb, w); av += g.a < 0. ? w * smoothstep(.4, 1.4, a) : 0.; n += 1.; r += .8 / r + .12; e = mat2(-.7374, .6755, -.6755, -.7374) * e; }
      gl_FragColor = vec4(c / n, clamp(av / n * 2.2, 0., 1.)); }`, L);
  const poser = mk(`uniform sampler2D t; uniform vec2 p; void main() { vec4 s = vec4(0.); for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) s += texture2D(t, v + (vec2(float(x), float(y)) - 1.5) * p); gl_FragColor = s / 16.; }`, L); Object.assign(poser, { transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor });
  const fin = mk(PL + LENT + `uniform sampler2D t, b, creux, doux; uniform float uCreux; uniform float uFuite, uHalo, uExpo, uT, uAsp; uniform vec4 uVoile, uTeinte; uniform vec2 uPoint;
    float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    vec3 aces(vec3 x) { x = mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777) * x; x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602) * x, 0., 1.); }
    void main() { vec3 c; if (uFuite > .002) { c = vec3(0.); float s = 0., j = h(v * 917. + fract(uT)); for (int i = 0; i < 14; i++) { float k = (float(i) + j) / 14.; float w = 1. - k * .6; vec3 g = texture2D(t, uPoint + (v - uPoint) * (1. - uFuite * k)).rgb; c += (g.r >= 0. && g.g >= 0. && g.b >= 0. ? min(g, vec3(30.)) : vec3(.05)) * w; s += w; } c /= s; } else c = texture2D(t, v).rgb;
      if (uCreux > .01) { /* à demi-taille : on ne prend que les voisins à la même distance, sinon les bords scintillent */ vec2 pc = 1. / vec2(textureSize(creux, 0)), u0 = (floor(v / pc - .5) + .5) * pc; vec2 G[4]; for (int i = 0; i < 4; i++) G[i] = texture2D(creux, u0 + pc * vec2(i & 1, i >> 1)).rg; float a = 0.; for (int k = 0; k < 5; k++) { float z0 = loin(v + pc * .42 * (k == 1 ? vec2(1., 0.) : k == 2 ? vec2(-1., 0.) : k == 3 ? vec2(0., 1.) : k == 4 ? vec2(0., -1.) : vec2(0.))), s = 0., n0 = 0.; for (int i = 0; i < 4; i++) { float w = 1. / (.02 * z0 + abs(G[i].g - z0)); s += G[i].r * w; n0 += w; } a += s / n0 * .2; } float l = max(c.r, max(c.g, c.b)); a = mix(1., a, uCreux * (1. - smoothstep(.55, 1.6, l) * .75)); c *= mix(vec3(a), pow(vec3(max(a, 1e-3)), vec3(.88, 1.02, 1.08)), .7); }
      if (uLent.y > 0.) { float z = loin(v), k = smoothstep(.5, 2.2, flou(z)); vec4 s = texture2D(doux, v); c = mix(c, s.rgb, max(k, s.a * smoothstep(.0, .4, s.a))); }
      c += texture2D(b, v).rgb * uHalo * (1. + uFuite * 1.5); c = mix(c, uVoile.rgb, uVoile.a); c *= uExpo; vec2 q = (v - .5) * vec2(min(uAsp, 1.), min(1. / uAsp, 1.)) * 1.55; c *= 1. - .34 * smoothstep(.35, 1.3, length(q)); c = aces(c * 1.22); c = pow(c, vec3(1. / 2.2)); float l = dot(c, vec3(.2126, .7152, .0722)); c = mix(vec3(l), c, 1.12); c = clamp(mix(c, c * c * (3. - 2. * c), .30), 0., 1.); c = mix(c, uTeinte.rgb, uTeinte.a); c += (h(v * 811. + fract(uT * 1.7)) - .5) * .020; gl_FragColor = vec4(c, 1.); }`, F);
  const passe = (m, cible) => { plein.material = m; r.setRenderTarget(cible); r.render(so, co) };
  function taille(w, h, d) {
    W = Math.max(2, Math.round(w * d)); H = Math.max(2, Math.round(h * d)); r.setPixelRatio(1); r.setSize(W, H, false); base?.depthTexture?.dispose(); base?.dispose(); demi.forEach(x => x.dispose()); demi = []; B.forEach(x => { x.monte?.dispose(); x.dispose() }); base = new T.WebGLRenderTarget(W, H, { ...opt, depthBuffer: true, samples: 4 }); base.depthTexture = new T.DepthTexture(W, H, T.UnsignedIntType); demi = [0, 1, 2, 3].map(() => new T.WebGLRenderTarget(Math.max(2, W >> 1), Math.max(2, H >> 1), opt)); B = []; let a = W >> 1, b = H >> 1; for (let i = 0; i < 6 && a > 6 && b > 6; i++) { B.push(new T.WebGLRenderTarget(a, b, opt)); a >>= 1; b >>= 1 }
    cam.aspect = cam2.aspect = w / h; cam2.updateProjectionMatrix(); F.uAsp.value = w / h; q = d;
  }
  // second calque, avec sa propre caméra : le billet, posé devant le stade
  const scene2 = new T.Scene(), fondSc = new T.Scene(), cam2 = new T.PerspectiveCamera(30, 1, .1, 60);
  // image en direct du terrain pour l'écran géant
  const camTV = new T.PerspectiveCamera(16, 512 / 240, 1, 400), tv = new T.WebGLRenderTarget(512, 240, { ...opt, depthBuffer: true, samples: 0 }); camTV.up.set(0, 0, 1); camTV.layers.set(1);
  function direct() { r.setRenderTarget(tv); r.setClearColor(0x050405, 1); r.clear(); r.render(scene, camTV); r.setClearColor(0, 1) }
  // vue depuis le projecteur principal, pour les ombres
  const NO = mobile ? 1536 : 2048, camO = new T.OrthographicCamera(-1, 1, 1, -1, 1, 140), omb = new T.WebGLRenderTarget(NO, NO, { depthBuffer: true, generateMipmaps: false, minFilter: T.NearestFilter, magFilter: T.NearestFilter }), vide = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1), dO = new T.Vector3(), mO = new T.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1); vide.needsUpdate = true; omb.depthTexture = new T.DepthTexture(NO, NO, T.UnsignedIntType); camO.layers.set(2); camO.up.set(0, 0, 1); U.uOmb.value = vide;
  function ombrer(c, rayon) { if (!c) { U.uOmb.value = vide; U.uOmbK.value = 0; return } dO.copy(U.uCle.value).sub(c).normalize(); camO.position.copy(c).addScaledVector(dO, 70); camO.lookAt(c); camO.left = camO.bottom = -rayon; camO.right = camO.top = rayon; camO.updateProjectionMatrix(); camO.updateMatrixWorld(); U.uOmb.value = vide; U.uOmbK.value = 0; r.setRenderTarget(omb); r.clear(); scene.userData.ombre?.(true); r.render(scene, camO); scene.userData.ombre?.(false); U.uOmbM.value.copy(mO).multiply(camO.projectionMatrix).multiply(camO.matrixWorldInverse); U.uOmbL.value.set(1 / (2 * rayon), 139); U.uOmb.value = omb.depthTexture; U.uOmbK.value = 1 }
  // la rue mouillée : la même scène vue depuis dessous le sol, floue là où le sol est rugueux
  let mir = null; const camM = new T.PerspectiveCamera(); camM.layers.set(3); camM.up.set(0, 0, -1); const mM = new T.Matrix4(), vM = new T.Vector3();
  function refleter(z, u) { const w = Math.max(8, W >> 1), h = Math.max(8, H >> 1); if (!mir || mir.width !== w || mir.height !== h) { mir?.dispose(); mir = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, depthBuffer: true, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter }) }
    camM.position.set(cam.position.x, cam.position.y, 2 * z - cam.position.z); cam.getWorldDirection(vM); vM.z *= -1; vM.add(camM.position); camM.lookAt(vM); camM.updateMatrixWorld(); camM.projectionMatrix.copy(cam.projectionMatrix); camM.projectionMatrixInverse.copy(cam.projectionMatrixInverse); u.miroirK.value = 0; u.miroir.value = null; const o = U.uOeil.value.clone(); U.uOeil.value.copy(camM.position); r.setRenderTarget(mir); r.clear(); r.render(scene, camM); U.uOeil.value.copy(o); u.miroirM.value.copy(mO).multiply(camM.projectionMatrix).multiply(camM.matrixWorldInverse); u.miroir.value = mir.texture; u.miroirK.value = 1 }
  // photo prise depuis un siège, pour le billet
  function photo(w, h, p, t, fov) {
    const c = new T.PerspectiveCamera(fov, w / h, .3, 9000); c.up.set(0, 0, 1); c.position.copy(p); c.lookAt(t); c.updateMatrixWorld(); const o = U.uOeil.value.clone(); U.uOeil.value.copy(p); const a = new T.WebGLRenderTarget(w, h, { ...opt, depthBuffer: true, samples: 4 }), z = new T.WebGLRenderTarget(w, h, { type: T.UnsignedByteType, depthBuffer: false }), v = [F.uFuite.value, F.uHalo.value, F.uVoile.value.w, F.uTeinte.value.w, F.uAsp.value];
    r.setRenderTarget(a); r.clear(); r.render(scene, c); F.t.value = F.b.value = a.texture; F.uCreux.value = F.uLent.value.y = 0; F.uFuite.value = F.uHalo.value = F.uVoile.value.w = F.uTeinte.value.w = 0; F.uAsp.value = w / h; passe(fin, z); [F.uFuite.value, F.uHalo.value, F.uVoile.value.w, F.uTeinte.value.w, F.uAsp.value] = v; U.uOeil.value.copy(o);
    const d = new Uint8Array(w * h * 4); r.readRenderTargetPixels(z, 0, 0, w, h, d); r.setRenderTarget(null); a.dispose(); z.dispose(); const k = document.createElement('canvas'); k.width = w; k.height = h; const x = k.getContext('2d'), im = x.createImageData(w, h); for (let y = 0; y < h; y++) im.data.set(d.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4); x.putImageData(im, 0, 0); return k;
  }
  function rendre(o = {}) {
    r.info.reset(); if (o.nuages) { r.setRenderTarget(demi[2]); r.setClearAlpha(0); r.clear(); r.render(o.nuages, cam); r.setClearAlpha(1) } r.setRenderTarget(base); r.clear(); if (o.espace) { r.render(o.espace, cam); r.clearDepth() } else if (o.monde !== false) r.render(scene, cam); if (o.nuages) { L.t.value = demi[2].texture; L.p.value.set(1 / demi[2].width, 1 / demi[2].height); passe(poser, base) } if (o.billet) { if (o.flou) { /* le stade, flou, derrière le billet */ F.prof.value = base.depthTexture; const n = cam.near, f = cam.far; F.uPl.value.set(n * f / (f - n), f / (f - n)); F.uLent.value.set(.2, 1e3, .016 * H * o.flou, 0); L.p.value.set(1 / demi[2].width, 1 / demi[2].height); L.uE.value = .5; L.t.value = base.texture; passe(reduire, demi[2]); L.t.value = demi[2].texture; passe(fondre, demi[3]); L.t.value = demi[3].texture; r.setRenderTarget(demi[2]); r.clear(); passe(poser, demi[2]); o.derriere.value = demi[2].texture; r.setRenderTarget(base) } r.render(fondSc, cam2); r.clearDepth(); r.render(scene2, cam2) } let src = base.texture, sw = W, sh = H;
    B.forEach((x, i) => { bas.uniforms.t.value = src; bas.uniforms.p.value.set(1 / sw, 1 / sh); bas.uniforms.s.value = i ? 0 : 1.35; passe(bas, x); src = x.texture; sw = x.width; sh = x.height });
    for (let i = B.length - 2; i >= 0; i--) { const s = B[i + 1]; haut.uniforms.t.value = i === B.length - 2 ? s.texture : s.monte.texture; haut.uniforms.b.value = B[i].texture; haut.uniforms.p.value.set(1 / s.width, 1 / s.height); B[i].monte ||= new T.WebGLRenderTarget(B[i].width, B[i].height, opt); passe(haut, B[i].monte) }
    /* creux et mise au point : seulement sur le monde, jamais sur le billet ni sur la Terre */
    const net = o.espace || o.billet || o.monde === false, ob = o.objectif; F.uCreux.value = net ? 0 : o.creux || 0; F.uLent.value.y = 0; F.prof.value = base.depthTexture; F.creux.value = demi[1].texture; F.doux.value = demi[3].texture;
    if (!net) { const n = cam.near, f = cam.far, p = L.p.value, y = Math.tan(cam.fov * Math.PI / 360) / (cam.zoom || 1); F.uPl.value.set(n * f / (f - n), f / (f - n)); L.uTan.value.set(y * cam.aspect, y); p.set(1 / demi[0].width, 1 / demi[0].height);
      if (F.uCreux.value > .01) { passe(creuser, demi[0]); L.t.value = demi[0].texture; passe(lisser, demi[1]) }
      if (ob && ob.k > 0) { F.uLent.value.set(ob.z, ob.k * H, (ob.max || .012) * H, ob.tol || 0); L.uE.value = .5; L.t.value = base.texture; passe(reduire, demi[2]); L.t.value = demi[2].texture; passe(fondre, demi[3]) } }
    F.t.value = base.texture; F.b.value = B[0].monte.texture; passe(fin, null);
  }
  r.setClearColor(0, 1); return { r, scene, cam, scene2, fondSc, cam2, camTV, tv, direct, photo, ombrer, refleter, F, taille, rendre, get q() { return q } };
}
