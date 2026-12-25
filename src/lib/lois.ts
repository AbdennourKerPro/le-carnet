const lf: number[] = [0];
/** ln(k!) par récurrence, pour éviter les dépassements. */
export const lnFact = (k: number) => { while (lf.length <= k) lf.push(lf[lf.length - 1] + Math.log(lf.length)); return lf[k]; };
export const binomiale = (n: number, p: number, k: number) =>
  k < 0 || k > n ? 0 : Math.exp(lnFact(n) - lnFact(k) - lnFact(n - k) + k * Math.log(p) + (n - k) * Math.log1p(-p));
export const poisson = (m: number, k: number) => Math.exp(-m + k * Math.log(m) - lnFact(k));
/** Distance en variation totale : plus grand écart entre P(X dans A) et P(Y dans A), sur tous les ensembles A. */
export const ecartMax = (n: number, p: number) => {
  let s = 0;
  for (let k = 0; k <= n; k++) s += Math.max(0, binomiale(n, p, k) - poisson(n * p, k));
  return s;
};
/** Loi de la somme de n copies indépendantes d'une variable à valeurs 0, 1, 2… de probabilités `p`. */
export const somme = (p: number[], n: number) => {
  let s = [1];
  for (let i = 0; i < n; i++) {
    const t = new Array(s.length + p.length - 1).fill(0);
    s.forEach((a, j) => p.forEach((b, k) => { t[j + k] += a * b; }));
    s = t;
  }
  return s;
};
/** Ruine du joueur : probabilité d'atteindre N avant 0 en partant de i, et durée moyenne de la partie. */
export const ruine = (p: number, i: number, N: number) => {
  if (Math.abs(p - 0.5) < 1e-9) return { gain: i / N, duree: i * (N - i) };
  const r = (1 - p) / p, gain = (1 - r ** i) / (1 - r ** N);
  return { gain, duree: (N * gain - i) / (2 * p - 1) };
};
/** Marche de pas ±1 arrêtée en +a, en -b ou après n pas : loi du gain final (indice 0 = -b) et durée moyenne. */
export const arret = (p: number, a: number, b: number, n: number) => {
  let loi = new Array(a + b + 1).fill(0), duree = 0;
  loi[b] = 1;
  for (let t = 0; t < n; t++) {
    const suite = new Array(a + b + 1).fill(0);
    suite[0] = loi[0]; suite[a + b] = loi[a + b];
    for (let k = 1; k < a + b; k++) { duree += loi[k]; suite[k + 1] += p * loi[k]; suite[k - 1] += (1 - p) * loi[k]; }
    loi = suite;
  }
  return { loi, duree };
};
/** Proportion : log-vraisemblance (à une constante près) et intervalles à 95 % de Wald, de Wilson et par la vraisemblance. */
export const logV = (k: number, n: number, p: number) => (k ? k * Math.log(p) : 0) + (n - k ? (n - k) * Math.log1p(-p) : 0);
export const intervalles = (k: number, n: number) => {
  const z = 1.959964, e = k / n, s = Math.sqrt(e * (1 - e) / n), d = 1 + z * z / n;
  const c = (e + z * z / (2 * n)) / d, h = (z / d) * Math.sqrt(e * (1 - e) / n + z * z / (4 * n * n));
  const dedans = (p: number) => 2 * (logV(k, n, e) - logV(k, n, p)) <= z * z;
  const bord = (loin: number) => { let a = e, b = loin; for (let i = 0; i < 60; i++) { const m = (a + b) / 2; if (dedans(m)) a = m; else b = m; } return a; };
  return { wald: [e - z * s, e + z * s], wilson: [Math.max(0, c - h), Math.min(1, c + h)], vrais: [k ? bord(0) : 0, k < n ? bord(1) : 1] };
};
/** Répartition de la normale centrée réduite (approximation rationnelle de erfc, erreur relative d'environ 1e-7, bonne aussi dans les queues). */
export const Phi = (x: number): number => {
  const z = Math.abs(x) / Math.SQRT2, t = 1 / (1 + z / 2);
  const c = [-1.26551223, 1.00002368, 0.37409196, 0.09678418, -0.18628806, 0.27886807, -1.13520398, 1.48851587, -0.82215223, 0.17087277];
  const q = 0.5 * t * Math.exp(-z * z + c.reduceRight((s, a) => s * t + a, 0));
  return x > 0 ? 1 - q : q;
};
/** Loi bêta(a, b), a et b >= 1, sur une grille de 1 000 cases : densité, quantiles et probabilité de dépasser un seuil. */
export const beta = (a: number, b: number) => {
  const N = 1000, x = Array.from({ length: N }, (_, i) => (i + 0.5) / N);
  const l = x.map((t) => (a - 1) * Math.log(t) + (b - 1) * Math.log1p(-t)), m = Math.max(...l);
  const e = l.map((t) => Math.exp(t - m)), s = e.reduce((u, t) => u + t, 0), d = e.map((t) => (t * N) / s);
  const cumul = (seuil: number) => d.reduce((u, h, i) => u + (h * Math.min(1, Math.max(0, seuil * N - i))) / N, 0);
  const q = (p: number) => { let u = 0; for (let i = 0; i < N; i++) { const c = d[i] / N; if (u + c >= p) return (i + (p - u) / c) / N; u += c; } return 1; };
  return { x, d, q, auDela: (seuil: number) => 1 - cumul(seuil) };
};
/** Tirages reproductibles : même graine, mêmes nombres. */
export const alea = (graine: number) => {
  let a = (graine * 2654435761) >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
};
export const normales = (graine: number) => { const u = alea(graine); return () => Math.sqrt(-2 * Math.log(1 - u())) * Math.cos(2 * Math.PI * u()); };
/** Résout A x = b par le pivot de Gauss. */
export const resoudre = (A: number[][], b: number[]) => {
  const n = b.length, M = A.map((l, i) => [...l, b[i]]);
  for (let j = 0; j < n; j++) {
    let p = j;
    for (let i = j + 1; i < n; i++) if (Math.abs(M[i][j]) > Math.abs(M[p][j])) p = i;
    [M[j], M[p]] = [M[p], M[j]];
    for (let i = 0; i < n; i++) if (i !== j) { const c = M[i][j] / M[j][j]; for (let k = j; k <= n; k++) M[i][k] -= c * M[j][k]; }
  }
  return M.map((l, i) => l[n] / l[i]);
};
