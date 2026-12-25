# Le Carnet

Parcours de préparation aux entretiens de quantitative trading. Site statique Astro.

- `npm run dev` : site en local. `npm run build` : version à publier (`SITE` et `BASE` à fournir pour GitHub Pages).
- `src/content/chapitres/chNN.mdx` : cours. `src/data/chNN.yaml` : exercices, quiz, cartes, Python. `src/data/programme.ts` : un chapitre est publié quand il a un `slug`.
- `verification/verifier.py` : recalcule chaque réponse chiffrée. Toute nouvelle réponse sans recalcul fait échouer le script.
- `verification/exporter_enonces.py <dossier> <NN>` : énoncés sans réponses, pour une résolution à l'aveugle.
- Environnement Python : `python3 -m venv .venv && .venv/bin/pip install numpy sympy pyyaml`

## Publication

Chaque envoi sur `main` publie le site sur GitHub Pages (`.github/workflows/publier.yml`). Dans le dépôt : Settings, Pages, Source : « GitHub Actions ». L'adresse et le sous-dossier sont trouvés tout seuls.

## Synchronisation (facultative)

La progression vit dans le navigateur. Une base Supabase permet de la partager entre appareils ; sans elle, ou si elle est en pause, le site marche normalement.

1. Appliquer `supabase/migrations/` à un projet Supabase réservé au site.
2. Dans Supabase, Authentication : créer son compte (Users, Add user), puis interdire les nouvelles inscriptions (Sign In / Providers, « Allow new users to sign up »).
3. Mettre l'adresse du projet et sa clé **publiable** dans `src/data/synchro.ts`. Jamais de clé secrète.
4. Se connecter sur chaque appareil depuis la page Progression.

Un projet gratuit peu utilisé pendant une semaine peut être mis en pause : le réactiver depuis le tableau de bord Supabase. La fusion garde, pour chaque exercice ou carte, l'action la plus récente.
