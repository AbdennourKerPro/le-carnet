import type { SupabaseClient } from '@supabase/supabase-js';
import { SUPABASE_CLE, SUPABASE_URL, synchroActive } from '../data/synchro';
import { fusionner, identiques, lire, modifier, valider } from './carnet';

/**
 * Synchronisation facultative. Le navigateur reste la référence : on lit la ligne en ligne,
 * on fusionne, puis on n'écrit que si personne n'a écrit entre-temps (colonne `version`).
 */
export type Etat = 'inactif' | 'deconnecte' | 'en-cours' | 'a-jour' | 'erreur';
const SESSION = 'le-carnet:session';
let etat: Etat = !synchroActive ? 'inactif' : localStorage.getItem(SESSION) ? 'en-cours' : 'deconnecte', derniere = 0;
export const etatSynchro = () => ({ etat, derniere });
const passer = (e: Etat) => {
  etat = e; if (e === 'a-jour') derniere = Date.now();
  document.dispatchEvent(new CustomEvent('synchro'));
};

let client: Promise<SupabaseClient> | undefined;
const ouvrir = () => (client ??= import('@supabase/supabase-js').then(({ createClient }) =>
  createClient(SUPABASE_URL, SUPABASE_CLE, { auth: { storageKey: SESSION, detectSessionInUrl: false } })));

async function echanger(sb: SupabaseClient) {
  for (let essai = 0; essai < 4; essai++) {
    const { data, error } = await sb.from('progression').select('contenu,version').maybeSingle();
    if (error) throw error;
    const distant = data ? valider(data.contenu) : undefined;
    if (distant) {
      const local = lire();
      if (!identiques(fusionner(local, distant), local)) modifier((c) => Object.assign(c, fusionner(c, distant)));
    }
    const contenu = lire();
    if (distant && identiques(contenu, distant)) return;
    if (!data) {
      const { error } = await sb.from('progression').insert({ contenu });
      if (!error) return;
      if (error.code !== '23505') throw error; // 23505 : l'autre appareil vient de créer la ligne
    } else {
      const { data: ecrit, error } = await sb.from('progression')
        .update({ contenu, version: data.version + 1, modifie_le: new Date().toISOString() })
        .eq('version', data.version).select('version');
      if (error) throw error;
      if (ecrit.length) return;
    }
  }
  throw new Error('conflit');
}

let tour: Promise<void> | undefined, encore = false;
export function synchroniser(): Promise<void> {
  if (!synchroActive || !localStorage.getItem(SESSION)) return Promise.resolve();
  if (tour) { encore = true; return tour; }
  return (tour = (async () => {
    passer('en-cours');
    try {
      const sb = await ouvrir();
      const { data, error } = await sb.auth.getSession();
      if (error) throw error;
      if (!data.session) return passer('deconnecte');
      do { encore = false; await echanger(sb); } while (encore);
      passer('a-jour');
    } catch { passer('erreur'); }
    finally { tour = undefined; }
  })());
}

/** Renvoie un message d'erreur, ou rien si la connexion a réussi. */
export async function connecter(email: string, password: string): Promise<string | undefined> {
  try {
    const { error } = await (await ouvrir()).auth.signInWithPassword({ email, password });
    if (error) return error.code === 'invalid_credentials'
      ? 'E-mail ou mot de passe incorrect.'
      : 'Le service de synchronisation ne répond pas. Ta progression reste enregistrée ici : réessaie plus tard.';
  } catch { return 'Connexion impossible. Vérifie ton réseau, puis réessaie.'; }
  await synchroniser();
}
export async function deconnecter() {
  await (await ouvrir()).auth.signOut({ scope: 'local' });
  passer('deconnecte');
}

export function demarrer() {
  if (!synchroActive) return;
  let attente = 0;
  const bientot = () => { clearTimeout(attente); attente = window.setTimeout(synchroniser, 1500); };
  document.addEventListener('carnet', bientot);
  // En quittant la page comme en y revenant.
  document.addEventListener('visibilitychange', () => { clearTimeout(attente); synchroniser(); });
  window.addEventListener('online', synchroniser);
  synchroniser();
}
