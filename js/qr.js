// Petit générateur de QR code (version 3, correction L, 53 caractères au plus). Renvoie une grille 29 × 29 de 0 et 1.
export function qr(texte) {
  const N = 29, D = 55, E = 15, oct = [...new TextEncoder().encode(texte)].slice(0, 53), bits = []; const met = (v, n) => { for (let i = n - 1; i >= 0; i--) bits.push(v >> i & 1) };
  met(4, 4); met(oct.length, 8); oct.forEach(o => met(o, 8)); met(0, Math.min(4, D * 8 - bits.length)); while (bits.length % 8) bits.push(0);
  const data = []; for (let i = 0; i < bits.length; i += 8) data.push(parseInt(bits.slice(i, i + 8).join(''), 2)); for (let k = 0; data.length < D; k++) data.push(k % 2 ? 17 : 236);
  const exp = [], log = []; for (let i = 0, x = 1; i < 255; i++) { exp[i] = x; log[x] = i; x <<= 1; if (x > 255) x ^= 285 } const mul = (a, b) => a && b ? exp[(log[a] + log[b]) % 255] : 0;
  let gen = [1]; for (let i = 0; i < E; i++) { const q = Array(gen.length + 1).fill(0); gen.forEach((c, j) => { q[j] ^= c; q[j + 1] ^= mul(c, exp[i]) }); gen = q }
  const reste = [...data, ...Array(E).fill(0)]; for (let i = 0; i < D; i++) { const c = reste[i]; if (c) gen.forEach((q, j) => reste[i + j] ^= mul(q, c)) }
  const flux = [...data, ...reste.slice(D)].flatMap(o => [7, 6, 5, 4, 3, 2, 1, 0].map(i => o >> i & 1)), M = Array.from({ length: N }, () => Array(N).fill(null));
  const oeil = (r, c) => { for (let i = -1; i < 8; i++) for (let j = -1; j < 8; j++) if (M[r + i]?.[c + j] !== undefined) M[r + i][c + j] = +(i >= 0 && i < 7 && j >= 0 && j < 7 && (i % 6 === 0 || j % 6 === 0 || i > 1 && i < 5 && j > 1 && j < 5)) }; oeil(0, 0); oeil(0, N - 7); oeil(N - 7, 0);
  for (let i = 8; i < N - 8; i++) M[6][i] = M[i][6] = +(i % 2 === 0); for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) M[22 + i][22 + j] = +(Math.max(Math.abs(i), Math.abs(j)) !== 1);
  const fmt = [1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0]; [[8, 0], [8, 1], [8, 2], [8, 3], [8, 4], [8, 5], [8, 7], [8, 8], [7, 8], [5, 8], [4, 8], [3, 8], [2, 8], [1, 8], [0, 8]].forEach(([r, c], i) => M[r][c] = fmt[i]); for (let i = 0; i < 7; i++) M[N - 1 - i][8] = fmt[i]; for (let i = 7; i < 15; i++) M[8][N - 15 + i] = fmt[i]; M[N - 8][8] = 1;
  let k = 0, r = N - 1, d = -1; for (let c = N - 1; c > 0; c -= 2) { if (c === 6) c--; for (; r >= 0 && r < N; r += d) for (const q of [c, c - 1]) if (M[r][q] === null) M[r][q] = (flux[k++] || 0) ^ +((r + q) % 2 === 0); d = -d; r += d }
  return M;
}
