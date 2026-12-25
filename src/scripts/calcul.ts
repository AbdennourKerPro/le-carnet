/** Évalue une réponse saisie : 1/3, 0,25, 12.5%, C(52,5), 6!, 2^10, sqrt(2), e^-1. Renvoie null si illisible. */
export function evaluer(saisie: string): number | null {
  let s = saisie.trim().toLowerCase().replace(/[\s\u00a0\u202f]/g, '').replace(/×/g, '*').replace(/÷/g, '/').replace(/−/g, '-').replace(/\*\*/g, '^').replace(/π/g, 'pi');
  // La virgule est décimale, sauf entre les arguments de C(n,k).
  s = s.replace(/c\((\d+),(\d+)\)/g, 'c($1;$2)').replace(/,/g, '.');
  if (!s) return null;
  let i = 0;
  const mange = (c: string) => (s.startsWith(c, i) ? ((i += c.length), true) : false);
  const exiger = (c: string) => { if (!mange(c)) throw new Error('syntaxe'); };
  const fact = (n: number) => {
    if (!Number.isInteger(n) || n < 0 || n > 170) throw new Error('factorielle');
    let r = 1; for (let k = 2; k <= n; k++) r *= k; return r;
  };
  const binom = (n: number, k: number) => {
    if (!Number.isInteger(n) || !Number.isInteger(k) || n < 0 || n > 1000) throw new Error('binomial');
    if (k < 0 || k > n) return 0;
    let r = 1; for (let j = 1; j <= Math.min(k, n - k); j++) r = (r * (n - j + 1)) / j; return Math.round(r);
  };
  function somme(): number {
    let v = produit();
    for (;;) { if (mange('+')) v += produit(); else if (mange('-')) v -= produit(); else return v; }
  }
  function produit(): number {
    let v = signe();
    for (;;) {
      if (mange('*')) v *= signe();
      else if (mange('/')) v /= signe();
      else if (i < s.length && /[a-z(]/.test(s[i])) v *= puissance();
      else return v;
    }
  }
  function signe(): number { if (mange('-')) return -signe(); mange('+'); return puissance(); }
  function puissance(): number { const b = suffixe(); return mange('^') ? Math.pow(b, signe()) : b; }
  function suffixe(): number {
    let v = atome();
    for (;;) { if (mange('!')) v = fact(v); else if (mange('%')) v /= 100; else return v; }
  }
  function atome(): number {
    if (mange('sqrt(')) { const v = somme(); exiger(')'); return Math.sqrt(v); }
    if (mange('exp(')) { const v = somme(); exiger(')'); return Math.exp(v); }
    if (mange('ln(') || mange('log(')) { const v = somme(); exiger(')'); return Math.log(v); }
    if (mange('c(')) { const n = somme(); exiger(';'); const k = somme(); exiger(')'); return binom(n, k); }
    if (mange('pi')) return Math.PI;
    if (mange('e')) return Math.E;
    if (mange('(')) { const v = somme(); exiger(')'); return v; }
    const m = /^(\d+\.?\d*|\.\d+)/.exec(s.slice(i));
    if (!m) throw new Error('syntaxe');
    i += m[0].length; return parseFloat(m[0]);
  }
  try { const v = somme(); return i === s.length && Number.isFinite(v) ? v : null; } catch { return null; }
}

/** Un entier attendu doit être exact ; sinon tolérance relative de 0,5 % par défaut. */
export function juste(saisie: number, attendu: number, tolerance?: number): boolean {
  if (tolerance === undefined && Number.isInteger(attendu)) return Math.abs(saisie - attendu) <= 1e-9 * Math.max(1, Math.abs(attendu));
  return Math.abs(saisie - attendu) <= (tolerance ?? 0.005) * Math.abs(attendu);
}
