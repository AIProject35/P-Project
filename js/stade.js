// Le stade côté billetterie : position exacte de chaque siège (mêmes formules que la maquette 3D), tarifs et places libres simulés.
export const Stade = (() => {
  const A = 42, B = 60.5, R = 20, hx = A - R, hy = B - R, PI = Math.PI;
  const ETAGE = [{ n: 26, d0: 0, z0: 1.2, pas: .8, h: .4 }, { n: 32, d0: 17.8, z0: 15, pas: .78, h: .56 }];
  const COTES = [['E', 5], ['NE', 2], ['N', 3], ['NW', 2], ['W', 5], ['SW', 2], ['S', 3], ['SE', 2]];
  const NOMS = { E: 'Tribune Est', W: 'Tribune Ouest', N: 'Virage Nord', S: 'Virage Sud', NE: 'Angle Nord-Est', NW: 'Angle Nord-Ouest', SE: 'Angle Sud-Est', SW: 'Angle Sud-Ouest' };
  const PORTE = { E: 'Est', W: 'Ouest', N: 'Nord', S: 'Sud', NE: 'Nord', NW: 'Nord', SE: 'Sud', SW: 'Sud' };
  const COIN = { NE: [0, hx, hy], NW: [PI / 2, -hx, hy], SW: [PI, -hx, -hy], SE: [1.5 * PI, hx, -hy] };
  const TARIFS = [25, 35, 50, 70, 95];
  const longueur = (c, d) => c.length === 2 ? (R + d) * PI / 2 : 2 * (c === 'E' || c === 'W' ? hy : hx);
  const point = (c, s, d) => {
    const r = R + d; if (c === 'E') return [hx + r, -hy + 2 * hy * s]; if (c === 'W') return [-hx - r, hy - 2 * hy * s]; if (c === 'N') return [hx - 2 * hx * s, hy + r]; if (c === 'S') return [-hx + 2 * hx * s, -hy - r];
    const [a0, x, y] = COIN[c], a = a0 + s * PI / 2; return [x + r * Math.cos(a), y + r * Math.sin(a)];
  };
  const blocs = new Map();
  ETAGE.forEach((e, haut) => { let num = 100 * (haut + 1); for (const [c, nb] of COTES) for (let b = 0; b < nb; b++) {
    num++; const lat = c === 'E' || c === 'W', centre = b > 0 && b < 4;
    const cat = lat ? (haut ? (centre ? 3 : 2) : (centre ? 4 : 3)) : c.length === 2 ? (haut ? 1 : 2) : (haut ? 0 : 1);
    const rangs = Array.from({ length: e.n }, (_, k) => Math.floor((longueur(c, e.d0 + (k + .55) * e.pas) / nb - 1.3) / .52));
    blocs.set(num, { num, cote: c, b, nb, haut, nom: NOMS[c], ou: `${NOMS[c]}, étage ${haut ? 'haut' : 'bas'}`, porte: PORTE[c], prix: TARIFS[cat], cat, rangs, places: rangs.reduce((x, y) => x + y) });
  } });
  // Sièges déjà pris : simulation fixe, par petits groupes, comme de vraies ventes
  const hasard = (a, b, c) => { let h = Math.imul(a, 374761393) ^ Math.imul(b, 668265263) ^ Math.imul(c, 2147483647 - 1300); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296 };
  const achetes = new Set(), cle = (n, r, s) => `${n}-${r}-${s}`;
  const libre = (n, r, s) => { const b = blocs.get(n); if (!b || r < 1 || r > b.rangs.length || s < 1 || s > b.rangs[r - 1] || achetes.has(cle(n, r, s))) return false; /* les virages du bas sont presque pleins */ const virage = !b.haut && (b.cote === 'N' || b.cote === 'S'); if (virage && r < 4 || !b.haut && b.cote.length === 2 && r < 3) return false; /* les premiers rangs partent toujours en premier */ const plein = virage ? .90 + .04 * hasard(n, 7, 1) : .66 + .22 * hasard(n, 7, 1); return hasard(n, r, Math.floor((s + r * 5) / 4) + 99) > plein && hasard(n * 3, r, s) > .08 };
  const libres = n => { const b = blocs.get(n); if (b.libres === undefined) { b.libres = 0; b.suite = 0; b.rangs.forEach((m, k) => { let q = 0; for (let s = 1; s <= m; s++) if (libre(n, k + 1, s)) { b.libres++; b.suite = Math.max(b.suite, ++q) } else q = 0 }) } return b };
  const siege = (n, r, s) => {                                             // coordonnées des yeux d'une personne assise
    const b = blocs.get(n), e = ETAGE[b.haut], d = e.d0 + (r - .45) * e.pas, m = b.rangs[r - 1], off = (s - 1 - (m - 1) / 2) * .52, [x, y] = point(b.cote, (b.b + .5) / b.nb + off / longueur(b.cote, d), d), z = e.z0 + (r - 1) * e.h + 1.28;
    return { x, y, z, but: Math.min(Math.hypot(x, y - 52.5, z), Math.hypot(x, y + 52.5, z)), rond: Math.hypot(x, y, z) };
  };
  const groupe = (n, r, s, q) => {                                         // q places côte à côte contenant (r, s)
    if (!libre(n, r, s)) return []; let a = s, z = s; while (libre(n, r, a - 1)) a--; while (libre(n, r, z + 1)) z++;
    const m = (blocs.get(n).rangs[r - 1] + 1) / 2, l = Math.min(q, z - a + 1), lo = Math.max(a, s - l + 1), hi = Math.min(s, z - l + 1), d = Math.min(hi, Math.max(lo, Math.round(m - (l - 1) / 2))); return Array.from({ length: l }, (_, i) => ({ r, s: d + i }));
  };
  const meilleur = (n, q) => {                                             // les plus centrées, vers le milieu de la hauteur
    const b = blocs.get(n), cible = b.haut ? 11 : 14; let top = null, note = 1e9;
    b.rangs.forEach((m, k) => { for (let s = 1; s <= m; s++) { if (!libre(n, k + 1, s) || libre(n, k + 1, s - 1) && s > 1 && !(Math.abs(s - m / 2) < q)) continue; const g = groupe(n, k + 1, s, q); if (g.length < q) continue; const c = g.reduce((x, y) => x + y.s, 0) / q, dev = k ? g.reduce((x, y) => { const s0 = Math.round(y.s - (m - b.rangs[k - 1]) / 2); return x + [s0, y.s > c ? s0 + 1 : s0 - 1].filter(z => !libre(n, k, z)).length }, 0) : 4, v = Math.abs(c - (m + 1) / 2) * .9 + Math.abs(k + 1 - cible) * 1.4 + dev * 2.2; if (v < note) { note = v; top = g } } }); return top || [];
  };
  const normale = (c, s) => c.length === 2 ? (a => [Math.cos(a), Math.sin(a)])(COIN[c][0] + s * PI / 2) : { E: [1, 0], W: [-1, 0], N: [0, 1], S: [0, -1] }[c];
  // Tous les sièges à plat, pour la 3D : x, y, z du sol, angle vers le terrain
  const tous = () => {
    const n = [...blocs.values()].reduce((a, b) => a + b.places, 0), P = new Float32Array(n * 4), I = new Uint16Array(n * 3), L = new Uint8Array(n), debut = {}; let i = 0, k = 0;
    for (const b of blocs.values()) { debut[b.num] = i; const e = ETAGE[b.haut]; b.i = k++; b.rangs.forEach((m, q) => { const d = e.d0 + (q + .55) * e.pas, l = longueur(b.cote, d); for (let j = 0; j < m; j++, i++) { const s = (b.b + .5) / b.nb + (j - (m - 1) / 2) * .52 / l, [x, y] = point(b.cote, s, d), [nx, ny] = normale(b.cote, s); P.set([x, y, e.z0 + q * e.h, Math.atan2(-ny, -nx)], i * 4); I.set([b.i, q + 1, j + 1], i * 3); L[i] = libre(b.num, q + 1, j + 1) } }) }
    return { n, P, I, L, debut };
  };
  return { A, B, R, ETAGE, COTES, longueur, point, normale, tous,
    blocs, TARIFS, libre, libres, siege, groupe, meilleur, achetes, cle };
})();
