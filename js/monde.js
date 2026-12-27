// Moteur : rendu HDR, halos, traînées, chargement, lumière commune du stade. Axe z vers le haut, unités en mètres.
import * as T from '../lib/three.min.js';
export { T };
// formes 3D compactes, rangées en texte pour être servies partout
export async function octets(nom) { const [t] = await (await fetch(`assets/${nom}-formes.json`)).json(), s = atob(t), o = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) o[i] = s.charCodeAt(i); return o.buffer }
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lisse = t => t * t * (3 - 2 * t), rampe = (x, a, b) => lisse(clamp((x - a) / (b - a))), mel = (a, b, t) => a + (b - a) * t;
export const mobile = matchMedia('(max-width: 760px), (max-aspect-ratio: 9/10)').matches, calme = matchMedia('(prefers-reduced-motion: reduce)').matches;

// uniformes partagés par toutes les matières
export const U = { uT: { value: 0 }, uJour: { value: 1 }, uB: { value: new Float32Array(48).fill(1) }, uJoie: { value: 0 }, uOeil: { value: new T.Vector3() }, uCentre: { value: new T.Vector3(0, 0, 1e5) }, uRayon: { value: 0 }, uBrume: { value: new T.Color(.075, .058, .085) }, uRouge: { value: 0 } };

export const LUM = /* glsl */`
uniform float uJour, uRouge;
float projo(vec3 p, vec3 n, vec3 L) { vec3 d = L - p; float r2 = dot(d, d); d *= inversesqrt(r2); return max(dot(n, d) * .82 + .18, 0.) / (1. + r2 / 3000.); }
vec3 eclaire(vec3 p, vec3 n) {
  float g = smoothstep(37., 47., max(abs(p.x), abs(p.y) - 18.5));
  float k = projo(p, n, vec3(46., -30., 38.)) + projo(p, n, vec3(46., 30., 38.)) + projo(p, n, vec3(-46., -30., 38.)) + projo(p, n, vec3(-46., 30., 38.)) + .7 * (projo(p, n, vec3(0., 65., 38.)) + projo(p, n, vec3(0., -65., 38.)));
  vec3 c = vec3(1., .975, .93) * k * mix(.74, .66, g);
  vec3 b = normalize(vec3(-p.x, -p.y * .6, -p.z * .9)); c += vec3(.62, .80, .50) * .16 * g * max(dot(n, b) * .6 + .4, 0.);
  c += vec3(.10, .11, .17) * (n.z * .4 + .6);
  c += vec3(1., .08, .03) * uRouge * (.35 + .65 * exp(-dot(p.xy - vec2(0., sign(p.y) * 66.), p.xy - vec2(0., sign(p.y) * 66.)) / 1400.));
  return c * uJour;
}`;
export const BRUME = /* glsl */`uniform vec3 uBrume, uOeil; vec3 brume(vec3 c, vec3 p) { float d = distance(p, uOeil); return mix(c, uBrume, (1. - exp(-d / 3400.)) * .9 * exp(-max(p.z, 0.) / 900.)); }`;

