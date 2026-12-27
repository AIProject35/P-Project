// Virage : le toucher. « glace » donne l'élan au défilement, « ressort » fait suivre le doigt.
import { clamp } from './monde.js';

/* Un ressort amorti : il suit sa cible, dépasse un peu, puis se pose. */
export function ressort(raideur = 95, amorti = 10.5) {
  const r = { x: 0, y: 0, vx: 0, vy: 0, bx: 0, by: 0, raideur, amorti, pas(dt) { for (let t = Math.min(.06, dt); t > 1e-5; t -= .008) { const h = Math.min(.008, t); r.vx += ((r.bx - r.x) * r.raideur - r.vx * r.amorti) * h; r.vy += ((r.by - r.y) * r.raideur - r.vy * r.amorti) * h; r.x += r.vx * h; r.y += r.vy * h } } };
  return r;
}

/* Défilement sur la glace. La page défile normalement ; la scène, elle, est fixe et lit une position à part, « y » (en écrans).
   Tant que le doigt tient, y suit le doigt. Dès qu'il lâche, y glisse avec la même vitesse jusqu'à l'étape suivante.
   La vraie barre de défilement est recalée quand tout est calme : on ne lutte jamais contre l'élan du téléphone. */
export function glace({ SEG, DUREE, calme, reveil }) {
  const fin = SEG.total, haltes = SEG.filter(s => s.a === s.b), halte = i => i === 0 ? 0 : i === haltes.length - 1 ? fin : haltes[i].y + haltes[i].l / 2, seg = y => SEG.findLast(s => y >= s.y) || SEG[0];
  let vh = 1, y = 0, v = 0, reel = 0, plan = null, tenu = false, mode = '', bouge = -1e9, sens = 1, roue = { t: -1e9, t0: 0, fort: 0, moy: 0, contre: 0, sourd: false };
  const page = () => scrollY / vh, planifier = (but, T, v0) => { const d = but - y; if (Math.abs(d) < 1e-4) { plan = null; return } const vm = 2.4 * Math.abs(d); if (v0 * d <= 0) v0 = 0; if (Math.abs(v0) * T > vm) T = Math.max(T * .55, vm / Math.abs(v0)); v0 = clamp(v0 * T, -vm, vm); sens = Math.sign(d); plan = { de: y, d, m: v0, T, t: 0, presse: 1 }; reveil() };
  function lacher() { // quelle étape, et en combien de temps
    if (calme) return; const s = seg(y), pred = y + v * .24;
    if (s.a === s.b) { const n = pred > s.y + s.l ? s.a + 1 : pred < s.y ? s.a - 1 : s.a; if (n === s.a || !haltes[n]) { y = halte(s.a); v = 0; return } return planifier(halte(n), DUREE[Math.min(n, s.a)] * (n < s.a ? .8 : 1), v) }
    const k = (y - s.y) / s.l, av = sens > 0 ? k > .035 || v > .15 : k > .965 && v > -.15, n = av ? s.b : s.a, reste = av ? 1 - k : k; planifier(halte(n), DUREE[s.a] * (av ? 1 : .8) * Math.max(.3, reste ** .65), v);
  }
  const api = {
    taille: h => { const p = page(); /* un saut de page arrivé juste avant un changement de taille compte aussi */ if (!mode && !plan && !tenu && Math.abs(p - reel) > .002) y = clamp(p, 0, fin); vh = h; reel = page(); if (Math.abs(p - reel) > .001 && !tenu) { scrollTo(0, y * vh); reel = page() } }, debut: () => { y = clamp(page(), 0, fin); reel = page() }, get vitesse() { return v }, get glisse() { return !!plan }, get y() { return y },
    aller(i) { const d = Math.abs(halte(i) - y); if (calme) { y = halte(i); scrollTo(0, y * vh); reel = page(); return reveil() } planifier(halte(i), clamp(d * 1.02, 1.05, 6), 0); if (plan) plan.voulu = 1 },
    pas(t, dt) {
      const p = page(), d = p - reel, y0 = y; reel = p; if (d) bouge = t;
      if (calme) { y = clamp(p, 0, fin); return y }
      if (plan) {
        if (d && !mode && !plan.voulu) { plan = null; y = clamp(p, 0, fin) } // barre de défilement, clavier
        else { plan.t += dt * plan.presse; const k = clamp(plan.t / plan.T), k2 = k * k, k3 = k2 * k; y = plan.de + plan.d * (3 * k2 - 2 * k3) + plan.m * (k3 - 2 * k2 + k); if (k >= 1) { y = plan.de + plan.d; plan = null } }
      } else if (d && (mode === 'doigt' ? tenu : mode === 'roue' ? !roue.sourd : true)) { y = clamp(mode ? y + d : p, 0, fin); sens = Math.sign(d) }
      const vi = (y - y0) / Math.max(.004, dt); v += (vi - v) * (1 - Math.exp(-dt / .045));
      if (!plan && !tenu) { const silence = t - Math.max(bouge, roue.t); if (mode === 'roue' && !roue.sourd && (silence > 80 || t - roue.t0 > 320 && roue.moy < roue.fort * .6)) { roue.sourd = true; lacher() } else if (!mode && silence > 170) lacher(); }
      if (!plan && !tenu && t - Math.max(bouge, roue.t) > 150) { if (Math.abs(y - p) > .002) { scrollTo(0, Math.round(y * vh)); reel = page() } mode = '' }
      return y;
    },
    get actif() { return !!plan || tenu || Math.abs(v) > .002 || performance.now() - Math.max(bouge, roue.t) < 400 }
  };
  const P = { passive: true };
  addEventListener('touchstart', e => { if (e.touches.length > 1) return; tenu = true; mode = 'doigt'; if (plan) sens = Math.sign(plan.d); plan = null; reel = page(); reveil() }, P);
  for (const n of ['touchend', 'touchcancel']) addEventListener(n, e => { if (e.touches.length || !tenu) return; tenu = false; lacher(); reveil() }, P);
  addEventListener('wheel', e => { if (e.ctrlKey || !e.deltaY || e.target.closest?.('dialog')) return; const t = performance.now(), a = Math.abs(e.deltaY) * (e.deltaMode ? 30 : 1), dir = Math.sign(e.deltaY), cran = a >= 90, neuf = t - roue.t > 170; mode = 'roue'; reveil();
    if (neuf) { roue.t0 = t; roue.fort = roue.moy = a; roue.contre = 0; roue.sourd = false } else { if (roue.sourd && !plan && (cran || a > roue.moy * 1.6 + 4)) { roue.sourd = false; roue.t0 = t; roue.fort = a } roue.moy += (a - roue.moy) * .35; roue.fort = Math.max(roue.fort, a) } roue.t = t;
    if (plan) { const s = Math.sign(plan.d); if (dir === s) { if (cran) plan.presse = Math.min(1.7, plan.presse + .14) } else if ((roue.contre += a) > 40) { roue.contre = 0; v = 0; sens = dir; plan = null; roue.sourd = true; lacher() } } }, P);
  return api;
}
