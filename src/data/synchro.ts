/**
 * Projet Supabase de la synchronisation. Ces deux valeurs sont publiques par nature :
 * ce sont les règles d'accès de la table (supabase/migrations) qui protègent les données.
 * Ne jamais mettre ici une clé « secret » ou « service_role ».
 * Laissées vides, le site marche sans synchronisation.
 */
export const SUPABASE_URL: string = import.meta.env.PUBLIC_SUPABASE_URL ?? 'https://odiebdlkmfoifeduczjr.supabase.co';
export const SUPABASE_CLE: string = import.meta.env.PUBLIC_SUPABASE_CLE ?? 'sb_publishable_iv8VejSbdm84xr99XxvmwQ_qR5PTmY1';
export const synchroActive = Boolean(SUPABASE_URL && SUPABASE_CLE);