export const matiere = (vertexShader, fragmentShader, o = {}) => { const { uniforms = {}, ...r } = o; return new T.ShaderMaterial({ vertexShader, fragmentShader, uniforms: { ...U, ...uniforms }, toneMapped: false, ...r }) };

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
  const opt = { type: T.HalfFloatType, depthBuffer: false, generateMipmaps: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }; let base, B = [], W = 0, H = 0, q = 1;
  const V = 'varying vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0., 1.); }', mk = (f, u) => new T.ShaderMaterial({ vertexShader: V, fragmentShader: 'varying vec2 v;' + f, uniforms: u, depthTest: false, depthWrite: false, toneMapped: false });
  const bas = mk(`uniform sampler2D t; uniform vec2 p; uniform float s; void main() { vec3 c = texture2D(t, v).rgb * 4.; c += texture2D(t, v + p * vec2(1.,1.)).rgb + texture2D(t, v + p * vec2(-1.,1.)).rgb + texture2D(t, v + p * vec2(1.,-1.)).rgb + texture2D(t, v - p).rgb; c /= 8.; if (s > 0.) { c = min(c, vec3(24.)); float l = max(c.r, max(c.g, c.b)); c *= smoothstep(s, s * 2.6, l); } gl_FragColor = vec4(c, 1.); }`, { t: { value: null }, p: { value: new T.Vector2() }, s: { value: 0 } });
  const haut = mk(`uniform sampler2D t, b; uniform vec2 p; uniform float k; void main() { vec3 c = texture2D(t, v + p * vec2(-1.,0.)).rgb * 2. + texture2D(t, v + p * vec2(1.,0.)).rgb * 2. + texture2D(t, v + p * vec2(0.,1.)).rgb * 2. + texture2D(t, v + p * vec2(0.,-1.)).rgb * 2. + texture2D(t, v + p).rgb + texture2D(t, v - p).rgb + texture2D(t, v + p * vec2(1.,-1.)).rgb + texture2D(t, v + p * vec2(-1.,1.)).rgb; gl_FragColor = vec4(texture2D(b, v).rgb + c / 12. * k, 1.); }`, { t: { value: null }, b: { value: null }, p: { value: new T.Vector2() }, k: { value: .9 } });
  const F = { t: { value: null }, b: { value: null }, uFuite: { value: 0 }, uHalo: { value: .5 }, uExpo: { value: 1 }, uT: U.uT, uVoile: { value: new T.Vector4(.5, .42, .5, 0) }, uTeinte: { value: new T.Vector4(0, 0, 0, 0) }, uAsp: { value: 1 }, uPoint: { value: new T.Vector2(.5, .5) } };
  const fin = mk(`uniform sampler2D t, b; uniform float uFuite, uHalo, uExpo, uT, uAsp; uniform vec4 uVoile, uTeinte; uniform vec2 uPoint;
    float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    vec3 aces(vec3 x) { x = mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777) * x; x = (x * (x + .0245786) - .000090537) / (x * (.983729 * x + .4329510) + .238081); return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602) * x, 0., 1.); }
    void main() { vec3 c; if (uFuite > .002) { c = vec3(0.); float s = 0., j = h(v * 917. + fract(uT)); for (int i = 0; i < 14; i++) { float k = (float(i) + j) / 14.; float w = 1. - k * .6; c += min(texture2D(t, uPoint + (v - uPoint) * (1. - uFuite * k)).rgb, vec3(30.)) * w; s += w; } c /= s; } else c = texture2D(t, v).rgb;
      c += texture2D(b, v).rgb * uHalo * (1. + uFuite * 1.5); c = mix(c, uVoile.rgb, uVoile.a); c *= uExpo; vec2 q = (v - .5) * vec2(min(uAsp, 1.), min(1. / uAsp, 1.)) * 1.55; c *= 1. - .42 * smoothstep(.25, 1.25, length(q)); c = aces(c * 1.18); c = pow(c, vec3(1. / 2.2)); c = mix(c, uTeinte.rgb, uTeinte.a); c += (h(v * 811. + fract(uT * 1.7)) - .5) * .026; gl_FragColor = vec4(c, 1.); }`, F);
  const passe = (m, cible) => { plein.material = m; r.setRenderTarget(cible); r.render(so, co) };
  function taille(w, h, d) {
    W = Math.max(2, Math.round(w * d)); H = Math.max(2, Math.round(h * d)); r.setPixelRatio(1); r.setSize(W, H, false); base?.dispose(); B.forEach(x => { x.monte?.dispose(); x.dispose() }); base = new T.WebGLRenderTarget(W, H, { ...opt, depthBuffer: true, samples: 4 }); B = []; let a = W >> 1, b = H >> 1; for (let i = 0; i < 6 && a > 6 && b > 6; i++) { B.push(new T.WebGLRenderTarget(a, b, opt)); a >>= 1; b >>= 1 }
    cam.aspect = cam2.aspect = w / h; cam2.updateProjectionMatrix(); F.uAsp.value = w / h; q = d;
  }
  // second calque, avec sa propre caméra : le billet, posé devant le stade
  const scene2 = new T.Scene(), fondSc = new T.Scene(), cam2 = new T.PerspectiveCamera(30, 1, .1, 60);
  // image en direct du terrain pour l'écran géant
  const camTV = new T.PerspectiveCamera(16, 512 / 240, 1, 400), tv = new T.WebGLRenderTarget(512, 240, { ...opt, depthBuffer: true, samples: 0 }); camTV.up.set(0, 0, 1); camTV.layers.set(1);
  function direct() { r.setRenderTarget(tv); r.setClearColor(0x050405, 1); r.clear(); r.render(scene, camTV); r.setClearColor(0, 1) }
  // photo prise depuis un siège, pour le billet
  function photo(w, h, p, t, fov) {
    const c = new T.PerspectiveCamera(fov, w / h, .3, 9000); c.up.set(0, 0, 1); c.position.copy(p); c.lookAt(t); c.updateMatrixWorld(); const o = U.uOeil.value.clone(); U.uOeil.value.copy(p); const a = new T.WebGLRenderTarget(w, h, { ...opt, depthBuffer: true, samples: 4 }), z = new T.WebGLRenderTarget(w, h, { type: T.UnsignedByteType, depthBuffer: false }), v = [F.uFuite.value, F.uHalo.value, F.uVoile.value.w, F.uTeinte.value.w, F.uAsp.value];
    r.setRenderTarget(a); r.clear(); r.render(scene, c); F.t.value = F.b.value = a.texture; F.uFuite.value = F.uHalo.value = F.uVoile.value.w = F.uTeinte.value.w = 0; F.uAsp.value = w / h; passe(fin, z); [F.uFuite.value, F.uHalo.value, F.uVoile.value.w, F.uTeinte.value.w, F.uAsp.value] = v; U.uOeil.value.copy(o);
    const d = new Uint8Array(w * h * 4); r.readRenderTargetPixels(z, 0, 0, w, h, d); r.setRenderTarget(null); a.dispose(); z.dispose(); const k = document.createElement('canvas'); k.width = w; k.height = h; const x = k.getContext('2d'), im = x.createImageData(w, h); for (let y = 0; y < h; y++) im.data.set(d.subarray((h - 1 - y) * w * 4, (h - y) * w * 4), y * w * 4); x.putImageData(im, 0, 0); return k;
  }
  function rendre(o = {}) {
    r.info.reset(); r.setRenderTarget(base); r.clear(); if (o.monde !== false) r.render(scene, cam); if (o.billet) { r.render(fondSc, cam2); r.clearDepth(); r.render(scene2, cam2) } let src = base.texture, sw = W, sh = H;
    B.forEach((x, i) => { bas.uniforms.t.value = src; bas.uniforms.p.value.set(1 / sw, 1 / sh); bas.uniforms.s.value = i ? 0 : 1.05; passe(bas, x); src = x.texture; sw = x.width; sh = x.height });
    for (let i = B.length - 2; i >= 0; i--) { const s = B[i + 1]; haut.uniforms.t.value = i === B.length - 2 ? s.texture : s.monte.texture; haut.uniforms.b.value = B[i].texture; haut.uniforms.p.value.set(1 / s.width, 1 / s.height); B[i].monte ||= new T.WebGLRenderTarget(B[i].width, B[i].height, opt); passe(haut, B[i].monte) }
    F.t.value = base.texture; F.b.value = B[0].monte.texture; passe(fin, null);
  }
  r.setClearColor(0, 1); return { r, scene, cam, scene2, fondSc, cam2, camTV, tv, direct, photo, F, taille, rendre, get q() { return q } };
}
