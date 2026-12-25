export interface Calcul { texte: string; valeur: number; explication?: string }
const alea = (a: number, b: number) => a + Math.floor(Math.random() * (b - a + 1));
const parmi = <T,>(t: readonly T[]) => t[alea(0, t.length - 1)];
const net = (x: number) => Number(x.toFixed(6));
export const ecrire = (x: number) => net(x).toLocaleString('en-US', { maximumFractionDigits: 6, useGrouping: false }).replace('-', '−');

export type Operation = 'addition' | 'soustraction' | 'multiplication' | 'division' | 'decimaux' | 'fractions';
export const operations: Record<Operation, () => Calcul> = {
  addition: () => { const a = alea(26, 989), b = alea(26, 989); return { texte: `${a} + ${b}`, valeur: a + b }; },
  soustraction: () => { const a = alea(26, 989), b = alea(26, 989); return { texte: `${a} − ${b}`, valeur: a - b }; },
  multiplication: () => { const a = alea(6, 49), b = alea(6, 99); return { texte: `${a} × ${b}`, valeur: a * b }; },
  division: () => { const b = alea(4, 36), q = alea(6, 79); return { texte: `${b * q} ÷ ${b}`, valeur: q }; },
  decimaux: () => {
    const a = alea(12, 989) / parmi([10, 100]), b = alea(12, 989) / parmi([10, 100]), c = alea(2, 12) / 10;
    return parmi([() => ({ texte: `${ecrire(a)} + ${ecrire(b)}`, valeur: net(a + b) }), () => ({ texte: `${ecrire(a)} − ${ecrire(b)}`, valeur: net(a - b) }), () => ({ texte: `${ecrire(a)} × ${ecrire(c)}`, valeur: net(a * c) })])();
  },
  fractions: () => {
    const d = parmi([2, 4, 5, 8, 10, 20, 25] as const), n = alea(1, d - 1);
    if (Math.random() < 0.5) { const k = alea(3, 40) * d; return { texte: `${n}/${d} × ${k}`, valeur: (n * k) / d }; }
    const p = parmi([5, 10, 12.5, 15, 20, 25, 30, 40, 60, 75, 80]), k = alea(2, 48) * 40; return { texte: `${ecrire(p)}% × ${k}`, valeur: net((p * k) / 100) };
  },
};
export const calcul = (ops: Operation[]) => operations[parmi(ops)]();

/** Trois leurres plausibles : erreurs de retenue, de dizaine ou de virgule. */
export function choix(c: Calcul): number[] {
  const v = c.valeur, dec = Number.isInteger(v) ? 1 : 10 ** -(String(net(v)).split('.')[1]?.length ?? 0);
  const leurres = new Set<number>();
  while (leurres.size < 3) { const x = net(v + parmi([-1, 1]) * parmi([1, 2, 10, 10, 20, 100].filter((k) => k * dec < Math.abs(v) + 12 * dec)) * dec); if (x !== v) leurres.add(x); }
  return [v, ...leurres].map((x) => [Math.random(), x] as const).sort((a, b) => a[0] - b[0]).map(([, x]) => x);
}

export function suite(): Calcul {
  const construire = (t: number[], explication: string): Calcul => ({ texte: t.slice(0, -1).map(ecrire).join(', ') + ', ?', valeur: t.at(-1)!, explication });
  return parmi([
    () => { const a = alea(-20, 60), d = parmi([-13, -9, -7, 6, 7, 9, 13, 17]); return construire([0, 1, 2, 3, 4, 5].map((k) => a + k * d), `On ajoute ${ecrire(d)} à chaque fois.`); },
    () => { const a = alea(2, 7), q = parmi([2, 3, -2]); return construire([0, 1, 2, 3, 4, 5].map((k) => a * q ** k), `On multiplie par ${ecrire(q)} à chaque fois.`); },
    () => { const a = alea(1, 20), d = alea(1, 9), r = alea(2, 5); const t = [a]; for (let k = 0; k < 5; k++) t.push(t[k] + d + k * r); return construire(t, `Les différences augmentent de ${r} : ${[0, 1, 2, 3, 4].map((k) => d + k * r).join(', ')}.`); },
    () => { const t = [alea(1, 7), alea(2, 9)]; while (t.length < 7) t.push(t.at(-1)! + t.at(-2)!); return construire(t, 'Chaque terme est la somme des deux précédents.'); },
    () => { const a = alea(1, 9), b = alea(20, 60), d = alea(2, 6), e = -alea(2, 7); const t: number[] = []; for (let k = 0; k < 4; k++) t.push(a + k * d, b + k * e); return construire(t.slice(0, 7), `Deux suites entrelacées : l’une avance de ${d}, l’autre de ${ecrire(e)}.`); },
    () => { const m = parmi([2, 3]), p = alea(1, 6), t = [alea(1, 6)]; while (t.length < 6) t.push(t.at(-1)! * m + p); return construire(t, `On multiplie par ${m}, puis on ajoute ${p}.`); },
    () => { const p = alea(2, 9), t = [alea(2, 6)]; while (t.length < 7) t.push(t.length % 2 ? t.at(-1)! * 2 : t.at(-1)! - p); return construire(t, `En alternance : on multiplie par 2, puis on retire ${p}.`); },
    () => { const s = alea(1, 6), c = alea(-3, 6); return construire([0, 1, 2, 3, 4, 5].map((k) => (s + k) ** 2 + c), c === 0 ? 'Ce sont des carrés consécutifs.' : `Ce sont des carrés consécutifs, ${c > 0 ? 'plus' : 'moins'} ${Math.abs(c)}.`); },
  ])();
}
