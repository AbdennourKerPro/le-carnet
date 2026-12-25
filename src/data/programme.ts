export interface Chapitre {
  n: number;
  titre: string;
  semaines: string;
  slug?: string; // présent seulement si le chapitre est publié
}
export interface Partie { titre: string; chapitres: Chapitre[] }

export const programme: Partie[] = [
  { titre: 'Mise en route', chapitres: [
    { n: 0, titre: 'Métiers, entretiens et test de départ', semaines: '1', slug: '0-mise-en-route' },
  ] },
  { titre: 'Probabilités', chapitres: [
    { n: 1, titre: 'Dénombrement et espaces de probabilité', semaines: '2', slug: '1-denombrement' },
    { n: 2, titre: 'Conditionnement et formule de Bayes', semaines: '3', slug: '2-conditionnement' },
    { n: 3, titre: 'Variables aléatoires, espérance, indicatrices', semaines: '4', slug: '3-esperance' },
    { n: 4, titre: 'Lois continues et jointes, statistiques d’ordre', semaines: '5', slug: '4-lois-continues' },
    { n: 5, titre: 'Covariance, vecteurs gaussiens, espérance conditionnelle', semaines: '6', slug: '5-covariance' },
    { n: 6, titre: 'Inégalités, loi des grands nombres, TCL', semaines: '7', slug: '6-grands-nombres' },
    { n: 7, titre: 'Chaînes de Markov et marches aléatoires', semaines: '8', slug: '7-chaines-de-markov' },
    { n: 8, titre: 'Martingales et temps d’arrêt', semaines: '9', slug: '8-martingales' },
  ] },
  { titre: 'Statistiques', chapitres: [
    { n: 9, titre: 'Estimation, maximum de vraisemblance, bootstrap', semaines: '10', slug: '9-estimation' },
    { n: 10, titre: 'Tests, p-values et tests multiples', semaines: '11', slug: '10-tests' },
    { n: 11, titre: 'Inférence bayésienne', semaines: '12', slug: '11-inference-bayesienne' },
    { n: 12, titre: 'Régression et régularisation', semaines: '13', slug: '12-regression' },
    { n: 13, titre: 'Séries temporelles, GARCH, cointégration', semaines: '14', slug: '13-series-temporelles' },
  ] },
  { titre: 'Marchés et décision', chapitres: [
    { n: 14, titre: 'Produits, carnet d’ordres, futures', semaines: '15', slug: '14-marches' },
    { n: 15, titre: 'Options : payoffs, parité, arbitrage', semaines: '16', slug: '15-options' },
    { n: 16, titre: 'Paris, critère de Kelly, théorie des jeux', semaines: '17', slug: '16-paris-kelly-jeux' },
    { n: 17, titre: 'Market making', semaines: '18', slug: '17-market-making' },
  ] },
  { titre: 'Méthodes quantitatives', chapitres: [
    { n: 18, titre: 'Arbre binomial, brownien, Itô, Black-Scholes', semaines: '19', slug: '18-black-scholes' },
    { n: 19, titre: 'Grecques, couverture, volatilité implicite', semaines: '20', slug: '19-grecques' },
    { n: 20, titre: 'Signaux et construction de portefeuille', semaines: '21', slug: '20-portefeuille' },
    { n: 21, titre: 'Backtest, surapprentissage et coûts', semaines: '22', slug: '21-backtest' },
  ] },
  { titre: 'Spécialisation', chapitres: [
    { n: 22, titre: 'Market making, fonds systématique ou banque', semaines: '23-24', slug: '22-specialisation' },
    { n: 23, titre: 'Entretiens blancs et révisions', semaines: '25-26', slug: '23-entretiens-blancs' },
  ] },
];

export const tousLesChapitres = programme.flatMap((p) => p.chapitres);
