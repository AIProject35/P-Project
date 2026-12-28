// L'escalier : on quitte la coursive dans l'ombre, on monte, et la pelouse apparaît au bout. Repère local : l'œil assis est à l'origine, x vers la pelouse, z vers le haut.
import { T, matiere, toile } from './monde.js';

export const BOUT = -.75, SOL = -1.55, N = 14, HM = .18, PM = .42, BAS = SOL - N * HM, X0 = BOUT - .35 - N * PM, LARG = 1.32, DEPART = X0 - 2.2;
/* hauteur du sol sous un point du couloir */
export const sol = x => x >= BOUT - .35 ? SOL : x <= X0 ? BAS : BAS + (x - X0) / PM * HM;

export function couloir(tex) {
  const scene = new T.Scene(), g = new T.Group(), cam = new T.PerspectiveCamera(60, 1, .05, 60), lueur = { value: 1 }; scene.add(g);
  const P = [], Nn = [], K = [], I = []; /* k : 0 mur gauche, 1 mur droit, 2 marche, 3 contremarche, 4 plafond, 5 rampe, 6 néon, 7 nez de marche */
  const quad = (a, b, c, d, n, k) => { const i = P.length / 3; P.push(...a, ...b, ...c, ...d); for (let j = 0; j < 4; j++) { Nn.push(...n); K.push(k) } I.push(i, i + 1, i + 2, i, i + 2, i + 3) };
  const F = -17, L = LARG, HP = 2.62;
  for (const s of [1, -1]) quad([F, s * L, BAS - .1], [BOUT, s * L, BAS - .1], [BOUT, s * L, SOL + HP + .1], [F, s * L, SOL + HP + .1], [0, -s, 0], s > 0 ? 0 : 1);
  quad([F, L, BAS], [X0, L, BAS], [X0, -L, BAS], [F, -L, BAS], [0, 0, 1], 2);
  for (let i = 0; i < N; i++) { const x = X0 + i * PM, z = BAS + (i + 1) * HM, x1 = i === N - 1 ? BOUT : x + PM; quad([x, L, z - HM], [x, L, z], [x, -L, z], [x, -L, z - HM], [-1, 0, 0], 3); quad([x, L, z], [x1, L, z], [x1, -L, z], [x, -L, z], [0, 0, 1], 2); quad([x - .004, L, z - .035], [x - .004, L, z], [x - .004, -L, z], [x - .004, -L, z - .035], [-1, 0, 0], 7) }
  /* le plafond suit la pente, puis s'arrête net : c'est là que tout s'ouvre */
  const xc = X0 - .8; quad([F, L, BAS + HP], [xc, L, BAS + HP], [xc, -L, BAS + HP], [F, -L, BAS + HP], [0, 0, -1], 4); quad([xc, L, BAS + HP], [BOUT, L, SOL + HP], [BOUT, -L, SOL + HP], [xc, -L, BAS + HP], [.35, 0, -.94], 4);
  const pente = x => x < X0 ? BAS : Math.min(SOL, BAS + (x - X0) / PM * HM);
  for (const s of [1, -1]) for (const [x0, x1] of [[F, X0], [X0, BOUT - .35], [BOUT - .35, BOUT]]) { const y = s * (L - .09), z0 = pente(x0) + .95, z1 = pente(x1) + .95, e = .021; quad([x0, y, z0 + e], [x1, y, z1 + e], [x1, y, z1 - e], [x0, y, z0 - e], [0, -s, 0], 5); quad([x0, y, z0 + e], [x1, y, z1 + e], [x1, s * L, z1 + e], [x0, s * L, z0 + e], [0, 0, 1], 5) }
  /* le panneau lumineux du bloc, pendu au-dessus des marches */
  const PX = -4.3, PZ = pente(PX) + 2.06; quad([PX, .74, PZ], [PX, .74, PZ + .46], [PX, -.74, PZ + .46], [PX, -.74, PZ], [-1, 0, 0], 8); for (const [a, b2] of [[PZ, -1], [PZ + .46, 1]]) quad([PX, .74, a], [PX + .09, .74, a], [PX + .09, -.74, a], [PX, -.74, a], [0, 0, b2], 9);
  /* néons au ras du plafond */
  for (const x of [-15.2, -12.2, -9.4]) quad([x - .55, .07, BAS + HP - .02], [x + .55, .07, BAS + HP - .02], [x + .55, -.07, BAS + HP - .02], [x - .55, -.07, BAS + HP - .02], [0, 0, -1], 6);
  const b = new T.BufferGeometry(); b.setAttribute('position', new T.Float32BufferAttribute(P, 3)); b.setAttribute('aN', new T.Float32BufferAttribute(Nn, 3)); b.setAttribute('aK', new T.Float32BufferAttribute(K, 1)); b.setIndex(I);
  const mots = toile(1024, 320, () => {}, { brut: 1, aniso: 8 }), api = { scene, cam, g, lueur };
  api.ecrire = (bloc, rang) => mots.redessine((x, W, H) => { x.fillStyle = '#000'; x.fillRect(0, 0, W, H); x.fillStyle = '#fff'; x.textBaseline = 'alphabetic'; x.textAlign = 'left'; x.font = '900 330px ArchivoEtroit, Arial'; x.fillText(bloc, 44, 276); x.font = '900 112px ArchivoEtroit, Arial'; x.fillText('BLOC', 470, 138); x.fillText('RANG ' + rang, 470, 272); /* la flèche vers la pelouse */ x.lineWidth = 24; x.strokeStyle = '#fff'; x.lineCap = x.lineJoin = 'round'; x.beginPath(); x.moveTo(890, 262); x.lineTo(890, 72); x.moveTo(832, 128); x.lineTo(890, 70); x.lineTo(948, 128); x.stroke() });
  const m = new T.Mesh(b, matiere('attribute vec3 aN; attribute float aK; varying vec3 vL, vM; varying float vK; void main() { vL = position; vM = aN; vK = aK; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', `uniform sampler2D uBe, uMo; uniform float uLu, uBut2; uniform vec3 uOe; varying vec3 vL, vM; varying float vK;
    /* la lumière du stade entre par le bout : forte au seuil, elle meurt vers le fond */
    vec3 jour(vec3 p, vec3 n) { vec3 c = vec3(${BOUT.toFixed(3)}, clamp(p.y, -1., 1.), clamp(p.z, ${(SOL + .2).toFixed(2)}, ${(SOL + 2.4).toFixed(2)})), l = c - p; float d2 = dot(l, l) + .12; l = normalize(l); float g = max(dot(n, l), 0.) * max(l.x, 0.); return vec3(.80, .92, 1.16) * (g * 5.2 / (1. + d2 * .62) + .46 * exp(-abs(p.x) * .26)) * uLu; }
    void main() { int k = int(vK + .5); vec3 n = normalize(vM), p = vL, v = normalize(uOe - p); vec2 q = k < 2 ? p.xz : k == 3 || k == 7 ? p.yz : p.xy; float t = texture2D(uBe, q * .42).r, t2 = texture2D(uBe, q * 1.7 + .3).r, g = mix(t, t2, .45); vec3 n2 = normalize(n + (k < 2 ? vec3(dFdx(g), 0., dFdy(g)) : vec3(dFdx(g), dFdy(g), 0.)) * 1.2);
      vec3 c = vec3(.30, .31, .335) * (.45 + 1.05 * g); float ru = .75, sp = .0;
      if (k < 2) { float zs = p.z - (p.x < ${X0.toFixed(2)} ? ${BAS.toFixed(2)} : min(${SOL.toFixed(2)}, ${BAS.toFixed(2)} + (p.x - ${X0.toFixed(2)}) * ${(HM / PM).toFixed(4)})); /* soubassement bleu nuit, filet blanc, béton au-dessus */ float w = fwidth(zs) + 1e-4, ba = smoothstep(1.08 + w, 1.08 - w, zs), fi = smoothstep(.028 + w, .028 - w, abs(zs - 1.11)); c = mix(c, vec3(.022, .026, .040) * (.75 + .5 * g), ba); c = mix(c, vec3(.74, .75, .78), fi); sp = ba * .5; c *= .35 + .65 * smoothstep(0., .5, zs); }
      if (k == 2) { sp = .75; c *= 1.05; c *= .55 + .45 * smoothstep(${LARG.toFixed(2)}, ${(LARG - .4).toFixed(2)}, abs(p.y)); }
      if (k == 3) { c *= .80 * (.45 + .55 * smoothstep(0., .5, fract((p.z - (${BAS.toFixed(2)})) / ${HM.toFixed(2)} + .001))); }
      if (k == 7) { c = vec3(.78, .78, .74) * (.6 + .5 * g); }
      if (k == 4) { c *= .50; }
      if (k == 5) { c = vec3(.13, .14, .155); sp = .9; }
      vec3 l = jour(p, n2); /* trois néons froids, usés */ for (int i = 0; i < 3; i++) { vec3 o = vec3(i == 0 ? -15.2 : i == 1 ? -12.2 : -9.4, 0., ${(BAS + 2.5).toFixed(2)}) - p; float d2 = dot(o, o) + .05; l += vec3(.86, .92, .80) * .30 * max(dot(n2, normalize(o)), k == 4 ? .10 : 0.) / (.35 + d2); } l += vec3(.010, .012, .018);
      vec3 o = c * l; /* le sol mouillé et la rampe renvoient l'ouverture */ vec3 r = reflect(-v, normalize(mix(n, n2, .5))); float tx = (${BOUT.toFixed(3)} - p.x) / max(r.x, .001); vec3 h = p + r * tx; float dans = step(0., r.x) * smoothstep(1.55, 1.05, abs(h.y)) * smoothstep(${(SOL - .3).toFixed(2)}, ${(SOL + .3).toFixed(2)}, h.z) * smoothstep(${(SOL + 3.1).toFixed(2)}, ${(SOL + 2.2).toFixed(2)}, h.z); float fr = .04 + .96 * pow(1. - max(dot(n, v), 0.), 5.); o += vec3(.80, .92, 1.16) * dans * sp * (fr * .9 + .05) * (.35 + .9 * g) * uLu * exp(-tx * .06);
      if (k == 6) o = vec3(1.5, 1.6, 1.42); if (k == 8) { vec2 u = vec2(.5 - p.y / 1.48, (p.z - (${PZ.toFixed(3)})) / .46), e = min(u, 1. - u) * vec2(1.48, .46); float bo = smoothstep(.022, .012, min(e.x, e.y)); o = mix(vec3(.006, .009, .020), vec3(1.25, 1.32, 1.45), max(texture2D(uMo, u).r, bo * .55)); } if (k == 9) o = vec3(.03, .035, .05);
      /* l'air est chargé : la lumière du bout s'y accroche */ float loin = distance(uOe, p); o += vec3(.40, .50, .70) * .085 * uLu * exp(-max(${BOUT.toFixed(3)} - p.x, 0.) * .33) * smoothstep(0., 3., loin); gl_FragColor = vec4(o, 1.); }`, { uniforms: { uBe: { value: tex.beton }, uMo: { value: mots }, uLu: lueur, uOe: { value: new T.Vector3() } }, side: T.DoubleSide })); m.frustumCulled = false; g.add(m);
  /* halo du seuil : l'œil habitué au noir est ébloui, puis la vue se pose */
  const hg = new T.PlaneGeometry(LARG * 2, 2.62), hm = new T.Mesh(hg, matiere('varying vec2 v; void main() { v = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', 'uniform float uH; varying vec2 v; void main() { vec2 q = abs(v - .5) * 2.; float b = .55 + .75 * smoothstep(1., -.2, v.y) + .9 * (pow(q.x, 5.) + pow(q.y, 5.)); gl_FragColor = vec4(vec3(.62, .74, .96) * b * uH, uH); }', { uniforms: { uH: api.halo = { value: 0 } }, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, side: T.DoubleSide })); hm.rotation.set(Math.PI / 2, Math.PI / 2, 0); hm.position.set(BOUT, 0, SOL + 1.31); hm.frustumCulled = false; g.add(hm);
  api.poser = (siege, yaw, c, asp, fov) => { g.position.set(...siege); g.rotation.set(0, 0, yaw); g.updateMatrixWorld(true); cam.position.copy(c.position); cam.quaternion.copy(c.quaternion); cam.fov = c.fov; cam.aspect = c.aspect; cam.view = c.view ? { ...c.view } : null; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); m.material.uniforms.uOe.value.copy(g.worldToLocal(c.position.clone())) };
  return api;
}
