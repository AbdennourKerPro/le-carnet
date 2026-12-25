// La fiche « L'essentiel » d'un chapitre : la liste de ses encadrés, tirée du texte MDX.
export type Genre = 'definition' | 'theoreme' | 'exemple' | 'piege' | 'methode';
export const noms: Record<Genre, string> = { definition: 'Définition', theoreme: 'Théorème', exemple: 'Exemple', piege: 'Piège', methode: 'Méthode' };
const slug = (t: string) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export const ancre = (genre: Genre, titre: string) => `${genre}-${slug(titre)}`;

export function extraire(corps: string) {
  const vus = new Set<string>();
  return [...corps.matchAll(/<Bloc genre="(definition|theoreme|methode|piege)" titre="([^"]*)">/g)].map(([, g, titre]) => {
    const genre = g as Genre, id = ancre(genre, titre);
    if (vus.has(id)) throw new Error(`Deux encadrés ont la même ancre : ${id}`);
    vus.add(id);
    return { genre, titre, id };
  });
}
