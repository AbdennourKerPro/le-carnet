# Refonte du design du Carnet : plan d'implémentation

Ce document décrit une refonte complète de l'apparence du site, à appliquer plus tard. Rien n'est encore modifié dans `src/`.

Deux fichiers l'accompagnent et font référence pour toutes les valeurs :

- `docs/refonte/maquette.html` : maquette autonome (polices incluses) d'un chapitre, des exercices, du quiz, de l'accueil et des révisions. À ouvrir dans un navigateur, à 1440 px puis à 375 px de large. Le bouton « Me tester » y fonctionne.
- `docs/refonte/maquette.css` : la feuille de style de la maquette. Elle utilise **les mêmes noms de classes et de variables que le site**. Quand ce plan dit « comme la maquette », la règle exacte est dans ce fichier.

## 1. Objectif et périmètre

Demande : un site monochrome, fond noir et écriture blanche, pensé pour lire longtemps et retenir.

Ce qui change :

- toutes les couleurs, les polices, l'échelle typographique et les espacements ;
- la façon de montrer un état (acquis, à retravailler, juste, faux), qui ne passe plus par la teinte ;
- les encadrés du cours, différenciés par leur forme ;
- les 22 outils interactifs, redessinés en blanc, gris et hachures ;
- cinq ajouts pour la mémorisation et la navigation (section 6).

Ce qui ne change pas :

- le contenu : aucun fichier `src/content/chapitres/*.mdx` ni `src/data/*.yaml` n'est modifié ;
- `src/scripts/carnet.ts` et `src/scripts/synchro.ts` : le format des données (`version: 1`) et la synchronisation restent tels quels ;
- la grille symétrique à trois colonnes, l'en-tête symétrique, les adresses des pages ;
- `astro.config.mjs`, dont `build.inlineStylesheets: 'always'` (les hachures des graphiques en dépendent, voir 5.3).

Règles de travail :

- Ne pas pousser sur `main` sans accord explicite : un envoi publie le site.
- Ne jamais vider le `localStorage` de `http://localhost:4322` : c'est la progression réelle de l'utilisateur.
- Avant de commencer, mesurer l'état actuel (section 8, « Mesures de départ »).

## 2. Principes

1. **Aucune information par la teinte.** Il n'y a que du noir, du blanc et des gris neutres. Un état se lit par la forme (plein, creux, coin plié, hachures, tirets), par l'épaisseur, et par un mot.
2. **Un seul vocabulaire de formes, partout.**
   - Plein blanc : fait, principal, à retenir.
   - Creux (contour seul) : restant, secondaire.
   - Coin plié (triangle blanc en haut à droite) : à retravailler.
   - Hachures : alerte, perte, piège.
   - Tirets : série de comparaison dans un graphique.
3. **Blanc pur réservé à ce qui compte.** Le texte courant est un blanc légèrement adouci (`#e8e8e8`) pour limiter l'éblouissement sur fond noir. Le blanc pur (`#fff`) sert aux titres, aux mots en gras, aux formules centrées, aux traits et aux états pleins. Le gras devient ainsi un vrai signal.
4. **Coins droits pour ce qui se lit, coins arrondis (6 px) pour ce qui se clique.** Encadrés, cartes, tableaux, étiquettes : coins droits. Boutons, champs, cases d'exercice, boutons repliables : coins arrondis.
5. **Symétrie.** Grille `13 | 3,5 | 38 | 3,5 | 13 rem`. En-tête : deux liens, la marque, deux liens. Accueil : échelle symétrique autour de la colonne centrale.
6. **Sobriété.** Pas de majuscules pour les étiquettes, pas de points médians, pas de flèche dans les libellés, pas d'ombre, pas de dégradé décoratif, pas d'animation d'entrée. Les seuls mouvements sont ceux qui existent déjà (largeur des barres, défilement doux).

## 3. Variables

Remplacer le bloc `:root` de `src/styles/global.css` et **supprimer** le bloc `@media (prefers-color-scheme: dark)` : le site n'a plus qu'un thème.

```css
:root {
  color-scheme: dark;
  --fond: #000;        /* page */
  --voile: #151515;    /* surfaces en retrait : exemples, code, éditeur Python */
  --filet: #303030;    /* séparateurs décoratifs, ne portent aucune information (1,6:1) */
  --contour: #6b6b6b;  /* bords des contrôles et des marques creuses (3,9:1) */
  --discret: #a3a3a3;  /* texte secondaire (8,3:1) */
  --encre: #e8e8e8;    /* texte courant (17:1) */
  --blanc: #fff;       /* titres, gras, formules centrées, traits, états pleins (21:1) */
  --texte: 'Literata Variable', Georgia, serif;
  --ui: 'IBM Plex Sans Variable', system-ui, sans-serif;
  --code: 'IBM Plex Mono', ui-monospace, Menlo, monospace;
  --col: 38rem; --marge: 13rem; --entre: 3.5rem; --bord: 1.25rem;
  --cadre: calc(var(--col) + 2 * var(--marge) + 2 * var(--entre));
  --tete: 3.5rem; --haut: 0px;
  --hachures: repeating-linear-gradient(135deg, var(--blanc) 0 1.5px, transparent 1.5px 6px);
}
```

