import { parse } from 'yaml';

export interface Exercice {
  id: string; niveau: 1 | 2 | 3; titre: string; enonce: string; indices: string[];
  /** Absente pour une question ouverte, que l'on s'auto-évalue. */
  reponse?: { valeur: string; affichage: string; tolerance?: number };
  solution: string; source?: string;
}
export interface Question { id: string; enonce: string; choix: string[]; bonne: number; explication: string; theme?: string }
export interface Carte { id: string; recto: string; verso: string }
export interface ExoPython { id: string; titre: string; enonce: string; depart: string; tests: string; solution: string }
export interface Donnees { exercices: Exercice[]; quiz?: { minutes: number; questions: Question[] }; cartes: Carte[]; python?: ExoPython[] }

const fichiers = import.meta.glob('../data/ch*.yaml', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;

export const donnees: Record<number, Donnees> = Object.fromEntries(
  Object.entries(fichiers).map(([chemin, brut]) => [
    Number(chemin.match(/ch(\d+)\.yaml$/)![1]),
    { exercices: [], cartes: [], ...parse(brut) } as Donnees,
  ]),
);
