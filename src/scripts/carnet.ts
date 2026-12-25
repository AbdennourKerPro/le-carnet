/**
 * Progression enregistrée dans le navigateur. Chaque entrée porte sa date `t` :
 * fusionner deux appareils revient à garder, entrée par entrée, la plus récente.
 */
export interface EtatExo { etat: 'acquis' | 'a-revoir'; t: number }
export interface EtatCarte { boite: number; prochaine: number; t: number }
export interface Resultat { bon: number; total: number; secondes: number; detail?: Record<string, [number, number]>; t: number }
export interface Carnet {
  version: 1;
  exos: Record<string, EtatExo>;
  cartes: Record<string, EtatCarte>;
  lecons: Record<string, { lu: boolean; t: number }>;
  quiz: Record<string, Resultat>; // clé : quiz + date
  efface?: number; // date du dernier « Tout effacer » : ce qui la précède ne doit pas revenir d'un autre appareil
}
const CLE = 'le-carnet:v1';
const vide = (): Carnet => ({ version: 1, exos: {}, cartes: {}, lecons: {}, quiz: {} });

export function lire(): Carnet {
  try { const c = JSON.parse(localStorage.getItem(CLE) ?? 'null'); return c?.version === 1 ? { ...vide(), ...c } : vide(); }
  catch { return vide(); }
}
export function modifier(f: (c: Carnet) => void): Carnet {
  const c = lire(); f(c);
  localStorage.setItem(CLE, JSON.stringify(c));
  document.dispatchEvent(new CustomEvent('carnet'));
  return c;
}
export const ajouterResultat = (quiz: string, r: Omit<Resultat, 't'>) =>
  modifier((c) => { const t = Date.now(); c.quiz[`${quiz}@${t}`] = { ...r, t }; });
export const resultats = (c: Carnet, quiz: string) =>
  Object.entries(c.quiz).filter(([k]) => k.startsWith(quiz + '@')).map(([k, r]) => ({ ...r, t: Number(k.split('@')[1]) || r.t })).sort((a, b) => a.t - b.t);

const estObjet = (x: unknown): x is Record<string, any> => typeof x === 'object' && x !== null && !Array.isArray(x);

/** Valide une sauvegarde importée ; lève une erreur si ce n'en est pas une. */
export function valider(x: unknown): Carnet {
  if (!estObjet(x) || x.version !== 1) throw new Error('format');
  const c = vide();
  const datees = (o: unknown, ok: (v: Record<string, any>) => boolean) =>
    Object.fromEntries(Object.entries(estObjet(o) ? o : {}).filter(([, v]) => estObjet(v) && Number.isFinite(v.t) && ok(v)));
  c.exos = datees(x.exos, (v) => v.etat === 'acquis' || v.etat === 'a-revoir') as any;
  c.cartes = datees(x.cartes, (v) => Number.isInteger(v.boite) && Number.isFinite(v.prochaine)) as any;
  c.lecons = datees(x.lecons, (v) => typeof v.lu === 'boolean') as any;
  c.quiz = datees(x.quiz, (v) => Number.isFinite(v.bon) && Number.isFinite(v.total) && Number.isFinite(v.secondes)) as any;
  if (Number.isFinite(x.efface)) c.efface = x.efface;
  return c;
}
const CHAMPS = ['exos', 'cartes', 'lecons', 'quiz'] as const;
export function fusionner(a: Carnet, b: Carnet): Carnet {
  const r = vide(), efface = Math.max(a.efface ?? 0, b.efface ?? 0);
  if (efface) r.efface = efface;
  for (const champ of CHAMPS) {
    const cible = r[champ] as Record<string, { t: number }>;
    for (const src of [a[champ], b[champ]] as Record<string, { t: number }>[])
      for (const [k, v] of Object.entries(src)) if (v.t > efface && (!cible[k] || v.t > cible[k].t)) cible[k] = v;
  }
  return r;
}
/** Importe un fichier : il complète la progression, même s'il date d'avant un effacement. */
export function importer(c: Carnet, recu: Carnet) {
  const efface = c.efface ?? 0; let rang = 0;
  const anciennes = CHAMPS.flatMap((champ) => Object.values(recu[champ]) as { t: number }[]).filter((v) => v.t <= efface);
  for (const v of anciennes.sort((a, b) => a.t - b.t)) v.t = efface + ++rang / 1000;
  Object.assign(c, fusionner(c, { ...recu, efface: undefined }));
}
/** Compare deux carnets sans tenir compte de l'ordre des clés, que la base de données ne garde pas. */
export function identiques(a: Carnet, b: Carnet): boolean {
  const trier = (x: unknown): unknown => (estObjet(x) ? Object.keys(x).sort().map((k) => [k, trier(x[k])]) : Array.isArray(x) ? x.map(trier) : x);
  return JSON.stringify(trier(a)) === JSON.stringify(trier(b));
}

// Révisions espacées : jours d'attente selon la boîte (méthode de Leitner).
export const DELAIS = [0, 1, 3, 7, 16, 35, 70];
const JOUR = 86_400_000;
export function noterCarte(id: string, su: boolean) {
  modifier((c) => {
    const t = Date.now();
    const boite = su ? Math.min((c.cartes[id]?.boite ?? 0) + 1, DELAIS.length - 1) : 0;
    const minuit = new Date(t); minuit.setHours(0, 0, 0, 0);
    c.cartes[id] = { boite, prochaine: boite === 0 ? t : minuit.getTime() + DELAIS[boite] * JOUR, t };
  });
}
export const estDue = (c: Carnet, id: string) => (c.cartes[id]?.prochaine ?? 0) <= Date.now();
export const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