Les contrastes entre parenthèses sont calculés sur `#000`. `--discret` sur `--voile` donne 7,2:1.

Largeur totale : 38 + 26 + 7 = 71 rem, plus les bords = 73,5 rem. Le point de rupture à `74rem` reste valable.

### Correspondance avec les anciennes variables

| Ancienne | Nouvelle | Remarque |
|---|---|---|
| `--feuille` | `--fond` | fond de page, fond des barres collantes |
| `--page` | `--voile` | surfaces en retrait |
| `--encre` (couleur de texte) | `--encre` | inchangé |
| `--encre` (bord fort, filet de 3 px, fond d'un bouton plein) | `--blanc` | à changer cas par cas |
| `--discret` | `--discret` | inchangé |
| `--filet` (séparateur entre deux lignes) | `--filet` | inchangé |
| `--filet` (bord d'un champ, d'un bouton repliable, d'une case, d'une carte) | `--contour` | un bord de contrôle doit atteindre 3:1 |
| `--achat`, `--achat-fond`, `--vente`, `--vente-fond`, `--marque` | supprimées | remplacées par des formes, section 5 |
| `--texte`, `--ui` | mêmes noms | nouvelles polices |

`--texte` n'est utilisée que dans `global.css`. `color-mix(in srgb, var(--encre) …)` sert à des survols : les remplacer par un changement de bord (`border-color: var(--blanc)`), comme dans la maquette.

## 4. Typographie

### Polices

| Rôle | Police | Pourquoi |
|---|---|---|
| Lecture, titres | Literata (variable, avec taille optique) | Dessinée pour la lecture longue sur écran. Empattements solides qui tiennent en blanc sur noir. La taille optique affine automatiquement les grands titres. |
| Interface, étiquettes, chiffres | IBM Plex Sans (variable) | Chiffres de même largeur par défaut (les nombres s'alignent partout). Zéro sans barre, qui ne se confond pas avec ∅. Hauteur d'x proche de Literata (516 contre 507 pour 1000). |
| Code | IBM Plex Mono 400 | Même famille que l'interface. |

Vérifié sur les fichiers des paquets : Literata a les axes `opsz` 7 à 72 et `wght` 200 à 900. IBM Plex Sans a `wght` 100 à 700 : **aucune graisse d'interface au-dessus de 700**. Les symboles `→`, `≤`, `≥` et `≈` sont dans un sous-ensemble séparé (« extra »), téléchargé seulement s'ils apparaissent : ne pas en mettre dans les libellés. Hors formules, le contenu actuel n'utilise que `−` et `€` (présents), un `≈` et six `★`. Le `★` n'existe dans aucune des deux polices : il s'affichera dans la police de secours, à vérifier à l'écran.

```bash
npm i @fontsource-variable/literata @fontsource-variable/ibm-plex-sans @fontsource/ibm-plex-mono
```

```bash
npm rm @fontsource-variable/archivo @fontsource-variable/stix-two-text
```

En tête de `global.css` :

```css
@import '@fontsource-variable/literata/opsz.css';
@import '@fontsource-variable/literata/wght-italic.css';
@import '@fontsource-variable/ibm-plex-sans/wght.css';
@import '@fontsource/ibm-plex-mono/latin-400.css';
@import 'katex/dist/katex.min.css';
```

Poids (sous-ensemble latin) : Literata 120 Ko, italique 57 Ko, Plex Sans 46 Ko, Plex Mono 14 Ko. Aujourd'hui : Archivo 90 Ko, STIX Two Text 29 Ko, italique 31 Ko. C'est donc environ 90 Ko de plus, téléchargés une fois. Si c'est trop, remplacer `opsz.css` par `wght.css` (55 Ko) : on ne perd que la taille optique.

Supprimer toute trace de `font-stretch` (propre à Archivo).

### Échelle

| Élément | Règle |
|---|---|
| Texte courant | `400 1.1875rem/1.7 var(--texte)`, soit 19 px. Sous `40rem` : `1.0625rem`. |
| `body` | ajouter `font-variant-numeric: lining-nums; font-optical-sizing: auto; -webkit-font-smoothing: antialiased;` |
| `h1` | Literata 620, `clamp(2rem, 1.4rem + 2.6vw, 2.875rem)/1.1`, `letter-spacing: -.015em` |
| `h2` | Literata 620, `1.625rem/1.2`, marges `4.5rem 0 1.1rem`. Sous `40rem` : `1.4375rem`, marge haute `3.5rem`. |
| `h3` | Literata 620, `1.25rem/1.3`, marges `2.75rem 0 .7rem` |
| `h4` | Plex Sans 700, `1.0625rem/1.3` |
| `strong`, `b` | `font-weight: 650; color: var(--blanc)` |
| Interface | Plex Sans, `.9375rem` à `1rem` |
| Étiquettes (`.groupe`, `.genre`, `.etat`, en-têtes de tableau) | `700 .8125rem/1.2 var(--ui)`, `letter-spacing: .02em`, casse normale |
| KaTeX | `1.1em` (1.08em sous `40rem`). `.katex-display { color: var(--blanc) }` |
| Code en ligne | `.88em var(--code)`, fond `--voile` |

La colonne de 38 rem à 19 px donne environ 73 caractères par ligne au plus (77 mesurés à 18 px dans la maquette).

Les `h2` du cours n'ont plus de filet au-dessus : l'espace et le numéro en marge (6.1) suffisent. Supprimer `.prose h2 { border-top … }`.

## 5. Changements fichier par fichier

### 5.1 `src/styles/global.css`

Reprendre `docs/refonte/maquette.css` comme base pour : `body`, titres, liens, focus, boutons, champs, `.entete`, `main`, `summary`, `.replie`, tableaux, `.katex`, `.retour`. Points à ne pas oublier :

- `::selection { background: var(--blanc); color: var(--fond); }`
- Liens : blancs, soulignés d'un trait `--contour` de 1 px ; au survol, trait blanc de 2 px.
- `:focus-visible { outline: 2px solid var(--blanc); outline-offset: 3px; }`
- Boutons : bord `1px solid var(--contour)`, texte blanc ; survol : bord blanc. `.plein` : fond blanc, texte noir.
- `input[type='range'], input[type='radio'], input[type='checkbox'] { accent-color: var(--blanc); }`
- `.entete a` : `--discret`, blanc au survol ; lien courant : blanc, 600, souligné de 2 px.
- `.entete .marque` : `620 1.25rem/1 var(--texte)`.
- `.replie` : plus de cadre. `padding: 1rem 0 1rem 1.4rem; border-left: 1px solid var(--contour);`
- `.retour` : plus de fond. `padding: .2rem 0 .2rem 1rem; border-left: 3px solid var(--blanc); color: var(--blanc);` et `.retour.faux { border-left-style: dashed; }`. Le texte dit déjà si c'est juste ou faux.
- Cadre commun des 22 outils (la longue liste de sélecteurs `*-carnet`) : remplacer `border` et `border-radius` par `border-block: 1px solid var(--contour); padding: 1.25rem 0 1.4rem;`. Sans bords latéraux, les contrôles s'alignent sur la colonne de texte et un outil ne se confond pas avec un encadré « Méthode ».
- Formules larges : garder `margin-inline: calc(-1 * var(--entre))` au-dessus de `74rem`. Largeur utile : 38 + 7 = 45 rem, comme aujourd'hui (40 + 5).
- Numéros de section en marge : règles de 6.1.
- Mode rappel : règles de 6.3.
- Impression : règles de 6.6.

### 5.2 `src/layouts/Page.astro`

Dans `<head>` :

```html
<meta name="color-scheme" content="dark" />
<meta name="theme-color" content="#000000" />
```

Juste après `<body>`, le motif de hachures partagé par tous les graphiques :

```html
<svg width="0" height="0" aria-hidden="true" style="position:absolute">
  <defs><pattern id="hachures" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="1.6" height="7" fill="#fff" /></pattern></defs>
</svg>
```

Ne pas mettre `display: none` sur ce `<svg>` : certains navigateurs n'appliquent plus le motif.

### 5.3 Grammaire des graphiques (les 22 outils)

Une seule grammaire :

| Rôle | Rendu |
|---|---|
| Série principale (courbe) | trait plein blanc, 3 px |
| Série de comparaison (courbe) | trait `--discret`, 2,5 px, `stroke-dasharray: 7 6` |
| Marque principale (point, barre) | pleine, blanche |
| Marque opposée ou secondaire (point, barre) | creuse : `fill: var(--fond); stroke: var(--blanc); stroke-width: 1.5` |
| Repère (« ici », point choisi, seuil) | anneau : `fill: var(--fond); stroke: var(--blanc); stroke-width: 2.5`, rayon un peu plus grand que les points voisins |
| Curseur vertical | trait blanc 1,5 px, `stroke-dasharray: 2 4` |
| Zone principale (aire) | `fill: var(--blanc); opacity: .22` |
| Zone opposée (aire : perte, erreur) | `fill: url(#hachures); opacity: .6` |
| Axes | `stroke: var(--contour)` ; texte des axes en `--discret` |

`fill: url(#hachures)` écrit dans une feuille de style se résout par rapport au document parce que les styles sont dans la page (`inlineStylesheets: 'always'`). Vérifié dans la maquette. Si le site revenait à des fichiers CSS séparés, il faudrait passer par l'attribut `fill="url(#hachures)"`.

Pour un élément HTML (pas SVG), les hachures sont `background: var(--hachures)`.

Table de correspondance, à appliquer dans `src/components/` :

| Outil (chapitre) | Aujourd'hui | À faire |
|---|---|---|
| `Anniversaires` (1) | `.courbe` trait achat ; `.curseur` trait vente ; `.point` plein vente (attributs dans le balisage) | courbe blanche ; curseur vertical tireté ; point en anneau |
| `Reflexion` (1) | chemin achat ; début réfléchi tireté vente ; cercle `--marque` | chemin blanc plein 3,5 px ; début réfléchi `--discret` tireté ; cercle en anneau. Légende : « En trait plein, le chemin d’origine. En pointillés, son début réfléchi. La suite est commune. » |
| `Depistage` (2) | `.vrais` fond achat ; `.fausses` fond vente | `.vrais` fond blanc ; `.fausses` fond `var(--hachures)` avec `box-shadow: inset 0 0 0 1px var(--contour)`. Texte : « vrais positifs (en plein) » et « faux positifs (hachurés) » |
| `Poisson` (3) | `rect` achat ; `circle` vente ; légende `.b`, `.po` | barres blanches ; points en anneau ; légende : carré blanc plein et rond creux |
| `Ordre` (4) | `.courbe` achat ; `.moyenne` tiretée vente ; `.choisi` plein vente | courbe blanche ; moyenne tiretée `--discret` ; `.choisi` en anneau. Texte : « (point cerclé) » au lieu de « (point rouge) » |
| `Gaussien` (5) | `.prevision` trait achat ; `.ecart` trait vente 6 px ; `.point` plein vente ; légende | prévision blanche 3,5 px ; écart `--discret` 6 px ; point en anneau ; légende alignée sur ces trois marques |
| `Somme` (6) | `.barre` achat .45 ; `.queue` vente .9 | `.barre` blanc à `.35` ; `.queue` blanc plein. Texte : « (barres pleines) » au lieu de « (en rouge) » |
| `Marche` (7) | `.gagne` trait achat ; `.perd` trait vente ; les autres dans la couleur du texte | `.gagne` blanc plein ; `.perd` `--discret` tireté `5 4` ; les autres `--contour` 1 px. Texte : « En trait plein, les parties gagnées. En pointillés, les ruines. En trait fin, celles qui durent plus de 300 coups. » |
| `Arret` (8) | `.gagne` plein achat ; `.perd` plein vente | `.gagne` plein blanc ; `.perd` creux |
| `Vraisemblance` (9) | `.zone` achat .22 ; `.courbe` achat | zone blanche `.22` ; courbe blanche |
| `Decouvertes` (10) | `.c0` trait vente ; `.c1` trait achat ; `.faux` aire vente ; `.vrai` aire achat | `.c0` `--discret` tireté ; `.c1` blanc plein ; `.faux` hachures ; `.vrai` blanc `.22`. Texte : « Sans avantage, en pointillés ; avec avantage, en trait plein. » Ajouter une légende pour les deux zones si elles ne sont nommées nulle part. |
| `Croyance` (11) | `.zone` achat .25 ; `.post` trait achat ; `.prior` trait vente | zone blanche `.22` ; `.post` blanc 3 px ; `.prior` `--discret` 1,5 px plein ; vraisemblance : garder les pointillés, en `--discret`. Texte : « A priori en trait fin, vraisemblance en pointillés, a posteriori en trait épais. » |
| `Regularisation` (12) | `.aj` trait achat ; `.pt` plein vente | ajustement blanc ; points creux (`stroke: var(--discret)`) |
| `Serie` (13) | `.serie` et `.barre` achat ; `.bande` vente .2 | série et barres blanches ; bande blanche à `.14` |
| `Ordres` (14) | `.v` vente .3 ; `.a` achat .3 ; `.pris` plein vente | `.a` blanc `.25` ; `.v` hachures `.6` ; `.pris` blanc plein |
| `Payoff` (15) | `.gain` trait achat ; `.plus` achat .2 ; `.moins` vente .2 | trait blanc 3,5 px ; `.plus` blanc `.22` ; `.moins` hachures `.6` (c'est le graphique de la maquette) |
| `Kelly` (16) | `.g` trait achat ; `.ici` plein vente | courbe blanche ; `.ici` en anneau |
| `Cotation` (17) | `.g` trait achat | courbe blanche |
| `Arbre` (18) | `.g` trait achat ; `.p` plein achat ; `.ici` plein vente | traits et nœuds blancs ; `.ici` en anneau, plus grand |
| `Couverture` (19) | `.plus` plein achat ; `.moins` plein vente | `.plus` plein blanc ; `.moins` creux |
| `Estimation` (20) | `.b` plein achat ; `.c` plein vente | `.b` plein blanc ; `.c` creux |
| `Backtest` (21) | `.dans` trait achat ; `.apres` trait vente | `.dans` blanc plein ; `.apres` blanc tireté `7 6` (même série, hors échantillon) |
| `Tirage` (23) | aucune couleur | rien, sauf les variables renommées |

Pour chaque outil : remplacer aussi les variables de la section 3, puis regarder le rendu à 1440 px et à 375 px. Deux séries doivent se distinguer sans légende de couleur. Si deux marques se chevauchent et deviennent illisibles, épaissir le contour de la marque creuse plutôt que d'ajouter un gris.

### 5.4 `src/components/Bloc.astro`

La forme dit le rôle :

| Genre | Forme |
|---|---|
| Théorème | cadre blanc de 1,5 px sur les quatre côtés ; étiquette inversée (fond blanc, texte noir). C'est le résultat « encadré », comme au tableau. |
| Définition | barre blanche de 3 px à gauche ; étiquette à contour blanc |
| Méthode | cadre `--contour` de 1 px ; étiquette à contour `--contour` |
| Piège | bande hachurée de 9 px à gauche (`::before` avec `var(--hachures)`) ; étiquette à contour blanc tireté |
| Exemple | fond `--voile` ; étiquette sans cadre, en `--discret` |

Tous : coins droits, `margin: 2rem 0`, `padding: 1.15rem 1.4rem 1.25rem` (sous `40rem` : `1rem 1.1rem 1.1rem`). Titre : `650 1.0625rem/1.35 var(--ui)`, blanc, en `flex` avec l'étiquette. Règles exactes : `.bloc`, `.theoreme`, `.definition`, `.methode`, `.piege`, `.exemple` dans `maquette.css`.

Nouveau balisage (l'ancre et le bouton servent en 6.2 et 6.3) :

```astro
---
import { ancre } from '../lib/fiche';
const voir = { definition: 'Afficher l’énoncé', theoreme: 'Afficher l’énoncé', methode: 'Afficher la méthode', piege: 'Afficher l’explication' };
---
<aside class:list={['bloc', genre]} id={ancre(genre, titre)} tabindex="-1">
  <p class="titre"><span class="genre">{noms[genre]}</span> {titre}</p>
  {genre !== 'exemple' && <button type="button" class="voir">{voir[genre]}</button>}
  <slot />
</aside>
```

Les styles du composant sont limités au composant : les règles qui dépendent de `.rappel` (un ancêtre) vont dans `global.css`.

### 5.5 `src/components/Preuve.astro`

Rien à changer dans le fichier : il hérite de `summary` et `.replie`.

### 5.6 `src/pages/chapitres/[slug].astro`

- En-tête : le numéro du chapitre passe en marge gauche, sans point (`<span class="no">{chapitre.n}</span>` dans le `h1`). La ligne `.duree` garde son texte actuel. `.objectifs` perd son fond : un filet `--filet` au-dessus, l'intitulé « À la fin, tu sauras » en étiquette.
- Plan (colonne gauche) : chaque ligne commence par une pastille. Creuse : pas encore lue. Pleine : lue (`data-lu`). Entourée d'un anneau : section en cours (`aria-current`). Plus de trait vertical. Règles `.plan ol a…` de la maquette.
- Plan sur écran étroit : la barre collante garde son fonctionnement (`<details>`). Ajouter une ligne de lecture de 2 px sous la barre : `.plan::after` dont la largeur vaut `calc(var(--part) * 100%)`. `--part` est la part du cours déjà défilée, posée par `suivre()`. Pas de ligne de lecture sur grand écran : les pastilles du plan disent déjà où on en est.
- Fonds `var(--feuille)` de la barre et de la liste déroulante : `var(--fond)`. Remplacer l'ombre de la liste par `border-bottom: 1px solid var(--blanc)`.
- Colonne droite, renommée « Tes repères » : la jauge devient une grille de cases, une par exercice, avec les trois états des exercices (5.7). Puis la ligne du quiz, la ligne des cartes, et un bouton « Me tester sur le cours » (6.3). `.suivi .ligne:hover` : texte blanc.
- Frontière entre le cours et l'entraînement : c'est la section « L’essentiel » (6.2) qui porte le filet blanc de 3 px. Les `h2` des parties suivantes (Exercices, Python, Quiz, Sources) gardent un filet `--filet` de 1 px et `padding-top: 1.75rem`.
- `.sources`, `.voisins` : mêmes structures, nouvelles variables ; filet de `.voisins` en blanc.

### 5.7 `src/components/Exercices.astro`

| Élément | Non fait | Acquis | À retravailler |
|---|---|---|---|
| Case de l'aperçu (`.apercu a`) | bord `--contour`, chiffre `--discret` | fond blanc, chiffre noir | bord blanc, chiffre blanc, coin plié : `background: linear-gradient(225deg, var(--blanc) 0 .62rem, transparent .62rem)` |
| Étiquette (`.etat`) | vide | fond blanc, texte noir | contour blanc, coin plié |
| Pastille de légende | | carré plein | carré à coin plié |

- `.apercu` : plus de cadre. `padding: 1.1rem 0; border-block: 1px solid var(--filet);`. Cases de `2.25rem`, coins de 6 px.
- `.bilan button[aria-pressed='true']` : fond blanc, texte noir.
- Le script du composant écrit déjà « Acquis » et « À retravailler » dans `.etat` : l'état reste donc lisible sans la forme.
- À ajouter dans le script : compléter l'`aria-label` de chaque case avec son état (« Exercice 8.4, acquis »).

### 5.8 `src/components/Quiz.astro`

La correction ne colore plus les lignes. Dans `corriger()`, après l'ajout des classes :

- la bonne réponse reçoit `.juste` et une mention `<em class="mention">Bonne réponse</em>` ;
- une mauvaise réponse choisie reçoit `.erreur` et `<em class="mention">Ta réponse</em>` ;
- si la réponse choisie est la bonne, la mention est « Ta réponse, juste » ;
- les autres lignes reçoivent `.neutre`.

Au relancement (`.lancer`), retirer les mentions et la classe `.neutre`, en plus de ce qui est déjà retiré.

Styles : `.juste` bord blanc de 1 px et texte blanc ; `.erreur` texte `--discret` barré ; `.neutre` texte `--discret` ; `.mention` à droite, en étiquette. Règles `.quiz label…` de la maquette. Ces classes sont posées par le script : les déclarer avec `:global(...)`, comme aujourd'hui.

Autres : `.chrono` fond `--fond` ; `.depart` bord `--contour`, coins droits ; `.explication` sans fond, filet `--contour` à gauche ; `.bilan` cadre blanc de 1,5 px, coins droits.

### 5.9 `src/components/Python.astro`

`textarea` et `.sortie` : fond `--voile`, bord `--contour`, `font: .9375rem/1.6 var(--code)`. Blocs `pre` : fond `--voile`.

### 5.10 `src/pages/index.astro`

Voir 6.5 pour le bloc « Aujourd’hui ». Pour l'échelle :

- `.barre` : hauteur fixe `.75rem` (au lieu de `100%`), centrée. Côté acquis : pleine, blanche. Côté à travailler : creuse, `box-shadow: inset 0 0 0 1px var(--contour)`.
- Chiffres : côté acquis blanc 700 ; côté à travailler `--discret` 400. Supprimer `color: var(--achat)` et `color: var(--vente)`.
- « Tu en es ici » : un filet blanc de 1 px sur toute la largeur, avec au centre une étiquette inversée. Balisage `<div class="ici"><span>Tu en es ici</span></div>`, règles `.ici` de la maquette. Le script crée aujourd'hui un `div.spread` et lui recopie l'attribut de portée du composant : faire de même pour le `span`, ou déclarer ces règles avec `:global`.
- Supprimer la couleur en dur `#14291f`.
- La note « Les chapitres en gris ne sont pas encore écrits » : tous les chapitres sont publiés, la supprimer si aucune ligne n'a la classe `attente`.

### 5.11 `src/pages/revisions.astro`

- Carte : cadre blanc de 1,5 px, coins droits, `min-height: 16rem`. Recto `1.5rem/1.4`, blanc. Verso séparé par un filet `--contour`.
- Au-dessus de la carte : une ligne avec le compte à gauche et « Chapitre n » à droite (le déplacer hors de la carte), puis une ligne d'avancement de 2 px (part des cartes de la séance déjà sues).
- Raccourcis clavier : voir 6.4.

### 5.12 Autres fichiers

- `src/pages/calcul-mental.astro` : cadre de `calcul-carnet` en `border: 1px solid var(--contour)`, coins droits ; le reste suit les variables.
- `src/pages/progression.astro` : `.bouton:focus-within` avec le contour de focus blanc ; tableau et champs suivent les variables.
- `src/pages/404.astro` : rien de particulier.
- `public/favicon.svg` : fond `#000`, barres de gauche `#fff`, barres de droite `#6b6b6b`.
- `public/_astro/Page.Di8p_1Dv.css`, `_slug_.DSLXJKjc.css`, `index.B-u2IIUY.css` : anciennes feuilles gardées pour des pages en cache pendant dix minutes, le 25 décembre 2026. Elles ne servent plus : les supprimer.
- `README.md` : mettre à jour le paragraphe sur le design s'il décrit les couleurs.

## 6. Ajouts pour la mémorisation et la navigation

### 6.1 Sections numérotées

Chaque `h2` du cours reçoit un numéro « 8.3 », dans la marge gauche sur grand écran, au-dessus du titre sinon. Un numéro donne un repère stable (« la 8.3 ») et permet de savoir où on est dans le chapitre.

Dans `global.css` (les `h2` viennent du MDX et ne portent pas l'attribut de portée du composant) :

```css
.prose { counter-reset: section; }
.prose > h2 { position: relative; counter-increment: section; }
.prose > h2::before { content: var(--n) '.' counter(section); position: absolute; right: calc(100% + .75rem); top: .5em; font: 600 .9375rem/1 var(--ui); font-variant-numeric: tabular-nums; color: var(--discret); white-space: nowrap; }
@media (max-width: 74rem) { .prose > h2::before { position: static; display: block; margin-bottom: .5rem; } }
```

Sur `<article class="prose">` : `style={`--n:'${chapitre.n}'`}`. Seuls les `h2` enfants directs de l'article sont numérotés : ceux des parties Exercices, Python, Quiz et Sources sont dans des `<section>` et ne le sont pas.

Dans la barre du plan sur écran étroit, le texte courant devient « 8.3 S’arrêter au bon moment » pour les sections du cours.

### 6.2 Fiche « L’essentiel »

À la fin du cours, avant les exercices, une section `id="fiche"` liste tous les encadrés Définition, Théorème, Méthode et Piège du chapitre, dans l'ordre, avec un lien vers chacun. Il y en a 283 sur 24 chapitres, soit une douzaine par chapitre. Les exemples n'y figurent pas.

Nouveau fichier `src/lib/fiche.ts` :

```ts
export type Genre = 'definition' | 'theoreme' | 'methode' | 'piege' | 'exemple';
const slug = (t: string) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
export const ancre = (genre: string, titre: string) => `${genre}-${slug(titre)}`;
export function extraire(corps: string) {
  const vus = new Set<string>();
  return [...corps.matchAll(/<Bloc genre="(definition|theoreme|methode|piege)" titre="([^"]*)">/g)].map(([, genre, titre]) => {
    const id = ancre(genre, titre);
    if (vus.has(id)) throw new Error(`Deux encadrés ont la même ancre : ${id}`);
    vus.add(id);
    return { genre: genre as Genre, titre, id };
  });
}
```

Vérifié sur le contenu actuel : les 341 `<Bloc>` s'écrivent tous `<Bloc genre="…" titre="…">` dans cet ordre, aucun titre ne contient de formule, de `&` ni de `<`, et aucun titre n'est en double dans un chapitre.

Dans `[slug].astro` : `const fiche = extraire(entree.body ?? '')`. Vérifier que `entree.body` contient bien le texte MDX avec cette version d'Astro (7.5.3) ; sinon lire le fichier `entree.filePath`. Si `fiche` est vide, ne pas afficher la section.

Balisage et texte : voir `.fiche` dans la maquette. Titre « L’essentiel », phrase « Les N résultats du chapitre. Cache les énoncés et retrouve-les de tête avant de passer aux exercices. », bouton « Me tester ». Ajouter `['fiche', 'L’essentiel']` en tête de la liste `fin` du plan.

### 6.3 Mode rappel

Se tester de mémoire fixe mieux que relire. Le bouton « Me tester » (dans la fiche et dans « Tes repères ») cache le contenu des encadrés Définition, Théorème, Méthode et Piège. Le titre reste visible, avec un bouton « Afficher l’énoncé ». On essaie de retrouver l'énoncé, puis on l'affiche.

Dans `global.css` :

```css
.voir { display: none; font-size: .9375rem; padding: .5rem .8rem; }
.rappel .bloc:not(.exemple):not([data-vu]) > :not(.titre):not(.voir) { display: none; }
.rappel .bloc:not(.exemple):not([data-vu]) > .voir { display: inline-block; }
```

Dans le script de `[slug].astro` :

- un clic sur un bouton `[data-rappel]` bascule la classe `rappel` sur `article.prose`, retire tous les `data-vu`, met à jour le libellé des deux boutons (« Me tester » ou « Tout afficher ») et leur `aria-pressed` ;
- quand le mode s'active depuis la fiche, faire défiler jusqu'au premier encadré caché ;
- un clic sur `.voir` (écoute déléguée sur l'article) pose `data-vu` sur l'encadré et lui donne le focus.

L'état n'est pas enregistré : le mode se désactive au rechargement. Ne pas ajouter de champ à `Carnet`.

### 6.4 Raccourcis des révisions

Dans `revision-carnet` : `Espace` ou `Entrée` retourne la carte ; `1` = Pas su ; `2` = Su (seulement quand le verso est affiché).

- Ignorer la touche si `e.target` est un champ, ou si `Ctrl`, `Cmd` ou `Alt` est enfoncé.
- Si `e.target` est un bouton, ne pas traiter `Espace` ni `Entrée` : le navigateur déclenche déjà le clic, la carte serait notée deux fois.
- Sous les boutons, une ligne d'aide avec des `<kbd>`, cachée sur les écrans tactiles : `@media (hover: none) { .touches { display: none; } }`.

### 6.5 Accueil « Aujourd’hui »

Le titre d'accroche et le bouton « Reprendre » sont remplacés par la séance du jour, en trois lignes numérotées (c'est un ordre de passage : d'abord revoir, puis lire, puis calculer) :

| | Libellé | Détail | Action |
|---|---|---|---|
| 1 | Révisions | « 12 cartes à revoir » | Réviser |
| 2 | Lecture | « 8.3 S’arrêter au bon moment » | Reprendre |
| 3 | Calcul mental | « Dix minutes » | S’entraîner |

Chaque ligne est un seul lien. En dessous, une phrase : « Un parcours de 26 semaines, des probabilités au market making. » Balisage et règles : `.jour` dans la maquette.

Comportement (dans `afficher()`) :

- **Révisions.** Aucune carte due : détail « Aucune carte à revoir aujourd’hui », ligne en `--discret` (classe `fait`), action « Voir ».
- **Lecture.** Prendre l'entrée la plus récente de `carnet.lecons` (6.7). Si la section suivante existe dans le même chapitre : détail « n.k Titre », lien vers `…/chapitres/slug/#ancre`, action « Reprendre ». Sinon, revenir à la règle actuelle : le premier chapitre dont tous les exercices ne sont pas acquis, détail « n. Titre », action « Commencer » si rien n'a encore été fait, « Reprendre » sinon.
- **Calcul mental.** Texte fixe.

Pour connaître les sections de chaque chapitre, `index.astro` appelle `render()` sur chaque entrée de la collection et pose sur `.jour` un attribut `data-plan` : `{ "8": [["un-jeu-equilibre-a-chaque-instant", "Un jeu équilibré à chaque instant"], …] }` (titres de niveau 2 seulement, environ 8 Ko).

Sans JavaScript, la page affiche les trois lignes avec des textes par défaut : « Tes cartes à revoir », le chapitre 0, « Dix minutes ».

### 6.6 Impression

Toutes les couleurs passent par les variables : l'impression se règle en les inversant.

```css
@media print {
  :root { color-scheme: light; --fond: #fff; --voile: #f2f2f2; --filet: #bbb; --contour: #666; --discret: #444; --encre: #000; --blanc: #000; }
  .entete, .pied, .saut, .plan, .suivi, .voisins, .apercu, .voir, form, button { display: none !important; }
  body { font-size: 11pt; }
  .bloc, figure, table { break-inside: avoid; }
  h2, h3 { break-after: avoid; }
}
```

Y ajouter la liste des 22 outils `*-carnet` (la même que pour leur cadre commun) : ils ne s'impriment pas. En impression, `--blanc` vaut noir : c'est voulu, la variable désigne « l'encre la plus forte ».

### 6.7 Sections lues

Le champ `lecons` de `Carnet` existe déjà, il est validé, fusionné et synchronisé, mais aucune page ne s'en sert. L'utiliser tel quel.

- Clé : `` `ch${n}#${ancre du h2}` ``. Valeur : `{ lu: true, t: Date.now() }`.
- Dans `suivre()` (le suivi de la section en cours) : quand la section en cours passe de `i` à `i + 1`, que `i` est une section du cours et qu'on y est resté au moins 20 secondes, marquer `i` comme lue. Le délai évite de tout marquer quand on fait défiler la page d'un trait ou qu'on saute par le plan.
- La dernière section du cours est marquée quand « L’essentiel » devient la section en cours.
- N'écrire (`modifier(...)`) que si la section n'est pas déjà lue : chaque écriture déclenche une synchronisation.
- Au chargement et à chaque événement `carnet` : poser `data-lu` sur les liens du plan concernés.

## 7. Ordre de travail

1. **Mesures de départ** (section 8), sur le site actuel.
2. **Socle** : dépendances, variables, `global.css`, `Page.astro`, favicon. À ce stade, tout ce qui utilisait une variable supprimée s'affiche mal : c'est attendu.
3. **Chapitre** : `Bloc.astro`, `[slug].astro` (styles seulement), numéros de section.
4. **Entraînement** : `Exercices.astro`, `Quiz.astro`, `Python.astro`.
5. **Pages** : `index.astro` (échelle), `revisions.astro`, `calcul-mental.astro`, `progression.astro`.
6. **Outils** : les 22 composants, dans l'ordre des chapitres, avec les sept textes à réécrire.
7. **Ajouts** : `fiche.ts` et la fiche, mode rappel, sections lues, « Aujourd’hui », raccourcis, impression.
8. **Nettoyage et contrôles** : section 8.

Faire un commit par étape. Les étapes 2 à 6 ne changent aucun comportement ; l'étape 7 en ajoute.

## 8. Contrôles

### Mesures de départ

Sur le site actuel, avant toute modification, à 1440 px de large, compter par chapitre les formules centrées plus larges que leur conteneur :

```js
[...document.querySelectorAll('.katex-display')].filter((e) => e.scrollWidth > e.clientWidth + 1).length
```

Ce nombre ne doit augmenter dans aucun chapitre après la refonte. Faire la même mesure à 375 px.

### Automatiques

```bash
npm run check
```

```bash
npm run build
```

```bash
.venv/bin/python verification/verifier.py
```

Le vérificateur doit donner le même résultat qu'avant (1 356 contrôles, aucune erreur) : le contenu n'a pas changé.

Ces deux recherches ne doivent rien renvoyer :

```bash
grep -rnE "var\(--(achat|vente|marque|page|feuille)|font-stretch|prefers-color-scheme|STIX|Archivo" src
```

```bash
grep -rnE "#[0-9a-fA-F]{3,6}\b|rgba?\(" src --include="*.astro" --include="*.ts" | grep -vE 'fill="#fff"|theme-color'
```

Celle-ci ne doit renvoyer que des énoncés d'exercices (boules, cartes, dés), aucun texte d'interface :

```bash
grep -rniE "rouge|bleu|jaune|couleur du texte" src/components src/pages src/layouts
```

### À l'écran

À 1440 × 900 et à 375 × 812, sur l'accueil, les chapitres 1, 8, 10, 15 et 19, les révisions, le calcul mental et la progression :

- aucun défilement horizontal : `document.documentElement.scrollWidth === innerWidth` ;
- fond de page `rgb(0, 0, 0)` ; aucune teinte nulle part ;
- les trois états d'un exercice se distinguent sur une capture en niveaux de gris ;
- un quiz corrigé se comprend sans la forme : les mentions « Bonne réponse » et « Ta réponse » sont là ;
- chaque outil : ses séries se distinguent, sa légende ne nomme aucune couleur ;
- la navigation au clavier montre toujours le focus, y compris sur les boutons blancs ;
- la colonne de gauche, la colonne de lecture et la colonne de droite sont centrées : marges gauche et droite égales au pixel près.

### Comportement

- Lire une section plus de 20 secondes puis passer à la suivante : sa pastille se remplit, et `lire().lecons` contient la clé.
- Sur l'accueil, la ligne « Lecture » pointe vers la section suivante.
- « Me tester » : les énoncés se cachent, « Afficher l’énoncé » en révèle un seul, « Tout afficher » rétablit tout.
- Révisions : `Espace`, `1` et `2` fonctionnent, et une carte n'est jamais notée deux fois.
- Synchronisation : la connexion, l'export, l'import et « Tout effacer » fonctionnent comme avant. `carnet.ts` et `synchro.ts` n'ont pas changé (`git diff --stat` le montre).
- Aperçu avant impression d'un chapitre : texte noir sur blanc, sans navigation ni outils.

## 9. Ce que ce plan ne fait pas

- Pas de thème clair à l'écran, pas de bouton de thème.
- Pas d'auto-évaluation enregistrée en mode rappel (« je le savais » ou non) : il faudrait un nouveau champ synchronisé.
- Pas de recherche dans le cours.
- Les formules trop larges au format téléphone dans les chapitres 0 à 4 restent telles quelles.
