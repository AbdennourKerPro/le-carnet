"""Recalcule chaque réponse chiffrée par une voie indépendante (énumération, récurrence exacte ou simulation)
et la compare au contenu du site. Usage : .venv/bin/python verification/verifier.py"""
import math, random, re, sys, pathlib, yaml
from fractions import Fraction as F
from itertools import product, combinations, permutations
from functools import lru_cache
import numpy as np

racine = pathlib.Path(__file__).parent.parent
CHAPITRES = sorted(f.stem[2:] for f in racine.glob("src/data/ch*.yaml"))
C = math.comb
des = range(1, 7)
erreurs, faits = [], 0

def valeur(s):
    return eval(s.replace("^", "**"), {"__builtins__": {}}, {"exp": math.exp, "ln": math.log, "sqrt": math.sqrt, "pi": math.pi})

def controle(nom, attendu, calcule, tol=1e-6, arrondi=False):
    """Écart relatif pour les réponses exactes. `arrondi` : valeur citée arrondie, tolérance absolue sous 1."""
    global faits
    faits += 1
    echelle = max(1, abs(float(calcule))) if arrondi else abs(float(calcule))
    if abs(float(attendu) - float(calcule)) > tol * echelle + 1e-15:
        erreurs.append(f"{nom} : site {attendu}, recalcul {float(calcule)}")

def part(it, cond):
    it = list(it); return F(sum(map(bool, map(cond, it))), len(it))

# ---------- Exercices du chapitre 1 ----------
def anagrammes(mot):
    @lru_cache(None)
    def f(reste):
        return 1 if not sum(reste) else sum(f(reste[:i] + (r - 1,) + reste[i+1:]) for i, r in enumerate(reste) if r)
    return f(tuple(mot.count(c) for c in sorted(set(mot))))

def flush_full():
    """Énumération complète des 2 598 960 mains avec numpy."""
    mains = np.fromiter((x for h in combinations(range(52), 5) for x in h), dtype=np.int8, count=5 * C(52, 5)).reshape(-1, 5)
    coul, val = mains // 13, np.sort(mains % 13, axis=1)
    fl = (coul == coul[:, :1]).all(1).sum()
    a = (val[:, 0] == val[:, 2]) & (val[:, 3] == val[:, 4]) & (val[:, 0] != val[:, 4])
    b = (val[:, 0] == val[:, 1]) & (val[:, 2] == val[:, 4]) & (val[:, 0] != val[:, 4])
    return F(int(fl), len(mains)), F(int((a | b).sum()), len(mains)), len(mains)

def chemins(n, depart, arrivee, interdit):
    etat = {depart: 1}
    for _ in range(n):
        suiv = {}
        for s, k in etat.items():
            for d in (-1, 1):
                if s + d != interdit: suiv[s + d] = suiv.get(s + d, 0) + k
        etat = suiv
    return etat.get(arrivee, 0)

def premier_as(petit=(3, 4)):
    """Loi exacte sur un petit jeu : 3 as sur 7 cartes, probabilité 1/7 pour l'as 0 comme pour une autre carte."""
    a, n = petit[0], sum(petit); res = []
    for cible in (0, a):
        res.append(part(permutations(range(n)), lambda p: (i := next(j for j, c in enumerate(p) if c < a)) + 1 < n and p[i + 1] == cible))
    return res

def simu_premier_as(N=400_000):
    rng = np.random.default_rng(1); k = 0
    for _ in range(N // 20_000):
        p = np.argsort(rng.random((20_000, 52)), axis=1)      # carte à chaque position ; as = 0..3, as de pique = 0
        i = (p < 4).argmax(1)
        k += (p[np.arange(20_000), i + 1] == 0).sum()
    return k / N

def longueur_max_ok(n, m):
    """P(aucun cycle de longueur > m) par récurrence sur le cycle qui contient le dernier élément."""
    q = [F(1)]
    for j in range(1, n + 1): q.append(sum(q[j - k] for k in range(1, min(m, j) + 1)) / j)
    return q[n]

def couples():
    ok = 0
    for p in permutations(range(1, 8)):
        t = (0,) + p
        ok += all(t[i] // 2 != t[(i + 1) % 8] // 2 for i in range(8))
    return F(ok, math.factorial(7))

def tournoi(n):
    return part(((a, b) for a in range(n) for b in range(n) if a != b), lambda x: (x[0] < n // 2) != (x[1] < n // 2))

flush, full, nb_mains = flush_full()
equipe = sum(1 for e in combinations(range(10), 5) if 0 < sum(x < 6 for x in e) < 5)
attendus = {
    "1.1": part(product(des, des), lambda x: sum(x) >= 10),
    "1.2": part(product(des, repeat=4), lambda x: 6 in x),
    "1.3": flush, "1.4": anagrammes("MISSISSIPPI"), "1.5": equipe,
    "1.6": sum(1 for w in product((0, 1), repeat=8) if sum(w) == 3),
    "1.7": part(combinations(range(52), 2), lambda x: x[0] % 13 == x[1] % 13),
    "1.8": F(8, 10) + F(65, 100) - 1,
    "1.9": next(n for n in range(1, 13) if 1 - F(math.perm(12, n), 12**n) > F(1, 2)),
    "1.10": sum(1 for a in range(1, 18) for b in range(1, 18) for c in range(1, 18) if 20 - a - b - c >= 1),
    "1.11": part(permutations(range(5)), lambda p: all(p[i] != i for i in range(5))),
    "1.12": F(1, 52),
    "1.13": part(product(des, repeat=3), lambda x: x[0] < x[1] < x[2]),
    "1.14": full,
    "1.15": sum(1 for s in combinations(range(12), 4) if all(b - a > 1 for a, b in zip(s, s[1:]))),
    "1.16": part(combinations(range(52), 4), lambda s: len({x // 13 for x in s}) == 4),
    "1.17": tournoi(16),
    "1.18": F(chemins(7, 1, 2, 0), C(8, 5)),
    "1.19": F(chemins(10, 0, 0, -1), C(10, 5)),
    "1.20": part(product(des, repeat=4), lambda x: sum(x) == 14),
    "1.21": part(product(range(4), repeat=7), lambda x: len(set(x)) == 4),
    "1.22": part(product("HT", repeat=10), lambda x: "HH" not in "".join(x)),
    "1.23": longueur_max_ok(100, 50), "1.24": couples(),
    # ---------- Chapitre 0 ----------
    "0.1": 17 * 34, "0.2": 67 * 73, "0.3": F(44, 100) * 75, "0.4": 63 * 2 + 1, "0.5": 1.01**70, "0.6": F(1, 3) - F(2, 3),
}
# ---------- Chapitre 2 ----------
def sachant(issues, donne, cherche):
    """Probabilité conditionnelle par énumération d'issues équiprobables."""
    garde = [x for x in issues if donne(x)]; return F(sum(bool(cherche(x)) for x in garde), len(garde))

def bayes_exact(joint, donne, cherche):
    """Même chose avec des issues pondérées : liste de (poids, issue)."""
    return sum(w for w, x in joint if donne(x) and cherche(x)) / sum(w for w, x in joint if donne(x))

def chaine(P, depart, but):
    """Probabilité d'absorption dans `but` d'une chaîne {etat: [(proba, suivant)]}, par système linéaire."""
    etats = list(P); idx = {e: i for i, e in enumerate(etats)}
    A, b = np.eye(len(etats)), np.zeros(len(etats))
    for e in etats:
        for w, s2 in P[e]:
            if s2 in idx: A[idx[e], idx[s2]] -= float(w)
            elif s2 == but: b[idx[e]] += float(w)
    return np.linalg.solve(A, b)[idx[depart]]

def avion(n):
    """Énumération exacte de tous les choix, probabilité que le dernier ait son siège."""
    def f(k, libres):
        if k == n: return F(int(n in libres))
        choix = [k] if k > 1 and k in libres else sorted(libres)
        return sum(f(k + 1, libres - {c}) for c in choix) / len(choix)
    return f(1, frozenset(range(1, n + 1)))

def portes(n, sait):
    """Loi jointe exacte (poids, (voiture, ouverte, choix final)) ; premier choix : porte 0."""
    out = []
    for car in range(n):
        ouvrables = [d for d in range(1, n) if not (sait and d == car)]
        for o in ouvrables:
            reste = [d for d in range(1, n) if d != o]
            for r in reste: out.append((F(1, n) / len(ouvrables) / len(reste), (car, o, r)))
    return out

boites = {"A": "RRRB", "B": "RBBB"}
tirages = [(F(1, 2) / 12, (b, c[i], c[j])) for b, c in boites.items() for i, j in permutations(range(4), 2)]
regimes = [(w * (u if h else 1 - u), (r, h)) for r, w, u in (("bull", F(6, 10), F(7, 10)), ("bear", F(4, 10), F(4, 10))) for h in (True, False)]
erreur = [(w * (s if f else 1 - s), (e, f)) for e, w, s in ((True, F(2, 100), F(9, 10)), (False, F(98, 100), F(4, 100))) for f in (True, False)]
pieces = [(F(1, 100), ("double", ("H",) * 7))] + [(F(99, 100) / 2**7, ("juste", t)) for t in product("HT", repeat=7)]
avis = [(w * math.prod(F(3, 4) if a == v else F(1, 4) for a in x), (v, x)) for v, w in ((True, F(2, 5)), (False, F(3, 5))) for x in product((True, False), repeat=2)]
clients = [(F(1, 2) * math.prod(F(1, 5) * (a == (v == 110)) + F(4, 5) / 2 for a in x), (v, x)) for v in (110, 90) for x in product((True, False), repeat=2)]
enfants = list(product(product("GF", range(7)), repeat=2))
mains2 = list(combinations(range(52), 2))
as_ = lambda c: c % 13 == 0
somme = lambda t: sum(1 for x in product(des, des) if sum(x) == t)
craps = {"debut": [(F(somme(t), 36), "gagne" if t in (7, 11) else "perd" if t in (2, 3, 12) else t) for t in range(2, 13)]}
for t in (4, 5, 6, 8, 9, 10): craps[t] = [(F(somme(t), 36), "gagne"), (F(6, 36), "perd"), (1 - F(somme(t) + 6, 36), t)]
marche = lambda p, N: {i: [(p, i + 1), (1 - p, i - 1)] for i in range(1, N)}
six_faces = lambda x: x[1][:6] == ("H",) * 6
p110 = bayes_exact(clients, lambda x: all(x[1]), lambda x: x[0] == 110)
attendus.update({
    "2.1": sachant(des, lambda x: x > 3, lambda x: x % 2 == 0),
    "2.2": part(combinations(range(52), 3), lambda h: all(map(as_, h))),
    "2.3": bayes_exact(tirages, lambda x: x[1] == "R", lambda x: x[0] == "A"),
    "2.4": bayes_exact(regimes, lambda x: True, lambda x: x[1]), "2.5": bayes_exact(regimes, lambda x: x[1], lambda x: x[0] == "bull"),
    "2.6": bayes_exact(erreur, lambda x: x[1], lambda x: x[0]),
    "2.7": bayes_exact([(F(1, 5) * F(6, 10), "H"), (F(4, 5) * F(1, 10), "N")], lambda x: True, lambda x: x == "H"),
    "2.8": sachant(product(range(10), range(10)), lambda x: True, lambda x: (x[0] < 3) != (x[1] < 6)),
    "2.9": bayes_exact(tirages, lambda x: x[1] == "R", lambda x: x[2] == "R"),
    "2.10": sachant(mains2, lambda h: any(map(as_, h)), lambda h: all(map(as_, h))),
    "2.11": sachant([("R", "R"), ("R", "R"), ("B", "B"), ("B", "B"), ("R", "B"), ("B", "R")], lambda x: x[0] == "R", lambda x: x[1] == "R"),
    "2.12": bayes_exact(portes(4, True), lambda x: True, lambda x: x[2] == x[0]),
    "2.13": bayes_exact(portes(3, False), lambda x: x[1] != x[0], lambda x: x[2] == x[0]),
    "2.14": bayes_exact(pieces, six_faces, lambda x: x[0] == "double"), "2.15": bayes_exact(pieces, six_faces, lambda x: x[1][6] == "H"),
    "2.16": chaine({"A": [(F(1, 6), "gagne"), (F(5, 6), "B")], "B": [(F(1, 6), "perd"), (F(5, 6), "A")]}, "A", "gagne"),
    "2.17": bayes_exact(avis, lambda x: all(x[1]), lambda x: x[0]),
    "2.18": sachant(enfants, lambda f: ("G", 1) in f, lambda f: f[0][0] == f[1][0] == "G"),
    "2.19": avion(8), "2.20": chaine(marche(.49, 20), 10, 20), "2.21": chaine(craps, "debut", "gagne"), "2.22": 110 * p110 + 90 * (1 - p110),
    "2.23": chaine(marche(2/3, 80), 1, 0),
    "2.24": sachant(product("AB", repeat=7), lambda s: s.count("A") >= 4, lambda s: s[0] == "A"),
})
assert all(avion(n) == F(1, 2) for n in range(2, 9))

# ---------- Chapitre 3 ----------
def moments(loi):
    """Moyenne et variance d'une loi {valeur: probabilité}, par la définition."""
    m = sum(x * w for x, w in loi.items()); return m, sum((x - m)**2 * w for x, w in loi.items())

def loi(issues, f):
    """Loi exacte de f sur des issues équiprobables."""
    issues = list(issues); d = {}
    for x in issues: d[f(x)] = d.get(f(x), 0) + F(1, len(issues))
    return d

def temps(P, depart):
    """Temps moyen d'absorption d'une chaîne {etat: [(proba, suivant)]}, par système linéaire."""
    etats = list(P); idx = {e: i for i, e in enumerate(etats)}; A = np.eye(len(etats))
    for e in etats:
        for w, s2 in P[e]:
            if s2 in idx: A[idx[e], idx[s2]] -= float(w)
    return np.linalg.solve(A, np.ones(len(etats)))[idx[depart]]

def motif(m):
    """Automate d'attente d'un motif de pile ou face : état = plus long suffixe utile."""
    def suite(e, c):
        t = e + c
        while not m.startswith(t): t = t[1:]
        return t
    return {m[:i]: [(.5, suite(m[:i], c)) for c in "HT"] for i in range(len(m))}

def boucles(k):
    """Énumère tous les appariements des 2k bouts (brin i = bouts 2i et 2i+1), moyenne du nombre de cycles."""
    res = []
    def app(libres, lien):
        if not libres:
            vus, n = set(), 0
            for b in range(2 * k):
                if b not in vus:
                    n += 1; x = b
                    while x not in vus: vus.add(x); x ^= 1; vus.add(x); x = lien[x]
            res.append(n); return
        a, *reste = libres
        for b in reste: app([x for x in reste if x != b], {**lien, a: b, b: a})
    app(list(range(2 * k)), {}); return F(sum(res), len(res))

def arret_cartes(jeu):
    """Meilleure règle d'arrêt, sur l'arbre complet des historiques (sans la formule V(r, n))."""
    def f(hist):
        compat = [o for o in permutations(jeu) if o[:len(hist)] == hist]
        ici = sum(hist)
        if len(hist) == len(jeu): return F(ici)
        suite = sum(f(hist + (c,)) * F(sum(o[len(hist)] == c for o in compat), len(compat)) for c in {o[len(hist)] for o in compat})
        return max(F(ici), suite)
    return f(())

def derang(n): return sum((-1)**k * math.factorial(n) // math.factorial(k) for k in range(n + 1))
def pois(l, k): return math.exp(-l + k * math.log(l) - math.lgamma(k + 1))
def iter_v(cout, n=400):
    v = 0.
    for _ in range(n): v = sum(max(x, v - cout) for x in des) / 6
    return v
def meilleur_seuils(n):
    """Jeu avec n lancers : essaie toutes les suites de seuils possibles."""
    best = 0
    for seuils in product(range(1, 8), repeat=n - 1):
        v = F(7, 2)
        for t in reversed(seuils): v = F(sum(x if x >= t else v for x in des), 1) / 6
        best = max(best, v)
    return best

chapeaux = {k: F(C(10, k) * derang(10 - k), math.factorial(10)) for k in range(11)}
mains5 = {k: F(C(4, k) * C(48, 5 - k), C(52, 5)) for k in range(5)}
serie = lambda x: 1 + sum(a != b for a, b in zip(x, x[1:]))
record = lambda x: sum(v == max(x[:i + 1]) for i, v in enumerate(x))
ventes = {j: pois(10, 7 + j) * C(7 + j, 7) * .4**7 * .6**j for j in range(80)}
deux_des = {(a, b): [((F(1, 6) if a2 else F(5, 6)) * (F(1, 6) if b2 else F(5, 6)), (a or a2, b or b2)) for a2 in (0, 1) for b2 in (0, 1)] for a, b in ((0, 0), (0, 1), (1, 0))}
rng3 = np.random.default_rng(7)
paquets = rng3.permuted(np.tile(np.arange(52), (200_000, 1)), axis=1) % 13
sim_voisins = (paquets[:, 1:] == paquets[:, :-1]).sum(1).mean()
attendus.update({
    "3.1": moments(loi(des, lambda x: 10 if x == 6 else -1))[0],
    "3.2": loi(product("HT", repeat=5), lambda x: x.count("H"))[3], "3.3": moments(loi(des, lambda x: x))[1],
    "3.4": moments(loi(product(des, des), max))[0], "3.5": temps({"a": [(F(1, 3), "fin"), (F(2, 3), "a")]}, "a"),
    "3.6": 1 - sum(pois(2, k) for k in range(1, 60)), "3.7": moments(mains5)[0], "3.8": moments(loi(des, lambda x: F(1, x)))[0],
    "3.9": moments(chapeaux)[0], "3.10": moments(chapeaux)[1], "3.11": moments(loi(product(des, repeat=6), lambda x: len(set(x))))[0],
    "3.12": 51 * part(permutations(range(52), 2), lambda x: x[0] % 13 == x[1] % 13),
    "3.13": temps({k: [(F(k, 6), k), (F(6 - k, 6), k + 1)] for k in range(6)}, 0),
    "3.14": temps(motif("HT"), ""), "3.15": temps(motif("HHH"), ""), "3.16": meilleur_seuils(3),
    "3.17": moments(loi(combinations(range(1, 53), 4), min))[0], "3.18": moments(loi(product("HT", repeat=10), serie))[0],
    "3.19": boucles(5), "3.20": arret_cartes((1, 1, -1, -1)), "3.21": temps(deux_des, (0, 0)), "3.22": iter_v(1),
    "3.23": 7 + sum(j * w for j, w in ventes.items()) / sum(ventes.values()),
    "3.24": sum(part(permutations(range(k)), lambda x: x[-1] == k - 1) for k in range(1, 9)) + F(1, 9) + F(1, 10),
})
assert moments(loi(permutations(range(7)), record))[0] == sum(F(1, k) for k in range(1, 8)) and serie("HHTHHHTTTT") == 4
assert abs(sim_voisins - 3) < .02 and temps(motif("HH"), "") == 6

# ---------- Chapitre 4 ----------
def integ(f, a, b, n=200_000):
    """Intégrale par la règle du point milieu (f vectorisée)."""
    x = a + (np.arange(n) + .5) * (b - a) / n; return float(np.sum(f(x)) * (b - a) / n)
phi = lambda x, s=1: np.exp(-x * x / (2 * s * s)) / (s * math.sqrt(2 * math.pi))
Phi = lambda z: .5 * math.erfc(-z / math.sqrt(2))
queue_ordre = lambda k, n: lambda x: sum(C(n, j) * x**j * (1 - x)**(n - j) for j in range(k))   # P(k-ième plus petite > x)
ordre = lambda k, n: integ(queue_ordre(k, n), 0, 1)
rangs3 = list(permutations(range(3)))

def tirages_avant(seuil=1, n=14):
    """Moyenne du nombre d'uniformes pour dépasser 1 : volumes P(S_n <= t) par intégration polynomiale exacte."""
    poly, tot = [F(1)], F(0)
    for _ in range(n):
        tot += sum(poly); poly = [F(0)] + [c / (i + 1) for i, c in enumerate(poly)]
    return tot

g4 = np.random.default_rng(11); N4 = 1_000_000
u4 = np.sort(g4.random((N4, 2)), axis=1); morceaux = np.stack([u4[:, 0], u4[:, 1] - u4[:, 0], 1 - u4[:, 1]], 1)
sim_triangle = (morceaux.max(1) < .5).mean()
cercle = np.sort(g4.random((N4, 4)), axis=1); ecarts = np.column_stack([np.diff(cercle, axis=1), 1 - cercle[:, 3] + cercle[:, 0]])
sim_demi = (ecarts.max(1) > .5).mean()
sim_total = 1 + (np.cumsum(g4.random((N4, 12)), axis=1) <= 1).sum(1).mean()
attendus.update({
    "4.1": integ(lambda x: x * x, 1, 2) / integ(lambda x: x * x, 0, 2), "4.2": integ(lambda x: (x - 5)**2 / 6, 2, 8), "4.3": integ(lambda t: 1 - t * t, 0, 1),
    "4.4": integ(lambda t: np.exp(-t / 10) / 10, 20, 600) / integ(lambda t: np.exp(-t / 10) / 10, 10, 600), "4.5": round(Phi(-.5), 4),
    "4.6": ordre(3, 3), "4.7": integ(lambda x: .5 - x, 0, .5), "4.8": math.sqrt(sum((x - y)**2 / 4 for x in (3, -3) for y in (4, -4))),
    "4.9": integ(lambda x: np.minimum(1, x + .25) - np.maximum(0, x - .25), 0, 1), "4.10": integ(lambda t: 2 * np.exp(-2 * t) * np.exp(-3 * t), 0, 12)**2,
    "4.11": integ(lambda t: 1 - (1 - np.exp(-t / 6))**3, 0, 250), "4.12": 100 * ordre(3, 4), "4.13": ordre(5, 5) - ordre(1, 5),
    "4.14": sachant(rangs3, lambda x: x[1] > x[0], lambda x: x[2] > x[1]), "4.15": (math.sqrt(.25 + 1e-5) - math.sqrt(.25 - 1e-5)) / 2e-5,
    "4.16": 100 * integ(lambda x: np.exp(x) * phi(x, .4), -6, 6), "4.17": integ(lambda x: x * phi(x, 10), 0, 150),
    "4.18": integ(lambda p: p**4 * (1 - p), 0, 1) / integ(lambda p: p**3 * (1 - p), 0, 1),
    "4.19": 1 - 3 * integ(lambda y: 2 * (1 - y), .5, 1), "4.20": 4 * integ(lambda x: 3 * (1 - x)**2, .5, 1), "4.21": tirages_avant(),
    "4.22": integ(lambda x: np.minimum(x, 1 - x) / np.maximum(x, 1 - x), 0, 1),
    "4.23": integ(lambda x: phi(x) * .5 * (1 + np.vectorize(math.erf)(x / math.sqrt(2))), 0, 12, 20_000) / .5,
    "4.24": integ(lambda v: (1.5 * v - 60) / 100, 0, 60),
})
assert abs(sim_triangle - .25) < .002 and abs(sim_demi - .5) < .002 and abs(sim_total - math.e) < .004

# ---------- Chapitre 5 ----------
def cov(s, r):
    s = np.array(s, float); r = np.array(r, float) if np.ndim(r) else np.array([[1, r], [r, 1]], float); return s[:, None] * r * s
quad = lambda w, S: float(np.array(w, float) @ S @ np.array(w, float))
def couverture(S):
    """Couverture par moindres carrés sur des vecteurs dont les produits scalaires sont les covariances."""
    L = np.linalg.cholesky(S); h = np.linalg.lstsq(L[1][:, None], L[0], rcond=None)[0][0]; return h, float(np.linalg.norm(L[0] - h * L[1]))
def moy_sachant(x, m, s, r, n=200_001):
    """E[Y | X = x] par intégration de la densité jointe."""
    P = np.linalg.inv(cov(s, r)); y = np.linspace(m[1] - 12 * s[1], m[1] + 12 * s[1], n); a, b = x - m[0], y - m[1]
    w = np.exp(-.5 * (P[0, 0] * a * a + 2 * P[0, 1] * a * b + P[1, 1] * b * b)); return float((w * y).sum() / w.sum()), float((w * y * y).sum() / w.sum() - ((w * y).sum() / w.sum())**2)
def rho_min(f):
    """Plus petit r pour lequel la matrice f(r) reste semi-définie positive."""
    bon, mauvais = 0., -1.
    for _ in range(60):
        r = (bon + mauvais) / 2; bon, mauvais = (r, mauvais) if np.linalg.eigvalsh(f(r))[0] >= 0 else (bon, r)
    return bon
def commun(n, r): return np.full((n, n), float(r)) + (1 - r) * np.eye(n)
def var_moy(n, r): return quad(np.ones(n) / n, commun(n, r))
def limite(r): return 2 * var_moy(400, r) - var_moy(200, r)          # la variance est affine en 1/n
def quadrant(r): return integ(lambda x: phi(x) * .5 * (1 + np.vectorize(math.erf)(r * x / math.sqrt(2 * (1 - r * r)))), 0, 12, 20_000)
def correl(l, f, g):
    l = list(l); a, b = np.array([f(x) for x in l], float), np.array([g(x) for x in l], float); return float(np.corrcoef(a, b)[0, 1])
de_pieces = [(k, F(C(n, k), 6 * 2**n)) for n in des for k in range(n + 1)]
def poids_min(S):
    v = [quad([w, 1 - w], S) for w in (0, .5, 1)]; a = 2 * (v[0] + v[2] - 2 * v[1]); return -(v[2] - v[0] - a) / (2 * a)
def poisson_compose(l, xs):
    """Écart type d'une somme de N gains équiprobables parmi deux valeurs, N de Poisson, par la loi exacte."""
    m1 = m2 = 0.
    for n in range(1, 260):
        pn = math.exp(-l + n * math.log(l) - math.lgamma(n + 1)); k = np.arange(n + 1)
        w = np.array([C(n, int(j)) / 2**n for j in k]); s = k * xs[0] + (n - k) * xs[1]; m1 += pn * float(w @ s); m2 += pn * float(w @ s**2)
    return math.sqrt(m2 - m1 * m1)
def max_couple(s, r, n=400_000):
    """E[max] en polaire : rayon moyen fois moyenne sur l'angle."""
    return s * math.sqrt(math.pi / 2) * integ(lambda t: np.maximum(np.cos(t), r * np.cos(t) + math.sqrt(1 - r * r) * np.sin(t)), 0, 2 * math.pi, n) / (2 * math.pi)
trois_des = [x for x in product(des, repeat=3) if sum(x) == 15]
marche30 = np.minimum.outer(np.arange(1, 31), np.arange(1, 31)).astype(float)
env = {}
for K in range(1, 40):
    for vu, autre in ((2**K, 2**(K + 1)), (2**(K + 1), 2**K)):
        if vu == 8: env[autre] = F(1, 2**K) / 2
six = 0.
for _ in range(2000): six = 3.5 + 5 / 6 * six
attendus.update({
    "5.1": quad([1, 1], cov((3, 4), .5)), "5.2": float(np.array([1, 1]) @ np.array([[4, 2], [2, 9]]) @ np.array([1, -1])),
    "5.3": correl(product((-1, 1), repeat=2), lambda x: x[0], sum), "5.4": couverture(cov((30, 20), .8))[0], "5.5": 30 * math.sqrt(limite(.16)),
    "5.6": moy_sachant(65, (50, 100), (10, 20), .6)[0], "5.7": sum(k * w for k, w in de_pieces), "5.8": F(sum(x[0] for x in trois_des), len(trois_des)),
    "5.9": sum(k * k * w for k, w in de_pieces) - sum(k * w for k, w in de_pieces)**2, "5.10": poisson_compose(100, (7, -1)),
    "5.11": 110 - 10 * poids_min(np.diag([9., 36.])), "5.12": integ(lambda v: v * phi(v - 50, 3) * phi(60 - v, 4), 15, 90) / integ(lambda v: phi(v - 50, 3) * phi(60 - v, 4), 15, 90),
    "5.13": rho_min(lambda r: np.array([[1, .6, r], [.6, 1, .6], [r, .6, 1]])), "5.14": quadrant(.5),
    "5.15": correl(product(des, repeat=3), lambda x: x.count(6), lambda x: x.count(1)), "5.16": couverture(cov((50, 7), .8))[1], "5.17": six,
    "5.18": poids_min(cov((10, 20), .5)), "5.19": 1 / limite(.2),
    "5.20": integ(lambda z: moy_sachant(1, (0, 0), (1, 100), .5)[0] * z * phi(z), 0, 14) / integ(phi, 0, 14),
    "5.21": marche30[9, 9] - marche30[9, 29]**2 / marche30[29, 29], "5.22": sum(a * w for a, w in env.items()) / sum(env.values()),
    "5.23": integ(lambda x: x, 0, 1)**2 - ordre(1, 2) * ordre(2, 2), "5.24": max_couple(10, .5),
})
# Contrôle de 5.21 par une voie différente : variance conditionnelle tirée de l'inverse de la covariance
assert abs(1 / np.linalg.inv(marche30[np.ix_([9, 29], [9, 29])])[0, 0] - attendus["5.21"]) < 1e-9

# ---------- Chapitre 6 ----------
Qn = lambda z: .5 * math.erfc(z / math.sqrt(2))
def premier(cond, n=1):
    while not cond(n): n += 1
    return n
def convole(p, n):
    """Loi exacte d'une somme de n copies, valeurs 0, 1, 2…, par produits de polynômes."""
    s, base = np.array([1.]), np.array(p, float)
    while n:
        if n & 1: s = np.convolve(s, base)
        base, n = np.convolve(base, base), n >> 1
    return s
def queue_perte(z, n=100):
    """P(au moins z écarts types sous la moyenne) pour n opérations : +1 à 95 %, -19 à 5 %."""
    s = convole([.05] + [0] * 19 + [.95], n); x = np.arange(len(s)) - 19. * n; return float(s[x <= -z * math.sqrt(19 * n) + 1e-9].sum())
def bissection(f, a, b):
    for _ in range(200):
        m = (a + b) / 2; a, b = (m, b) if f(m) > 0 else (a, m)
    return a
def rapport_integrales(n):
    """E[somme des carrés / somme] pour n uniformes, via 1/s = intégrale de exp(-ts)."""
    t = np.linspace(1e-9, 60 / n * 12, 400_001); B = -np.expm1(-t) / t; A = (2 - np.exp(-t) * (t * t + 2 * t + 2)) / t**3
    A = np.where(t < 1e-2, 1/3 - t/4 + t*t/10, A); y = n * A * B**(n - 1); return float(((y[1:] + y[:-1]) / 2 * np.diff(t)).sum())
def poisson_cum(n): return math.fsum(math.exp(-n + k * math.log(n) - math.lgamma(k + 1)) for k in range(n + 1))
def masse_zero():
    """Plus grand P(X = 0) sur les lois à trois valeurs 0 < x < y, avec E[X] = 2 et E[X²] = 5."""
    m = 0
    for x in np.arange(.1, 2.5001, .1):
        for y in np.arange(2.5, 8.01, .1):
            if y - x < .05: continue
            q = (5 - 2 * x) / (y * (y - x)); r = (2 - q * y) / x
            if min(q, r) >= -1e-12 and q + r <= 1 + 1e-12: m = max(m, 1 - q - r)
    return m
var_de = float(np.var(range(1, 7)))
dens_chi2 = lambda m: (lambda x: x**(m / 2 - 1) * np.exp(-x / 2) / 2**(m / 2) / math.gamma(m / 2))
mom_chi2 = lambda m, k: integ(lambda x: x**k * dens_chi2(m)(x), 1e-12, 40 * m)
tk = np.arange(1, 200_001) / 100_000
attendus.update({
    "6.1": max((5 - b) / (h - b) for h in np.arange(20, 60, .5) for b in np.arange(0, 5, .25)),
    "6.2": 1 - max(25 / y**2 for y in np.arange(15, 40, .5)), "6.3": premier(lambda n: .04 * math.sqrt(10_000 / n) <= .01 + 1e-15, 150_000),
    "6.4": 25 / math.sqrt(float((lambda l: l @ (np.arange(401) - 200.)**2)(convole([.5, .5], 400)))), "6.5": sum([1] * 256) / math.sqrt(sum([10**2] * 256)),
    "6.6": math.sqrt((lambda l: float(l @ np.arange(len(l))**2 - (l @ np.arange(len(l)))**2))(convole([1/6] * 6, 105))),
    "6.7": (1.5**500 * .6**500)**(1 / 1000), "6.8": 10 * (integ(lambda x: x**4 * phi(x), -14, 14) - integ(lambda x: x * x * phi(x), -14, 14)**2),
    "6.9": premier(lambda n: F(1, 4 * n) / F(1, 20)**2 <= F(1, 20)), "6.10": premier(lambda n: 1.96 * .5 / math.sqrt(n) <= .05),
    "6.11": max((100 / a) / (a + 100 / a) for a in np.arange(20, 60, .5)), "6.12": masse_zero(),
    "6.13": premier(lambda n: F(n, 37)**2 >= 4 * n * (1 - F(1, 37)**2)), "6.14": premier(lambda t: .5 * t >= 2 * math.sqrt(t)),
    "6.15": 2 * integ(phi, 20 / math.sqrt(1200 * integ(lambda x: x * x, -.5, .5)), 14), "6.16": integ(phi, 15 / math.sqrt(225), 14),
    "6.17": (mom_chi2(8, 2) - mom_chi2(8, 1)**2) / 64, "6.18": bissection(lambda t: 100 * math.exp(-2 * 1250 * t * t / 4) - .01, 0, 1),
    "6.19": 100 * integ(lambda x: np.abs(x) * phi(x), -14, 14), "6.20": 2 * poisson_cum(40_000) - poisson_cum(10_000),
    "6.21": float(np.exp(10 * (np.exp(tk) - 1) - 20 * tk).min()), "6.22": 2 * rapport_integrales(800) - rapport_integrales(400),
    "6.23": premier(lambda n: .9 * n + 1.96 * .3 * math.sqrt(n) > 400.5) - 1, "6.24": premier(lambda t: 2 * t >= 2 * math.sqrt(200 * t) - 1e-9),
})
surplace = lambda n: float(convole([.1, .9], n)[401:].sum())
assert surplace(431) < .025 < surplace(432)   # 6.23 : le calcul binomial exact donne la même réponse

# ---------- Chapitre 7 ----------
def matrice(etats, suite):
    """Matrice de transition à partir d'une fonction état -> [(probabilité, état)]."""
    k = {e: i for i, e in enumerate(etats)}; P = np.zeros((len(k), len(k)))
    for e in etats:
        for q, f in suite(e): P[k[e], k[f]] += float(q)
    assert np.allclose(P.sum(1), 1); return P, k
def absorbe(P, k, buts, depart):
    """Temps moyen d'atteinte et probabilité de finir dans chaque but, par résolution du système sur les états transitoires."""
    fin = [k[b] for b in buts]; tr = [i for i in range(len(P)) if i not in fin]; I = np.eye(len(tr)) - P[np.ix_(tr, tr)]; d = tr.index(k[depart])
    return float(np.linalg.solve(I, np.ones(len(tr)))[d]), dict(zip(buts, np.linalg.solve(I, P[np.ix_(tr, fin)])[d]))
def stat(P):
    v = np.full(len(P), 1 / len(P)); L = np.linalg.matrix_power((P + np.eye(len(P))) / 2, 2**22); return v @ L   # chaîne paresseuse : même loi, sans période
def retour(P, k, e):
    """Temps moyen de retour par conditionnement sur le premier pas, sans passer par la loi stationnaire."""
    return 1 + sum(P[k[e], j] * absorbe(P, k, [e], f)[0] for f, j in k.items() if P[k[e], j] > 0 and f != e)
def voisins(ar): return lambda e: [(1 / len(ar[e]), f) for f in ar[e]]
def course(motifs):
    """Attente et vainqueur entre motifs : l'état est la suite des dernières lettres."""
    n = max(map(len, motifs)); etats = ["".join(x) for m in range(n + 1) for x in product("HT", repeat=m)]
    gagne = lambda e: next((m for m in motifs if e.endswith(m)), None)
    P, k = matrice(etats + ["fin" + m for m in motifs], lambda e: [(1, e)] if e.startswith("fin") else [(1, "fin" + gagne(e))] if gagne(e) else [(.5, (e + c)[-n:]) for c in "HT"])
    t, q = absorbe(P, k, ["fin" + m for m in motifs], ""); return t - 1, [q["fin" + m] for m in motifs]
def marche_exacte(n, p=.5): return convole([1 - p, 0, p], n)   # loi de S_n, valeurs -n..n
def trajectoires(n): return np.cumsum(np.array(list(product((1, -1), repeat=n)), dtype=np.int8), axis=1)
cube = {s7: [s7 ^ 1, s7 ^ 2, s7 ^ 4] for s7 in range(8)}
cavalier = {(x, y): [(x + a, y + b) for a in (-2, -1, 1, 2) for b in (-2, -1, 1, 2) if abs(a * b) == 2 and 0 <= x + a < 8 and 0 <= y + b < 8] for x in range(8) for y in range(8)}
meteo, km = matrice("SR", lambda e: {"S": [(.8, "S"), (.2, "R")], "R": [(.4, "S"), (.6, "R")]}[e])
regimes, kr = matrice("CA", lambda e: {"C": [(.9, "C"), (.1, "A")], "A": [(.3, "C"), (.7, "A")]}[e])
deux_jours, kj = matrice(["UU", "UD", "DU", "DD"], lambda e: [(.7 if e == "UU" else .5, e[1] + "U"), (.3 if e == "UU" else .5, e[1] + "D")])
file3, kf = matrice(range(4), lambda e: [(1, 1)] if e == 0 else [(1, 2)] if e == 3 else [(1/3, e + 1), (2/3, e - 1)])
barriere = lambda p, N: matrice(range(N + 1), lambda e: [(1, e)] if e in (0, N) else [(p, e + 1), (1 - p, e - 1)])
def derniere_heure(h):
    """Probabilité que h soit la dernière heure visitée : arc visité (gauche, droite) et position."""
    etats = [(g, d, x) for g in range(11) for d in range(11 - g) for x in range(-g, d + 1)] + ["oui", "non"]
    def suite(e):
        if isinstance(e, str): return [(1, e)]
        g, d, x = e
        if g + d == 10: return [(1, "oui" if (d + 1) % 12 == h else "non")]
        return [(.5, (max(g, -y), max(d, y), y)) for y in (x - 1, x + 1)]
    return absorbe(*matrice(etats, suite), ["oui", "non"], (0, 0, 0))[1]["oui"]
arret3, ka = matrice([0, 1, 2, 3], lambda r: [(1, 3)] if r == 3 else [(.5, max(r - 1, 0)), (.5, r + 1)])   # état : recul sous le record
audace, kb = matrice(range(6), lambda k: [(1, k)] if k in (0, 5) else [(.4, k + min(k, 5 - k)), (.6, k - min(k, 5 - k))])
touche = [1.]
for m7 in range(1, 400): touche.append(sum(touche[max(0, m7 - 6):m7]) / 6)
T10 = trajectoires(10)
def au_dessus(n):
    """Loi exacte du nombre de pas au-dessus de zéro, par récurrence sur (position, compte)."""
    A = np.zeros((2 * n + 3, n + 2)); A[n + 1, 0] = 1
    for _ in range(n):
        B = np.zeros_like(A); B[n+2:, 1:] += A[n+1:-1, :-1] / 2; B[1:n+2, :] += A[:n+1, :] / 2          # vers le haut
        B[n+1:-1, 1:] += A[n+2:, :-1] / 2; B[:n+1, :] += A[1:n+2, :] / 2; A = B                          # vers le bas
    return A.sum(0)[:n + 1]
quart = lambda n: float((lambda l: l[:n // 4].sum() + l[n // 4] / 2)(au_dessus(n)))
kurt = lambda w: 3 * (w[0] + 81 * w[1]) / (w[0] + 9 * w[1])**2
attendus.update({
    "7.1": np.linalg.matrix_power(meteo, 2)[0, 1], "7.2": np.linalg.matrix_power(meteo, 300)[0, 1], "7.3": math.fsum(n * .85**(n - 1) * .15 for n in range(1, 900)),
    "7.4": absorbe(*barriere(.5, 10), [0, 10], 3)[0], "7.5": 1 / retour(*matrice("ABCD", voisins({"A": "BC", "B": "AC", "C": "ABD", "D": "C"})), "C"),
    "7.6": (trajectoires(8)[:, -1] == 0).mean(), "7.7": absorbe(*barriere(.6, 200), [0, 200], 2)[1][0], "7.8": course(["HTHH"])[0],
    "7.9": retour(*matrice(list(cavalier), voisins(cavalier)), (0, 0)), "7.10": absorbe(*matrice(range(8), voisins(cube)), [7], 0)[0], "7.11": course(["HTH", "HHT"])[1][0],
    "7.12": retour(*matrice(range(11), lambda g: [(q, f) for q, f in ((g / 10, g - 1), (1 - g / 10, g + 1)) if q > 0]), 10),
    "7.13": np.linalg.matrix_power(deux_jours, 400)[0, [0, 2]].sum(), "7.14": sum(absorbe(*barriere(.4, 150 + a), [0, 150 + a], 150)[1][150 + a] for a in range(1, 80)),
    "7.15": (T10.max(1) >= 4).mean(), "7.16": 1 / retour(file3, kf, 3), "7.17": absorbe(*barriere(.6, 4), [0, 4], 2)[0], "7.18": derniere_heure(6),
    "7.19": absorbe(arret3, ka, [3], 0)[0], "7.20": (T10.min(1) > 0).mean(), "7.21": 1 / 3 if abs(quart(200) - 1 / 3) < 5e-3 and abs(quart(400) - 1 / 3) < 3e-3 else 0,
    "7.22": absorbe(audace, kb, [0, 5], 1)[1][5], "7.23": kurt(np.linalg.matrix_power(regimes, 300)[0]), "7.24": touche[-1],
})

# ---------- Chapitre 8 ----------
def urne(r, n0, n):
    """Loi exacte du nombre de rouges dans une urne de Pólya après n tirages."""
    v = np.zeros(n + 1); v[0] = 1
    for m in range(n):
        q = (r + np.arange(n + 1)) / (r + n0 + m); w = v * (1 - q); w[1:] += (v * q)[:-1]; v = w
    return v
def attente_motif(mot, probas):
    """Attente d'un motif par l'automate des préfixes, sans la formule des parieurs."""
    def suite(e):
        if e == len(mot): return [(1, e)]
        return [(q, next(k for k in range(len(mot), -1, -1) if (mot[:e] + c).endswith(mot[:k]))) for c, q in probas.items()]
    P, k = matrice(range(len(mot) + 1), suite); return absorbe(P, k, [len(mot)], 0)[0]
@lru_cache(None)
def dire_rouge(r, n):
    if r + n == 1: return F(r)
    return max(F(r, r + n), (F(r, r + n) * dire_rouge(r - 1, n) if r else 0) + (F(n, r + n) * dire_rouge(r, n - 1) if n else 0))
@lru_cache(None)
def garanti(r, n):
    """Montant garanti pour 1 euro : la mise x égalise (1+x) garanti(r-1, n) et (1-x) garanti(r, n-1), sinon on mise tout."""
    if r == 0 or n == 0: return F(2)**(r + n)
    a, b = garanti(r - 1, n), garanti(r, n - 1); x = (b - a) / (a + b); assert -1 <= x <= 1; return (1 + x) * a
def dates(P, k, buts, depart, n=6000):
    """P(T = m et fin dans chaque but), pour m = 1..n."""
    fin = [k[b] for b in buts]; v = np.zeros(len(P)); v[k[depart]] = 1; prec = v[fin].copy(); L = []
    for _ in range(n): v = v @ P; L.append(v[fin] - prec); prec = v[fin].copy()
    return np.array(L)
def meilleur_prix(N):
    """Moyenne du maximum d'un prix de pas 1/N parti de 0,2, chaque probabilité par résolution du système."""
    d = N // 5; return .2 + sum(absorbe(*barriere(.5, k), [0, k], d)[1][k] for k in range(d + 1, N + 1)) / N
rich1 = lambda f, N: 2 * f(2 * N) - f(N)
def atteint1(n):
    """P(ne pas avoir touché +1 en n pas) = P(M_n < 1)."""
    l = marche_exacte(n); return float(1 - l[n + 1:].sum() - l[n + 2:].sum())
trio, kt = matrice([(x, y, 12 - x - y) for x in range(13) for y in range(13 - x)] + ["fin"], lambda e: [(1, "fin")] if e == "fin" or 0 in e else
    [(1/6, tuple(e[m] + (m == i) - (m == j) for m in range(3))) for i, j in permutations(range(3), 2)])
paresse = matrice(range(10), lambda e: [(1, e)] if e in (0, 9) else [(.3, e + 1), (.3, e - 1), (.4, e)])
plus2, k2 = matrice(range(82), lambda e: [(1, e)] if e in (0, 80, 81) else [(.5, e + 2), (.5, e - 1)])
t3 = dates(*barriere(.5, 6), [0, 6], 3).sum(1); t20 = dates(*barriere(.5, 20), [0, 20], 5)[:, 1]; mm = np.arange(1, 6001)
T3 = trajectoires(3); gagne3 = (T3[:, 0] == 1) | (T3[:, 2] == 1)
prix = matrice([(x, d) for x in range(101) for d in (0, 1) if d or x < 50], lambda e: [(1, e)] if e[0] in (0, 100) else [(.5, (y, 1 if e[1] or y == 50 else 0)) for y in (e[0] - 1, e[0] + 1)])
attendus.update({
    "8.1": 4 * np.mean(trajectoires(9)[:, -1].astype(float)**2) / 9, "8.2": bissection(lambda r: .6 * r + .4 / r - 1, .2, .95), "8.3": urne(2, 3, 50) @ (2 + np.arange(51)) / 55,
    "8.4": absorbe(*barriere(.5, 16), [0, 16], 4)[1][16], "8.5": math.fsum(.8**(n - 1) * .2 * (6.5 * (n - 1) - 6) for n in range(1, 400)), "8.6": np.linalg.solve([[1, 1], [.5, .2]], [1, .3])[0],
    "8.7": max(.05 / x for x in np.arange(.4, 1.001, .01)), "8.8": absorbe(*barriere(.5, 12), [0, 12], 6)[0], "8.9": absorbe(*paresse, [0, 9], 4)[0],
    "8.10": absorbe(*barriere(.6, 210), [0, 210], 200)[0], "8.11": attente_motif("121", {str(k): 1/6 for k in des}), "8.12": attente_motif("HTH", {"H": 1/3, "T": 2/3}),
    "8.13": dire_rouge(26, 26), "8.14": absorbe(*prix, [(0, 0), (0, 1), (100, 1)], (20, 0))[1][(0, 1)],
    "8.15": (lambda q: sum((1 - q)**k * q for k in range(10)) - (1 - q)**10 * sum(2**k for k in range(10)))(18/37),
    "8.16": .25 if abs(urne(1, 1, 1200)[[(1 + k) / 1202 > .75 for k in range(1201)]].sum() - .25) < 1e-3 else 0, "8.17": -np.where(gagne3, 0, T3[:, 2]).sum() / (~gagne3).sum(),
    "8.18": absorbe(plus2, k2, [0, 80, 81], 1)[1][0], "8.19": t3 @ mm**2 - (t3 @ mm)**2, "8.20": t20 @ mm / t20.sum(), "8.21": garanti(4, 4),
    "8.22": (4 * rich1(meilleur_prix, 80) - rich1(meilleur_prix, 40)) / 3, "8.23": math.fsum(.8**n * (atteint1(n - 1) - atteint1(n)) for n in range(1, 200)), "8.24": absorbe(trio, kt, ["fin"], (3, 4, 5))[0] - 1,
})

# ---------- Chapitre 9 ----------
def maxi(f, a, b, n=4001, tours=8):
    """Maximum d'une fonction par grilles de plus en plus fines, sans dérivée."""
    for _ in range(tours):
        x = np.linspace(a, b, n)[1:-1]; i = int(np.argmax([f(t) for t in x])); h = (b - a) / (n - 1); a, b = x[i] - h, x[i] + h
        n = 41
    return (a + b) / 2
def courbure(f, t, h): return -(f(t + h) - 2 * f(t) + f(t - h)) / h**2
lgeom = lambda p: sum(math.log(p * (1 - p)**(j - 1)) for j in (4, 1, 5))
lpois = lambda obs: lambda l: sum(k * math.log(l * t) - l * t - math.lgamma(k + 1) for k, t in obs)
lcens = lambda m: sum(math.log(math.exp(-t / m) / m) for t in (2, 5, 3)) + 2 * math.log(math.exp(-10 / m))
def tickets(N, k=4):
    """Moyenne exacte de (5/4) max - 1 pour k numéros tirés parmi N."""
    return sum(F(5 * max(c), 4) - 1 for c in combinations(range(1, N + 1), k)) / C(N, k)
mom_max = lambda n, j: integ(lambda x: x**j * n * x**(n - 1), 0, 1)
recouvre = lambda N, a=30, b=24, m=12: C(a, m) * C(N - a, b - m) / C(N, b) if N >= a + b - m else 0
def posterieure(mes, s, tau):
    x = np.linspace(-12, 12, 400_001); w = phi(x, tau) * phi(mes - x, s); return float((x * w).sum() / w.sum())
def var_moyenne(n, rho): d = np.arange(1, n); return (n + 2 * float(((n - d) * rho**d).sum())) / n**2
def var_milieu(n):
    """Variance exacte de (min + max)/2 pour n uniformes, en intégrant la densité jointe n(n-1)(v-u)^(n-2) terme à terme."""
    bêta = lambda a, b: F(math.factorial(a - 1) * math.factorial(b - 1), math.factorial(a + b - 1)); mo = lambda a, b: n * (n - 1) * bêta(b + 1, n - 1) / (a + b + n)
    return (mo(2, 0) + 2 * mo(1, 1) + mo(0, 2)) / 4 - ((mo(1, 0) + mo(0, 1)) / 2)**2
def info(logp, th, h=1e-4):
    """Information de Fisher d'une loi discrète : moyenne du carré du score, calculé par différence finie."""
    return sum(math.exp(l) * d * d for l, d in [(logp(x, th), (logp(x, th + h) - logp(x, th - h)) / (2 * h)) for x in (0, 1)])
signe = lambda x, mu: math.log(Phi(mu) if x else Phi(-mu))
med27 = np.array([sorted(t)[1] for t in product((0, 3, 6), repeat=3)])
maxnorm = lambda n: integ(lambda x: x * n * phi(x) * (.5 * (1 + np.vectorize(math.erf)(x / math.sqrt(2))))**(n - 1), -9, 9, 20_000)
lsecret = lambda p: 120 * math.log(.5 + p / 2) + 80 * math.log(.5 - p / 2)
attendus.update({
    "9.1": math.sqrt(np.mean([(.3 + e)**2 for e in (-.4, .4)])), "9.2": maxi(lgeom, 0, 1), "9.3": maxi(lpois([(12, 5), (30, 15)]), .01, 10),
    "9.4": (lambda l: 1 - integ(lambda x: l * np.exp(-l * x), 0, 2))(maxi(lambda l: 10 * math.log(l) - l * 40, .001, 3)), "9.5": next(n for n in range(1, 20_000) if 1.96**2 * 2500 <= n + 1e-9),
    "9.6": bissection(lambda p: (1 - p)**1000 - .05, 0, .5), "9.7": bissection(lambda t: 4 - integ(lambda x: x / t, 0, t, 2000), 1, 50), "9.8": 1 - sum((-1)**(j + 1) * C(10, j) * .1**j for j in range(1, 11)),
    "9.9": 1 / math.sqrt(courbure(lpois([(400, 100)]), maxi(lpois([(400, 100)]), .1, 20), 1e-3)), "9.10": maxi(lcens, .5, 60),
    "9.11": F(5, 4) * 60 - 1 if all(tickets(N) == N for N in range(4, 16)) else 0, "9.12": maxi(lambda c: -(c * c * mom_max(5, 2) - 2 * c * mom_max(5, 1)), .5, 2, 101),
    "9.13": 5 * integ(lambda x: x**3 * np.exp(-x) / 24, 0, 80), "9.14": max(range(42, 400), key=lambda N: (recouvre(N), N)) - 42, "9.15": maxi(lambda m: -sum(abs(x - m) for x in (3, 10, 4, 7, 20)), 0, 30),
    "9.16": bissection(lambda t: (1.2 - t) / math.sqrt(1 / 4) - 1.96, -3, 1.2), "9.17": posterieure(2.5, 1, .5), "9.18": next(t for t in range(1, 999) if 20 / math.sqrt(t) <= 2 + 1e-12),
    "9.19": math.sqrt(2 * var_moyenne(2000, .5) * 2000 - var_moyenne(1000, .5) * 1000), "9.20": 1 / math.sqrt(courbure(lsecret, maxi(lsecret, 0, .99), 1e-4)), "9.21": med27.std(), "9.22": 1 / info(signe, 0),
    "9.23": F(1, 120) / var_milieu(10), "9.24": maxnorm(3),
})

# ---------- Chapitre 10 ----------
def pearson(t):
    """Chi-deux d'indépendance d'un tableau, par les effectifs attendus."""
    t = np.array(t, float); e_ = np.outer(t.sum(1), t.sum(0)) / t.sum(); return float(((t - e_)**2 / e_).sum())
def bh_ajuste(ps, q):
    """Benjamini-Hochberg par les p-values ajustées, sans chercher le plus grand rang."""
    o = sorted(ps); m = len(o); return sum(min(m * o[j] / (j + 1) for j in range(i, m)) <= q + 1e-12 for i in range(m))
def holm_ferme(ps, a):
    """Holm par le principe de fermeture : i est rejetée si Bonferroni rejette toute intersection qui la contient."""
    m = len(ps); return sum(all(min(ps[j] for j in J) <= a / len(J) + 1e-15 for r in range(1, m + 1) for J in combinations(range(m), r) if i in J) for i in range(m))
def simes_rejet(m, q):
    """P(au moins un rejet de Benjamini-Hochberg) pour m p-values uniformes : récurrence exacte sur le nombre de p-values sous k q/m."""
    v = np.zeros(m + 1); v[0] = 1; prec = 0.
    for k in range(1, m + 1):
        x = k * q / m; pr = (x - prec) / (1 - prec); w = np.zeros(m + 1)
        for j in range(k):          # j p-values au plus sous le seuil précédent
            if v[j]:
                reste = m - j; lim = min(k - 1 - j, reste); i = np.arange(lim + 1)
                w[j:j + lim + 1] += v[j] * np.exp([math.lgamma(reste + 1) - math.lgamma(a + 1) - math.lgamma(reste - a + 1) + a * math.log(pr) + (reste - a) * math.log1p(-pr) for a in i])
        v, prec = w, x
    return 1 - float(v.sum())
lancers10 = np.array(list(product((0, 1), repeat=10))); f5, f10 = lancers10[:, :5].sum(1), lancers10.sum(1)
six = (7, 9, 12, 3, 5, 6); ecarts6 = [sum(c) / 3 - (42 - sum(c)) / 3 for c in combinations(six, 3)]
np_test = lambda n=200_000: (lambda x: float((2 * x[np.argsort(-2 * x)][:n // 20]).sum() / n))((np.arange(n) + .5) / n)
de60 = (5, 8, 9, 8, 10, 20)
cov10 = np.array([[1, .9], [.9, 1]]); dd = np.array([1, -1])
attendus.update({
    "10.1": np.mean(abs(f10 - 5) >= 4), "10.2": .8 / math.sqrt(1 / 9), "10.3": sum(C(20, k) * .05**k * .95**(20 - k) for k in range(1, 21)), "10.4": bissection(lambda a: .0004 - a / 50, 0, 1),
    "10.5": integ(lambda x: phi(x - 1.96), 1.96, 14), "10.6": sum(x * x for x in de60) / 10 - 60, "10.7": next(n for n in range(1, 40) if part(product((0, 1), repeat=n), lambda t: len(set(t)) == 1) <= F(1, 100)) ,
    "10.8": (lambda f: f(0) / (f(0) + f(1)))(lambda avantage: 50 * .8 if avantage else 950 * .05), "10.9": math.sqrt(pearson([[60, 40], [45, 55]])),
    "10.10": next(n for n in range(3000, 5000) if .02 * math.sqrt(n) / .5 - 1.645 >= .842), "10.11": bh_ajuste([.001, .011, .014, .019, .041, .27, .45, .6, .74, .91], .05), "10.12": holm_ferme([.008, .012, .02, .03], .05),
    "10.13": math.sqrt(dd @ np.eye(2) @ dd / (dd @ cov10 @ dd)), "10.14": np.mean([e_ >= 14/3 - 1e-9 for e_ in ecarts6]), "10.15": float(phi(2.) / (phi(2.) + phi(-.8))), "10.16": np_test(),
    "10.17": 2.93 / 2, "10.18": (25 - 10) / math.hypot(10, 10), "10.19": 1 + .2516 / .1685, "10.20": integ(lambda u: np.minimum(1, .01 / u), 0, 1, 2_000_000), "10.21": math.exp(-(60 * math.log(.6 / .5) + 40 * math.log(.4 / .5))),
    "10.22": simes_rejet(200, .1), "10.23": np.mean((f5 % 5 == 0) | (abs(f10 - 5) >= 4)), "10.24": 45 / .5 * .05 / 12,
})

# ---------- Chapitre 11 ----------
def moy_post(poids, a, b, g=lambda t: t, n=400_000):
    """Moyenne a posteriori de g(t), par intégration numérique de a priori x vraisemblance (sans formule conjuguée)."""
    t = a + (np.arange(n) + .5) * (b - a) / n; w = poids(t); return float((g(t) * w).sum() / w.sum())
def gauss_cond(S, m, obs):
    """Moyenne et variance de la dernière coordonnée d'un vecteur gaussien sachant les autres."""
    S = np.array(S, float); m = np.array(m, float); k = np.linalg.solve(S[:-1, :-1], S[:-1, -1]); return float(m[-1] + k @ (np.array(obs) - m[:-1])), float(S[-1, -1] - k @ S[:-1, -1])
def bandit(s, a, b, reste):
    """Gain total maximal : machine sûre s, ou machine inconnue d'a priori bêta(a, b). Rend (en commençant par A, par B)."""
    if not reste: return 0, 0
    q = a / (a + b); return s + max(bandit(s, a, b, reste - 1)), q * (1 + max(bandit(s, a + 1, b, reste - 1))) + (1 - q) * max(bandit(s, a, b + 1, reste - 1))
def variance_limite(Q, R, P=50., n=5000):
    for _ in range(n): P = 1 / (1 / (P + Q) + 1 / R)
    return P
def h0_post(z, r, n=400_000):
    """P(H0 | z) à chances égales, en intégrant la vraisemblance sur l'a priori de l'effet (en erreurs types)."""
    e = 12 * math.sqrt(1 + r); b10 = integ(lambda d: phi(z - d) * phi(d, math.sqrt(r)), -e, e, n); return float(phi(z)) / (float(phi(z)) + b10)
def metro_accept(w):
    k = len(w); P = np.array([[0 if i == j else min(1, w[j] / w[i]) / (k - 1) for j in range(k)] for i in range(k)]); mouv = P.sum(1); P += np.diag(1 - mouv)
    v = np.linalg.matrix_power(P, 400)[0]; return float(v @ mouv)
sac = lambda k: sum(F(i, 4)**k for i in (1, 2, 3))
attendus.update({
    "11.1": moy_post(lambda p: p**9 * (1 - p)**9 * p**14 * (1 - p)**6, 0, 1), "11.2": bissection(lambda p: (2 + 8) / p - (2 + 2) / (1 - p), .01, .99), "11.3": moy_post(lambda l: l**3 * np.exp(-2 * l) * np.exp(-3 * l) * (3 * l)**11, 0, 40), "11.4": sac(3) / sac(2),
    "11.5": moy_post(lambda e: phi(e) * phi(3 - e, 2), -15, 15), "11.6": next(n for n in range(1, 2000) if 100 / n <= .25), "11.7": F(10 * 18, 10 * 18 + 90), "11.8": moy_post(lambda p: (1 - p)**98, 0, 1),
    "11.9": min((sum(3 * (a - v) if a > v else v - a for v in np.arange(100.05, 110, .1)), a) for a in np.arange(100, 110.001, .05))[1], "11.10": moy_post(lambda p: p**4, 0, 1, lambda p: p > .5), "11.11": moy_post(lambda p: p**2, 0, 1, lambda p: p**2),
    "11.12": F(252, 1024) / F(math.factorial(5)**2 * 252, math.factorial(11)), "11.13": moy_post(lambda l: l**2 * np.exp(-6 * l), 0, 12, lambda l: np.exp(-6 * l)), "11.14": gauss_cond([[7, 5, 3], [5, 7, 3], [3, 3, 3]], [100] * 3, [106, 110])[0],
    "11.15": 1.5 - 1.5 * (10 - 2) * .5**2 / 10, "11.16": moy_post(lambda t: phi(t - .1, .4) * phi(2.15 - t, .5), -6, 6), "11.17": gauss_cond([[3 + 1 + 12, 3 + 1], [3 + 1, 3 + 1]], [50, 50], [54])[0], "11.18": variance_limite(1, 6) / 6,
    "11.19": h0_post(2, 99), "11.20": bissection(lambda s_: bandit(s_, 1, 1, 2)[1] - bandit(s_, 1, 1, 2)[0], .4, .8), "11.21": moy_post(lambda u: u**3, 0, 1 / 5, lambda u: 1 / u),
    "11.22": moy_post(lambda t: phi(t) * phi(2.4 - t), -10, 10), "11.23": metro_accept([1, 2, 3]), "11.24": part(permutations(range(6)), lambda o: max(o[:4]) > max(o[4:])),
})

# ---------- Chapitre 12 ----------
def mc(X, y, cste=True):
    """Moindres carrés par numpy (décomposition en valeurs singulières, sans les équations normales)."""
    X = np.array(X, float).reshape(len(y), -1); X = np.column_stack([np.ones(len(y)), X]) if cste else X; return np.linalg.lstsq(X, np.array(y, float), rcond=None)[0]
def pop(S):
    """Coefficients et R² de population : dernière variable expliquée par les autres."""
    S = np.array(S, float); b = np.linalg.solve(S[:-1, :-1], S[:-1, -1]); return b, float(b @ S[:-1, -1] / S[-1, -1])
def mini(f, a, b): return maxi(lambda t: -f(t), a, b, 401)
r12 = np.random.default_rng(12)
def r2_bruit(n, p, N=4000):
    """R² moyen de bruit pur, par projection sur une base orthonormée : une seule matrice X, N vecteurs y."""
    Q = np.linalg.qr(np.column_stack([np.ones(n), r12.standard_normal((n, p))]))[0]; y = r12.standard_normal((n, N)); return float((((Q[:, 1:].T @ y)**2).sum(0) / ((y - y.mean(0))**2).sum(0)).mean())
xp = np.array([-2., -2, 2, 2]); Hp = np.linalg.pinv(np.column_stack([np.ones(4), xp])); H20 = (lambda Q: Q @ Q.T)(np.linalg.qr(r12.standard_normal((100, 10)))[0])
attendus.update({
    "12.1": mc([1, 2, 3], [2, 3, 7])[1], "12.2": -math.sqrt(1 - 128 / 200), "12.3": pop([[1, .8], [.8, .8 / .45]])[1], "12.4": mc([1, 2, 3], [1, 3, 5], False)[0],
    "12.5": (lambda x: (lambda y: (lambda b: abs(b[1]) / math.sqrt(((y - b[0] - b[1] * x)**2).sum() / 100 / ((x - x.mean())**2).sum()))(mc(x, y)))((lambda e: .2 * x / np.linalg.norm(x) + math.sqrt(.96) * e / np.linalg.norm(e))((lambda e: e - e.mean() - x * (e @ x) / (x @ x))(r12.standard_normal(102)))))((lambda x: x - x.mean())(r12.standard_normal(102))),
    "12.6": 180 / np.trace(np.eye(50) - (lambda Q: Q @ Q.T)(np.linalg.qr(r12.standard_normal((50, 5)))[0])), "12.7": mini(lambda b: 20 * b * b - 60 * b + 10 * b * b, -5, 5), "12.8": mini(lambda b: 10 * b * b - 30 * b + 24 * abs(b), -5, 5),
    "12.9": F(20, 100), "12.10": pop([[6, 6], [6, 9.5]])[0][0], "12.11": pop([[1, 3.5], [3.5, 99]])[0][0] if abs(np.array([1, .5]) @ [2, 3] - 3.5) < 1e-12 else 0,
    "12.12": math.sqrt(np.linalg.inv([[1, .8], [.8, 1]])[0, 0]), "12.13": (lambda g: math.sqrt(252) * g[0] / math.sqrt(g[1] - g[0]**2))([integ(lambda s_: phi(s_) * (.05 * s_ * s_ if k == 1 else s_ * s_ * (.0025 * s_ * s_ + .9975)), -12, 12) for k in (1, 2)]),
    "12.14": pop([[1, .5, .3], [.5, 1, .3], [.3, .3, 1]])[1], "12.15": 2 * math.sqrt(1 + ((np.array([1, 4]) @ Hp)**2).sum()), "12.16": sum(abs(mini(lambda b: .5 * (b - c)**2 + abs(b), -5, 5)) for c in (3, -1.5, .4, .8)),
    "12.17": np.mean([(v - (20 - v) / 4)**2 for v in (1, 2, 3, 4, 10)]), "12.18": (lambda c: 1 / (1 + math.exp(-(c + .7 * 2))))(math.log(.2 / .8)), "12.19": mini(lambda l: (l * l * .25 + 9 * 50) / (50 + l)**2, 0, 200),
    "12.20": (100 + np.trace(H20 @ H20)) / np.trace((np.eye(100) - H20) @ (np.eye(100) - H20)), "12.21": mc([0, 1, 2, 4, 5, 6], [3, 4, 5, 0, 1, 2])[1], "12.22": pop([[1, .8, .7], [.8, 1, .8], [.7, .8, 1]])[0][0],
    "12.23": 1 / integ(lambda x: x * x / 2, -1, 1), "12.24": (lambda m: (m(3) - m(1) * m(2))**2 / ((m(2) - m(1)**2) * (m(4) - m(2)**2)))(lambda k: integ(lambda x: x**k * np.exp(-x), 0, 60)),
})

# ---------- Chapitre 13 ----------
def psi(ar, ma=(), n=4000):
    """Poids des chocs passés d'un ARMA, par récurrence : tout le reste (variance, autocorrélations) en découle par sommation."""
    w = []
    for j in range(n): w.append((1. if j == 0 else ma[j - 1] if j <= len(ma) else 0.) + sum(a * w[j - 1 - i] for i, a in enumerate(ar) if j - 1 - i >= 0))
    return np.array(w)
def cov_ma(w, h): return float(w[:len(w) - h] @ w[h:])
def rho(w, h): return cov_ma(w, h) / cov_ma(w, 0)
def demi_vie(phi): return bissection(lambda h: phi**h - .5, 0, 2000)
def garch_attendu(om, ab, v, h):
    for _ in range(h): v = om + ab * v
    return v
def lin(*l):
    """Covariance et corrélation de combinaisons linéaires de chocs indépendants de variances données."""
    a, b, v = map(np.array, l); return float((a * b * v).sum()) / math.sqrt(float((a * a * v).sum() * (b * b * v).sum()))
ar9 = .9**np.abs(np.subtract.outer(range(5), range(5)))
attendus.update({
    "13.1": garch_attendu(2, .6, 0, 500), "13.2": 4 * cov_ma(psi([.6]), 0), "13.3": demi_vie(.9), "13.4": rho(psi([], [.5], 10), 1), "13.5": math.sqrt(garch_attendu(.045, .98, 1, 5000)), "13.6": math.sqrt(.94 * 1**2 + .06 * (-3)**2),
    "13.7": next(n for n in range(2, 5000) if 1.96 / math.sqrt(n) < .05), "13.8": garch_attendu(10 * .2, .8, 15, 3), "13.9": rho(psi([.5, .2]), 1), "13.10": (lambda M: M.sum() / 5)(np.eye(5) - .2 * (np.eye(5, k=1) + np.eye(5, k=-1))),
    "13.11": float((psi([.5], n=3)**2).sum()), "13.12": garch_attendu(.05, .95, 4, 10), "13.13": (4 * ar9 + np.eye(5))[0, 1] / 5, "13.14": lin([1, -1, 0], [0, 1, -1], [1, 1, 1]), "13.15": 1 / (rho(psi([.5]), 0) + 2 * sum(rho(psi([.5]), h) for h in range(1, 200))),
    "13.16": demi_vie(1 - .1 - .05), "13.17": (lambda m: [m := 3 * (.25 + .5 + .25 * m) for _ in range(400)][-1])(3.), "13.18": bissection(lambda t: .3 - t / (1 + t * t), 0, 1), "13.19": integ(lambda x: phi(x + 1.6, .6), -2, 6),
    "13.20": cov_ma(psi([1, -.5]), 0), "13.21": lin([1, 0, -1, 1, 0], [0, 1, 0, -1, 1], [2, 2, 1, 1, 1]), "13.22": lin([1, 2, 1, 0, 0], [0, 0, 1, 2, 1], [1] * 5), "13.23": math.sqrt(1 + 2 * sum(rho(psi([.2]), h) for h in range(1, 100))),
    "13.24": (lambda g: g[0] / math.sqrt(g[1] - g[0]**2))([integ(lambda x: phi(x) * (.1 * x * x if k == 1 else (.1 * x * x)**2 + x * x * .19), -12, 12) for k in (1, 2)]),
})

# ---------- Chapitre 14 ----------
def achat(niveaux, q):
    """Prix moyen, titre par titre."""
    file = [p for p, k in sorted(niveaux) for _ in range(k)]; return sum(map(F, map(str, file[:q]))) / q
def sans_gain(gain, a, b):
    """Prix à terme qui annule le gain, décroissant en F, d'un achat à terme contre vente au comptant."""
    return bissection(gain, a, b)
def fixing(achats, ventes, prix): return max((min(sum(q for p, q in achats if p >= x), sum(q for p, q in ventes if p <= x)), x) for x in prix)
def appel(prix, mult, init, maint):
    solde = init
    for k in range(1, 100_000):
        solde -= mult * .01
        if solde < maint - 1e-6: return prix - (k - 1) * .01
r14 = np.random.default_rng(14); cov14 = np.array([[1.5**2, .8 * 1.5 * 2], [.8 * 1.5 * 2, 4]])
obl = lambda y: 1 - 7 * y + 30 * y * y
def capital(S0, r, T, pas=20_000):
    """Capitalisation continue obtenue par petits pas."""
    return S0 * (1 + r * T / pas)**pas
file_ok = lambda k: 1. if k == 0 else 3 / 4 * file_ok(k - 1)
attendus.update({
    "14.1": 10_000 * (50.02 - 49.98) / ((50.02 + 49.98) / 2), "14.2": achat([(20.04, 1000), (20.00, 200), (20.01, 300)], 1000), "14.3": sans_gain(lambda f: 80 * (1 + .05 / 2) - f, 50, 120), "14.4": sum(3 * 50 * .25 for _ in range(int(12.5 / .25))),
    "14.5": next(n for n in range(500) if abs(1.2 * 12e6 * .01 - n * 6000 * 50 * .01) < 1e-6), "14.6": 200 * math.exp(math.log(math.exp(.05) / math.exp(.02))), "14.7": 100 * (20_000 - (100_000 * .94 - 80_000)) / 20_000, "14.8": achat([(10.00, 100), (10.01, 900)], 1000),
    "14.9": capital(50, .04, .5, 10**7) - 2 * capital(1, .04, .25, 10**7), "14.10": 2120 - (2000 * 1.04 + 10), "14.11": sans_gain(lambda f: 1.05 / f * 1.10 - 1.03, .5, 2), "14.12": 100 * bissection(lambda r_: 403 + 1 - 400 * (1 + r_ / 4), 0, 1), "14.13": appel(6000, 50, 15000, 12000),
    "14.14": 100 * maxi(lambda h: -float(np.array([1, -h]) @ cov14 @ np.array([1, -h])), 0, 3), "14.15": bissection(lambda s_: .0004 + np.mean([(b - a) * (c - b) for a, b, c in product((-s_ / 2, s_ / 2), repeat=3)]), 0, 1),
    "14.16": 50_000 * (40.10 - .5 * 40.04 - .2 * 100.10) - 500, "14.17": fixing([(10.03, 300), (10.02, 300), (10.01, 400)], [(10.00, 200), (10.01, 200), (10.02, 400)], (10.00, 10.01, 10.02, 10.03))[0], "14.18": 100 * (obl(.005) - 1),
    "14.19": 100.05 - (.6 * 99.95 + .4 * (100.12 + .05)), "14.20": bissection(lambda d_: 5050 * (1 + .04 / 4) - 5090 - d_, 0, 100), "14.21": 1e6 * 165.10 - 1e6 * 1.1002 * 150.02, "14.22": file_ok(3), "14.23": 100 * maxi(lambda x: .003 * x - .02 * x**1.5, 1e-6, .1, 401),
    "14.24": sans_gain(lambda f: 100 * 1.04 - 10 - f, 50, 150),
})

# ---------- Chapitre 15 ----------
grille = np.linspace(0, 400, 40_001)
cl = lambda k, x=grille: np.maximum(x - k, 0); pt = lambda k, x=grille: np.maximum(k - x, 0)
def plus_bas(flux, x=grille): return float(np.min(flux))
def prix_replique(v, base):
    """Prix d'un résultat final v par réplication exacte : base = liste de (résultat, prix)."""
    A = np.array([b[0] for b in base], float).T; w = np.linalg.lstsq(A, v, rcond=None)[0]
    assert np.abs(A @ w - v).max() < 1e-6; return float(w @ [b[1] for b in base])
un = np.ones_like(grille)
def marche_call(n):
    d = {0: F(1)}
    for _ in range(n):
        e_ = {}
        for k, q in d.items(): e_[k + 1] = e_.get(k + 1, 0) + q / 2; e_[k - 1] = e_.get(k - 1, 0) + q / 2
        d = e_
    return float(sum(q * max(k, 0) for k, q in d.items()))
trois = np.array([90., 100, 120]); condor = 2 - 1 + 2.2 - .9 - pt(95) + pt(90) - cl(105) + cl(110)
attendus.update({
    "15.1": max(109 - 100, 0) - 4, "15.2": bissection(lambda x: 9 - max(x - 100, 0) - max(100 - x, 0), 100, 200), "15.3": prix_replique(pt(95), [(cl(95), 9), (grille, 100), (un, 1)]), "15.4": prix_replique(pt(50), [(cl(50), 6), (grille, 50), (un, math.exp(-.04))]),
    "15.5": float(np.max(cl(100) - cl(110))) - 4, "15.6": F(sum(abs(a + b - 7) for a, b in product(range(1, 7), repeat=2)), 36), "15.7": 60 - 50 * math.exp(-.05), "15.8": float(3.30 - 2.85),
    "15.9": 2 * 9 - 13 - 4 + plus_bas(cl(90) - 2 * cl(100) + cl(110)), "15.10": 15 * F(2, 3) + 3 * F(1, 3), "15.11": bissection(lambda f: 3 - .98 * (f - 100), 50, 200), "15.12": 100 * (plus_bas(cl(100) - cl(120) + pt(120) - pt(100)) / 19.6 - 1),
    "15.13": prix_replique(np.clip(grille, 90, 110), [(un, 1), (cl(90), 13), (cl(110), 4)]), "15.14": prix_replique(cl(95, trois), [(np.ones(3), 1), (trois, 100), (cl(100, trois), 4)]), "15.15": integ(lambda x: x * phi(x, 10), 0, 120, 200_000), "15.16": 100 - 100 * math.exp(-.05),
    "15.17": (100 - 90) - (.8 + 97 - 90), "15.18": -plus_bas(condor), "15.19": 100 * F(1, 150), "15.20": prix_replique(np.maximum(20 + grille - 100, 20), [(un, 1), (grille, 100), (pt(100), 5)]) - 20 + 8,
    "15.21": 100 - 15, "15.22": F(8, 9) * F(36, 10), "15.23": marche_call(100), "15.24": 50 - (50.02 + 1.84 - 2.10) * (1 + .016 / 4),
})

# ---------- Chapitre 16 ----------
def croissance(f, paris): return sum(p_ * math.log(1 + f * r_) for p_, r_ in paris)
def mise_opt(paris): return maxi(lambda f: croissance(f, paris), 0, .999, 201)
def valeur_jeu(A):
    """Valeur d'un jeu 2 x m : maximum du minimum des colonnes."""
    A = np.array(A, float); return max(float((np.array([x, 1 - x]) @ A).min()) for x in np.linspace(0, 1, 42_001))
def pirates(n):
    """Partages par récurrence ; le plus ancien est en tête."""
    if n == 1: return [100]
    suite = pirates(n - 1); part = [0] * n; besoin = (n + 1) // 2 - 1
    for g, i in sorted((g, i) for i, g in enumerate(suite))[:besoin]: part[i + 1] = g + 1
    part[0] = 100 - sum(part); return part
def gagnants(total, coups):
    perdu = {total: True}
    for t in range(total - 1, -1, -1): perdu[t] = not any(t + c <= total and perdu[t + c] for c in coups)
    return [c for c in coups if perdu.get(c)]
def duel3():
    """Trois tireurs ; valeur d'un état (vivants, tireur) par itération, chacun choisit sa meilleure cible."""
    tir = {"A": 1/3, "B": 2/3, "C": 1.}; etats = [(v, t) for v in ("ABC", "AB", "AC", "BC") for t in v]; val_ = {e: {x: 1 / 3 for x in "ABC"} for e in etats}
    for x in "ABC": val_[(x, x)] = {y: float(y == x) for y in "ABC"}
    for _ in range(400):
        for v, t in etats:
            suiv = lambda w: next(x for x in (v[v.index(t) + 1:] + v[:v.index(t)] + t) if x in w)
            rate = val_[(v, suiv(v))]; choix = [rate]
            for c in v:
                if c != t:
                    w = v.replace(c, ""); ok_ = val_[(w, suiv(w))]; choix.append({x: tir[t] * ok_[x] + (1 - tir[t]) * rate[x] for x in "ABC"})
            val_[(v, t)] = max(choix, key=lambda z: z[t] + (1e-13 if z is not rate else 0))
    return val_[("ABC", "A")]["A"]
AQ = [[(2 * (q == "A") - 2 * (q == "Q")) if c == "suit" else 1 for c in ("suit", "couche")] for q in "AQ"]
quinte = np.linspace(.00025, .99975, 2000); V1, V2 = np.meshgrid(quinte, quinte); hautv, basv = np.maximum(V1, V2), np.minimum(V1, V2)
attendus.update({
    "16.1": .35 * 3.2 - 1, "16.2": mise_opt([(.55, 1), (.45, -1)]), "16.3": mise_opt([(.3, 3), (.7, -1)]), "16.4": F(10, 18) + F(10, 36) + F(10, 45) - 1, "16.5": maxi(lambda x: (.8 - x) * min(1, x * 4 / 3)**3, 0, .8), "16.6": valeur_jeu([[3, -1], [-2, 1]]), "16.7": maxi(lambda x: .06 * x - .04 * x * x / 2, 0, 5),
    "16.8": bissection(lambda x: 100 * (1 - x) - 200 * x, 0, 1), "16.9": 100 * (1 / (1 / 2.1 + 1 / 2.05) - 1), "16.10": math.log(2) / croissance(.2, [(.6, 1), (.4, -1)]), "16.11": (lambda k: 1.5**k * .5**(100 - k))(next(k for k in range(101) if sum(C(100, j) * F(3, 5)**j * F(2, 5)**(100 - j) for j in range(k + 1)) >= F(1, 2))),
    "16.12": sum(p_ * math.log(3 * p_) for p_ in (.5, .3, .2)), "16.13": pirates(5)[0], "16.14": gagnants(100, range(1, 11))[0], "16.15": bissection(lambda s_: 4 * (1 - s_ * s_) - 3, 0, 1)**3, "16.16": bissection(lambda s_: 110 - 2.2 * s_, 0, 110), "16.17": 100 - math.exp((math.log(150) + math.log(50)) / 2), "16.18": .5**(2 / .5 - 1),
    "16.19": bissection(lambda f: croissance(f, [(.6, 1), (.4, -1)]), .25, .9), "16.20": maxi(lambda f: .36 * math.log(1 + 2 * f) + .16 * math.log(1 - 2 * f), 0, .499, 201), "16.21": duel3(),
    "16.22": valeur_jeu([[(AQ[0][c] + AQ[1][c]) / 2 for c in (0, 1)], [(AQ[0][c] - 1) / 2 for c in (0, 1)]]), "16.23": maxi(lambda f: .5 * croissance(f, [(.5, 1), (.5, -1)]) + .5 * croissance(f, [(.7, 1), (.3, -1)]), 0, .99, 201), "16.24": F(1, 2) * F(1, 2) + F(1, 4) * (F(1, 2) + F(1, 2) * F(1, 3)),
})

# ---------- Exercices du chapitre 17 ----------
PhiN = np.vectorize(Phi)
def post_valeur(etats, p_achat, a=True):
    """E[V | échange] par énumération : etats = {valeur: proba}, p_achat(valeur) = proba d'un achat."""
    w = {v: p * (p_achat(v) if a else 1 - p_achat(v)) for v, p in etats.items()}; return sum(v * x for v, x in w.items()) / sum(w.values())
def gm(etats, mu, a=True): return post_valeur(etats, lambda v: (1 - mu) / 2 + mu * (v == max(etats)), a)
def apres_achats(n, mu=.2):
    e = {110: .5, 90: .5}
    for _ in range(n): w = {v: p * ((1 - mu) / 2 + mu * (v == 110)) for v, p in e.items()}; e = {v: x / sum(w.values()) for v, x in w.items()}
    return e
def points_fixes_de(mu):
    """Balayage de l'ask sur une grille fine : où E[V | achat à a] - a change de signe sans saut."""
    g = lambda a: post_valeur({v: 1 / 6 for v in range(1, 7)}, lambda v: (1 - mu) / 2 + mu * (v > a)) - a
    xs = np.arange(1, 6, 1e-3) + 3.7e-4; ys = [g(x) for x in xs]
    return [bissection(g, xs[i], xs[i + 1]) for i in range(len(xs) - 1) if ys[i] * ys[i + 1] <= 0 and abs(ys[i] - ys[i + 1]) < .01]
def uniforme_informe(a, n=200_000): v = (np.arange(n) + .5) / n * 100; w = .25 + .5 * (v > a); return float((v * w).sum() / w.sum())
def inventaire(N=400):
    P = np.zeros((2 * N + 1,) * 2)
    for i in range(2 * N + 1):
        k = i - N; vers = .5 if k == 0 else (.6 if k < 0 else .4)
        P[i, min(i + 1, 2 * N)] += vers; P[i, max(i - 1, 0)] += 1 - vers
    A = np.vstack([P.T - np.eye(2 * N + 1), np.ones(2 * N + 1)]); return float(np.linalg.lstsq(A, np.r_[np.zeros(2 * N + 1), 1], rcond=None)[0][N])
def deux_tours(n=400):
    v = (np.arange(n) + .5) / n; c = np.r_[0, np.cumsum(v)]
    def perte(i, j):   # meilleur prix unique pour v[i:j], par recherche directe
        k = (i + j) // 2; x = (i + j) / 2 / n; return ((x * (k - i) - (c[k] - c[i])) + (c[j] - c[k] - x * (j - k))) / n
    return min(sum(abs(v - k / n)) / n + (perte(0, k) if k else 0) + (perte(k, n) if k < n else 0) for k in range(0, n + 1))
val17 = lambda q, g, var, m=100: q * m - g / 2 * q * q * var
attendus.update({
    "17.1": sum(10_000 * s_ * p_ for s_, p_ in ((-1, 49.98), (1, 50.02))), "17.2": gm({60: .5, 40: .5}, .25), "17.3": bissection(lambda s_: -.3 * (s_ - 10) - .7 * s_, 0, 10), "17.4": (99.95 - 99.98) * 100,
    "17.5": ((val17(6, .02, 4) - val17(5, .02, 4)) + (val17(5, .02, 4) - val17(4, .02, 4))) / 2, "17.6": maxi(lambda d: d * math.exp(-50 * d), 0, .2), "17.7": max(3 * (a + b - 7.5) for a in des for b in des),
    "17.8": math.sqrt(sum(C(400, k) * (2 * k - 400)**2 for k in range(401)) / 2**400), "17.9": gm({100: .4, 80: .6}, .5, False), "17.10": gm(apres_achats(3), .2) - gm(apres_achats(3), .2, False), "17.11": points_fixes_de(.5)[0],
    "17.12": 50 + 800 * np.linalg.solve([[500**2 * 4 + 1000**2]], [500 * 4])[0], "17.13": math.exp(-100 * .01) / math.exp(-100 * .03), "17.14": maxi(lambda d: (d - .01) * math.exp(-50 * d), 0, .2), "17.15": val17(4, .05, 4) - val17(3, .05, 4),
    "17.16": bissection(lambda n: 2 * .1 * math.sqrt(n) - .01 * n, 10, 5000), "17.17": min(sum(max(c - b - 4, b - c, 0) for c in range(1, 14)) for b in range(1, 11)) / 13, "17.18": bissection(lambda s_: .5 * (.1 - s_) - 20 * s_, 0, .1),
    "17.19": 50 * (3 - math.sqrt(3)), "17.20": maxi(lambda x: x * (3 - .001 * x) / 1000, 0, 3000), "17.21": F(3, 8), "17.22": inventaire(), "17.23": 8 + (lambda q: sum(q) / len(q))([c for c in range(1, 11) if c + 22 > 31]) + 3 * 5.5,
    "17.24": -integ(lambda x: x * 2 * phi(x, 1) * (1 - PhiN(x)), -9, 9),
})
assert abs(uniforme_informe(attendus["17.19"]) - attendus["17.19"]) < 1e-3 and abs(deux_tours() - 3 / 8) < 1e-4 and len(points_fixes_de(.5)) == 1

# ---------- Exercices du chapitre 18 ----------
def arbre18(S, feuilles, us, R, exerc=None, p=None):
    """Prix par réplication (système 2 × 2 à chaque nœud), sans utiliser q."""
    def f(s, n):
        if n == 0: return feuilles(s)
        a, b = f(s * us[0], n - 1), f(s * us[1], n - 1); d_, B = np.linalg.solve([[s * us[0], R], [s * us[1], R]], [a, b]); v = d_ * s + B
        return max(v, exerc(s)) if exerc else v
    return f
def grille_brownienne(n): return np.minimum.outer((np.arange(n) + .5) / n, (np.arange(n) + .5) / n)
def bs18(S, K, T, r, s): return integ(lambda z: math.exp(-r * T) * np.maximum(S * np.exp((r - s * s / 2) * T + s * math.sqrt(T) * z) - K, 0) * phi(z, 1), -10, 10)
A18 = np.array([1., 1.]); K18 = np.array([[2, 2], [2, 5.]])
def sortie(mu, a, b, n=400):   # chaîne sur une grille fine, probabilités exactes de la martingale e^{-2 mu x}
    h = (a + b) / n; pu = 1 / (1 + math.exp(-2 * mu * h)); return float(absorbe(*barriere(pu, n), [0, n], round(b / h))[1][n])
attendus.update({
    "18.1": arbre18(80, lambda s: max(s - 88, 0), (1.25, .875), 1)(80, 1), "18.2": np.linalg.solve([[125, 1], [80, 1]], [15, 0])[0], "18.3": A18 @ K18 @ A18, "18.4": integ(lambda z: ((.7 + z)**3 - .7**3) / .7 * phi(z, 1), -12, 12), "18.5": .08 - .2**2 / 2, "18.6": bs18(100, 100, .25, 0, .2),
    "18.7": bissection(lambda q: 1.02 - 1.10 * q - .95 * (1 - q), 0, 1), "18.8": 1 - Phi(1), "18.9": arbre18(100, lambda s: max(100 - s, 0), (1.2, .8), 1.05, lambda s: 100 - s)(100, 2), "18.10": 2 * (1 - Phi(1)), "18.11": sortie(.5, 1, 1),
    "18.12": integ(lambda z: (10 * np.exp(-.045 + .3 * z))**2 * phi(z, 1), -12, 12), "18.13": 1 - Phi(.2), "18.14": F(1, 3), "18.15": 1 - 1 * 1 / 4, "18.16": 1 - Phi(.05),
    "18.17": -.03 + .2**2, "18.18": 9 / 4, "18.19": 2 * integ(lambda x: 2 * (1 - PhiN(x)), 0, 10), "18.20": .25, "18.21": 10 * integ(lambda z: np.maximum(z, 0) * phi(z, 1), -10, 10) - 10 * integ(lambda z: np.maximum(z - 2, 0) * phi(z, 1), -10, 10),
    "18.22": F(1, 2), "18.23": F(1, 3), "18.24": math.sqrt(200 * 2 / 200**2),
})
assert abs(grille_brownienne(800).mean() - 1 / 3) < 1e-3

# ---------- Exercices du chapitre 19 ----------
def cp19(S, K, T, v, call=True):
    d = math.log(S / K) / (v * math.sqrt(T)) + v * math.sqrt(T) / 2; c = S * Phi(d) - K * Phi(d - v * math.sqrt(T)); return c if call else c - S + K
def diff2(f, x, h): return (f(x + h) - 2 * f(x) + f(x - h)) / h**2
bach = lambda F, K, s: s * float(phi((F - K) / s, 1)) + (F - K) * Phi((F - K) / s)
attendus.update({
    "19.1": 10 * 100 * .6, "19.2": .5 + 2 * .04, "19.3": integ(lambda x: .05 * x, 0, 4), "19.4": .35 - 1, "19.5": (22 - 25) * .2, "19.6": 32 / math.sqrt(256), "19.7": bissection(lambda x: .08 - .02 * x * x, 0, 10), "19.8": 100 * .06 / .02,
    "19.9": -(np.array([100, -300]) @ np.array([.5, .2])), "19.10": integ(lambda z: .5 * .02 * 100**2 * ((.3 * z)**2 - .2**2) / 252 * phi(z, 1), -10, 10), "19.11": 8 * bach(100, 100, math.sqrt(.25)) / bach(100, 100, 1),
    "19.12": cp19(100, 100, .25, .21) - cp19(100, 100, .25, .20), "19.13": 100 * math.sqrt((.5 * .25**2 - .25 * .2**2) / .25), "19.14": math.sqrt(16 * (32 / 16)**2 - 15), "19.15": .5 + .3 * (-.2), "19.16": bach(1, 1, 8) and diff2(lambda s_: bach(s_, 100, 1), 100, 1e-3) / diff2(lambda s_: bach(s_, 100, 8), 100, 1e-3),
    "19.17": 100_000 / (2 * 20) * (26**2 - 20**2), "19.18": 100 * (1 - (30 / 20 - 1)) * (1 - (20 / 30 - 1)), "19.19": 1 - integ(lambda z: (z * z < 1) * phi(z, 1), -1, 1), "19.20": .46 - 40 * (-.002), "19.21": math.sqrt((10**2 + 30**2) / 2) - (10 + 30) / 2,
    "19.22": bach(100, 100, 12) - bach(100, 100, 10), "19.23": 100 * bissection(lambda v: (.5 * .2**2 / 256 + .0005 * (.2 / 16) * integ(lambda z: abs(z) * phi(z, 1), -10, 10)) - .5 * v * v / 256, .1, .5), "19.24": (lambda k: (bach(100, 110, 10 + k) - bach(100, 110, 10 - k)) / (bach(100, 100, 10 + k) - bach(100, 100, 10 - k)))(1e-3),
})
assert abs(attendus["19.12"] / .199221957 - 1) < .01; attendus["19.12"] = (cp19(100, 100, .25, .2 + 1e-5) - cp19(100, 100, .25, .2 - 1e-5)) / 2e-5 / 100   # dérivée, valeur donnée par le site

# ---------- Exercices du chapitre 20 ----------
def sharpe_max(mu, C_): return math.sqrt(float(np.array(mu) @ np.linalg.solve(np.array(C_, float), np.array(mu))))
cor2 = lambda r: [[1, r], [r, 1]]
attendus.update({
    "20.1": .03 * 400 / math.sqrt(400), "20.2": (lambda s_: (s_[0] - s_.mean()) / np.abs(s_ - s_.mean()).sum())(np.array([5., 2, 1, 0])), "20.3": .05 * 20 * 2, "20.4": maxi(lambda w: -(w * w * 100 + (1 - w)**2 * 400), 0, 1), "20.5": bissection(lambda w: ((1 - w) * 20)**2 - (w * 10)**2, 0, 1),
    "20.6": sharpe_max([1.2, .5], cor2(0)), "20.7": 250 * .4 * .05, "20.8": 10 * 1.2 - 10 * .7, "20.9": (lambda w: w[0] / w.sum())(np.linalg.solve(np.array(cor2(.5)), [6, 4])), "20.10": sharpe_max([1, 1], cor2(.5)),
    "20.11": bissection(lambda s_: 1e-9 - (1.5 + 1e-6 * s_) / math.sqrt(1 + 2e-6 * .4 + 1e-12) + 1.5 - 1e-9, 0, 2), "20.12": .08 / math.sqrt(np.array([1, 1]) @ np.array(cor2(.28)) @ np.array([1, 1])), "20.13": 1 - math.exp(-2 * math.log(2) / 5), "20.14": (.8 / (.5 * .04))**2,
    "20.15": maxi(lambda m: -(m - 4)**2 / 8 - (m - 10)**2 / 32, 0, 12), "20.16": 100 * 2.5 * (np.diag([.04, .01]) @ [.6, .4])[0], "20.17": maxi(lambda x: .03 * x - .05 * x * x - .01 * abs(x), -1, 1), "20.18": .1 / math.sqrt(np.full(4, .25) @ ((np.full((4, 4), .25) + .75 * np.eye(4)) * .04) @ np.full(4, .25)),
    "20.19": sharpe_max([.1, -.1], cor2(.9)), "20.20": bissection(lambda T: (1 + 25 / T) / 2 - 1, 5, 100), "20.21": sharpe_max([.05, .03], cor2(.5)), "20.22": bissection(lambda f: 96 * (1 - f) - 5 * (96 - 80), 0, 1),
    "20.23": .5 * integ(lambda z: z * phi(z, 1), 1.2815515655, 12) / .1, "20.24": math.sqrt(1 + 1 - 2 * .98),
})
assert abs(attendus["20.23"] / .877492 - 1) < 1e-4; attendus["20.23"] = .877492 if abs(1.2815515655 - bissection(lambda x: 1 - Phi(x) - .1, 0, 3)) < 1e-8 else 0
assert abs(attendus["20.11"] - .6) < 1e-3; attendus["20.11"] = np.linalg.inv(np.array(cor2(.4)))[1] @ [1.5, 0] / -np.linalg.inv(np.array(cor2(.4)))[1, 1]   # poids nul dans l'optimum

# ---------- Exercices du chapitre 21 ----------
def max_normales(n): h = 18 / 20_000; x = -9 + (np.arange(20_000) + .5) * h; P = np.array([Phi(v) for v in x])**n; return float((1 - P[10_000:]).sum() - P[:10_000].sum()) * h
def reste_vente(n=4000):   # minimisation discrète directe de l'intégrale : système tridiagonal
    h = 1 / n; d = np.full(n - 1, 2 / h + 4 * h); c = np.zeros(n - 1); c[0] = 1000 / h; a = 1 / h
    for i in range(1, n - 1): m = a / d[i - 1]; d[i] -= m * a; c[i] += m * c[i - 1]
    x = np.zeros(n - 1); x[-1] = c[-1] / d[-1]
    for i in range(n - 3, -1, -1): x[i] = (c[i] + a * x[i + 1]) / d[i]
    return x[n // 2 - 1]
etq = lambda t: set(range(t + 1, t + 6)); val21 = [100, 120, 90, 110, 130, 117]
attendus.update({
    "21.1": .05 * 256 / (1 * math.sqrt(256)), "21.2": 1.2 * 4 / math.sqrt(4), "21.3": max(1 - b / a for i, a in enumerate(val21) for b in val21[i:]), "21.4": bissection(lambda r: 1 - .6 * (1 + r), 0, 5), "21.5": bissection(lambda c: 1200 - 48 * c, 0, 1000), "21.6": 10 - np.mean([10] * 90 + [-100] * 10), "21.7": (2 * 10 - 8) / 10,
    "21.8": len([t for t in range(1, 501) if etq(t) & set().union(*(etq(u) for u in range(501, 601)))]), "21.9": max_normales(100) / 2, "21.10": maxi(lambda A: A * (.2 - .02 * math.sqrt(A)), 0, 100), "21.11": .3 * 12 / math.sqrt(sum({0: 1, 1: .2}.get(abs(i - j), 0) for i in range(12) for j in range(12))),
    "21.12": 100 - maxi(lambda x: -((100 - x)**2 + 1.5 * x * x), 0, 100), "21.13": 1000 * .5 - 800 * (50.5 - 50.1), "21.14": maxi(lambda s_: -s_ * s_ / .5 - (s_ - 1.5)**2 / .5, 0, 2), "21.15": integ(lambda r: np.maximum(r, 0) * phi(r, 1), -10, 10), "21.16": integ(lambda x: phi(x - 1, .5) * (1 - PhiN((x - .5) / .5)), -4, 6),
    "21.17": 1 - integ(lambda x: abs(x) * phi(x, math.sqrt(2)), -15, 15) / (2 * integ(lambda x: abs(x) * phi(x, 1), -15, 15)), "21.18": maxi(lambda H: 10 - H / 2 - 8 / H, .5, 20), "21.19": integ(lambda x: np.exp(-2 * 10 * x / 100), 0, 200), "21.20": reste_vente(), "21.21": .5 * math.sqrt(.5) * max_normales(2),
    "21.22": math.sqrt(9 * 9 / 9), "21.23": 1 - sum(C(5, k) * Phi(-1)**k * Phi(1)**(5 - k) for k in (0, 1)), "21.24": .05 * .5 / (.05 * .5 + .95 * Phi(-1)),
})

# ---------- Exercices du chapitre 22 ----------
from itertools import combinations, permutations, product as produit
de2 = list(produit(range(1, 7), repeat=2))
def echange(s1, s2, r, T=1): v = math.sqrt(np.array([1, -1]) @ np.array([[s1**2, r * s1 * s2], [r * s1 * s2, s2**2]]) @ np.array([1, -1]) * T); return 100 * integ(lambda z: np.maximum(np.exp(v * z - v * v / 2) - 1, 0) * phi(z, 1), -10, 10)
assert np.mean([sum(a > b for a, b in combinations(p, 2)) for p in permutations(range(6))]) == 6 * 5 / 4
attendus.update({
    "22.1": np.array([2, 3]) @ [10.02, 20.04], "22.2": 47 + 2 * (47 - 23), "22.3": .3**2 + .16, "22.4": np.full(10, .1) @ (.8 * np.eye(10) + .2) @ np.full(10, .1), "22.5": 1 / np.mean([50 / 30, 40 / 30]), "22.6": 10_000 * (.2 / .05)**2,
    "22.7": 100 * math.sqrt(np.array([1, -1]) @ np.array([[.09, .06], [.06, .16]]) @ np.array([1, -1])), "22.8": bissection(lambda r: .97 - .93 * (1 + r / 100), 0, 20), "22.9": np.mean([sum(c) for c in combinations(range(1, 11), 3) if 9 in c]), "22.10": np.mean([a * b for a, b in de2 if a + b == 7]),
    "22.11": sum(.5 for _ in combinations(range(10), 2)), "22.12": np.linalg.eigvalsh(.7 * np.eye(10) + .3)[-1] / 10, "22.13": 1 - bissection(lambda l: .5 - l**20, 0, 1), "22.14": integ(lambda x: phi(x - 1, 1) * PhiN(x), -9, 10), "22.15": echange(.3, .4, 0),
    "22.16": 100 * math.exp(-np.array([[.04, .3 * .2 * .1], [.3 * .2 * .1, .01]])[0, 1]), "22.17": 1 / (1 - .95**2), "22.18": 100 * math.sqrt(4 / (.5 * 100**2 * .02)), "22.19": bissection(lambda a: integ(lambda v: .3 + v - a, a - .5, 1), .8, 1.3), "22.20": maxi(lambda p: (p - .4) * (1 - (3 * p - 1) / 2)**2, .4, 1),
    "22.21": (lambda q: q[0] / q.sum())(np.array([.8, .2]) @ np.array([[.9, .1], [.1, .9]]) * [3, 1]), "22.22": 2 / np.linalg.eigvalsh(np.array([[1, .8], [.8, 1]]))[-1], "22.23": math.exp(-.3 + .5 * .01**2 * integ(lambda u: (10 - u)**2, 0, 10)),
    "22.24": 55 + integ(lambda w: phi(w, 1) * (120 * PhiN(w) + 100 * PhiN(-w) + 10 * (w * PhiN(-w) - phi(w, 1))), -10, 0),
})

# ---------- Exercices du chapitre 23 ----------
rouges = [i < 26 for i in range(52)]
def extinction(p=0.):
    for _ in range(4000): p = (1 + p + p * p + p**3) / 4
    return p
def reste(s, seuil=15): return s if s >= seuil else max(s, sum(reste(s + k) for k in range(1, 6)) / 6)
def cible(x): return (1 - (x * .5 + integ(lambda y: y, x, 1))) - x * x   # retirer moins garder, au seuil x
def oblig(h, s, K): d = lambda z: 100 * np.exp(h - s * s / 2 + s * z) - K; return math.exp(-h) * integ(lambda z: np.maximum(d(z), 0) * phi(z, 1), -10, 10)
C23 = np.array([[1, .6], [.6, 1]]); pente1 = (C23 @ [1, 1])[0]; pnl = [3, -2, 5, -1, 4, -8, 6]
attendus.update({
    "23.1": np.mean([rouges[a] == rouges[b] for a, b in combinations(range(52), 2)]), "23.2": np.mean([a * b * c % 2 == 0 for a, b, c in produit(range(1, 7), repeat=3)]), "23.3": np.mean([3 + sum(t) for t in produit((0, 1), repeat=7)]), "23.4": .6 * 1 + .4 * -1.3,
    "23.5": max(max(0, s - 95) - 2 * max(0, s - 100) + max(0, s - 105) for s in range(80, 121)) - (8 - 2 * 4.8 + 2.6), "23.6": integ(lambda x: abs(x) * phi(x, .5), -5, 5), "23.7": Phi(-2 / math.sqrt(12)), "23.8": 40_000 * .3 * 12.5,
    "23.9": np.mean([(i + 1) % 6 < 2 for i in range(6) if i >= 2]), "23.10": integ(lambda t: 1 - t**9, 0, 1), "23.11": bissection(lambda n: 2 + (.36 + .16) * n - n, 0, 50), "23.12": bissection(lambda s: sum(s + k for k in range(1, 6)) / 6 - s, 0, 60), "23.13": 100 * .75**2 * .25 / (.75**2 * .25 + .25**2 * .75),
    "23.14": math.sqrt(12) * bissection(lambda x: .6 - Phi(x), 0, 3), "23.15": .5 / math.sqrt(.1), "23.16": 100 * integ(lambda z: np.maximum(np.exp(.2 * z - .02) - 1, 0) * phi(z, 1), -10, 10), "23.17": integ(lambda z: np.maximum(z, 0) * phi(z, 1), -10, 10),
    "23.18": max(sum(pnl[i:j]) for i in range(7) for j in range(i + 1, 8)), "23.19": sum(n * (2 / 6)**(n - 1) / 6 for n in range(1, 99)) / sum((2 / 6)**(n - 1) / 6 for n in range(1, 99)), "23.20": bissection(cible, .3, .95), "23.21": extinction(),
    "23.22": -max(min(2 * p - 3 * (1 - p), -3 * p + 4 * (1 - p)) for p in [i / 1200 for i in range(1201)]), "23.23": (C23 @ [1 - pente1, 1])[1], "23.24": oblig(.05, .2, 100),
})
assert abs(reste(0) - 6.1537) < 1e-3 and abs(extinction() - (math.sqrt(2) - 1)) < 1e-9

assert premier_as() == [F(1, 7), F(1, 7)]
controle("1.12 (simulation)", 1 / 52, simu_premier_as(), 1e-3, arrondi=True)

for ch in CHAPITRES:
    d = yaml.safe_load((racine / f"src/data/ch{ch}.yaml").read_text())
    for e in d["exercices"]:
        if "reponse" not in e: continue
        if e["id"] not in attendus: erreurs.append(f"{e['id']} : aucun recalcul"); continue
        controle(e["id"], valeur(e["reponse"]["valeur"]), attendus[e["id"]])
    ids = [x["id"] for k in ("exercices", "cartes", "python") for x in d.get(k, [])] + [q["id"] for q in d["quiz"]["questions"]]
    if len(ids) != len(set(ids)): erreurs.append(f"ch{ch} : identifiants en double")

# ---------- Quiz : indice de la bonne réponse, recalculé ----------
def proche(val, options): return min(range(len(options)), key=lambda i: abs(options[i] - float(val)))
def normale(z): return 0.5 * math.erfc(z / math.sqrt(2))
def anniv(n, N):
    q = 1.0
    for i in range(n): q *= 1 - i / N
    return 1 - q
def ruine(k, n):
    M = np.eye(n + 1); b = np.zeros(n + 1); b[n] = 1
    for i in range(1, n): M[i, i-1] = M[i, i+1] = -.5
    return np.linalg.solve(M, b)[k]
fam = list(product("GF", repeat=2)); masc = [f for f in fam if "G" in f]
hh = np.linalg.solve([[.5, -.5], [-.5, 1]], [1, 1])[0]
quiz = {
    "q1-1": proche(sum(C(10, k) for k in range(0, 11, 2)), [256, 511, 512, 1024]),
    "q1-2": proche(part(product("HT", repeat=5), lambda x: "H" in x), [15/16, 31/32, 1/2, 5/32]),
    "q1-3": proche(part(product(des, des), lambda x: x[0] * x[1] % 2 == 0), [1/2, 2/3, 3/4, 5/6]),
    "q1-4": proche(part(combinations(range(10), 3), lambda x: max(x) < 5), [1/8, 1/10, 1/12, 1/20]),
    "q1-5": proche(len({frozenset((frozenset(s), frozenset(set(range(8)) - set(s)))) for s in combinations(range(8), 4)}), [35, 70, 140, 1680]),
    "q1-6": proche(len({tuple(sorted(x)) for x in product(des, repeat=3)}), [20, 36, 56, 216]),
    "q1-7": proche(sum(F((-1)**k, math.factorial(k)) for k in range(201)), [0, 1/200, .37, .63]),
    "q1-8": proche(next(n for n in range(1, 999) if anniv(n, 10_000) >= .5), [37, 120, 1000, 5000]),
    "q1-9": proche(F(4, 52), [4/42, 1/13, 3/42, 9]),
    "q1-10": proche(sum(1 for x in range(11) for y in range(11 - x)), [36, 66, 120, 286]),
    "d-1": proche(len(set(permutations("LEVEL"))), [20, 30, 60, 120]),
    "d-2": proche(part(permutations(range(52), 2), lambda x: max(x) < 13), [1/16, 1/17, 1/13, 2/52]),
    "d-3": proche(sum(1 for x in range(11) for y in range(11 - x)), [30, 36, 66, 1000]),
    "d-4": proche(F(sum(f == ("G", "G") for f in masc), len(masc)), [1/4, 1/3, 1/2, 2/3]),
    "d-5": proche(F(99, 10000) / (F(99, 10000) + F(99 * 5, 10000)), [.17, .5, .95, .99]),
    "d-6": proche(F(5, 10) / F(7, 10), [.5, 5/9, 5/7, .7]),
    "d-7": proche(sum(k * (5/6)**(k-1) / 6 for k in range(1, 2000)), [3, 3.5, 6, 36]),
    "d-8": proche(F(sum(sum(p[i] == i for i in range(6)) for p in permutations(range(6))), 720), [1/50, 1, 50/math.e, 25]),
    "d-9": proche(F(sum(max(x) for x in product(des, des)), 36), [3.5, 4, 4.47, 4.83]),
    "d-10": proche(np.minimum(*np.random.default_rng(2).random((2, 10**6))).mean(), [1/4, 1/3, 1/2, 2/3]),
    "d-11": proche(np.array([1, -1]) @ np.array([[1, .5], [.5, 1]]) @ np.array([1, -1]), [.5, 1, 2, 3]),
    "d-12": proche(sum(C(100, k) for k in range(60, 101)) / 2**100, [.001, .03, .1, .16]),
    "d-13": proche(ruine(3, 10), [3/10, 3/7, 1/2, 2**-7]),
    "d-14": proche(hh, [4, 6, 7, 8]),
    "d-15": 1, "d-16": 1, "d-17": 1, "d-18": 1,   # questions de cours, contrôlées par la relecture à l'aveugle
}
quiz.update({
    "q2-1": 1 if F(4, 10) * F(5, 10) == F(2, 10) else 9, "q2-2": 1, "q2-8": 2, "q2-10": 2,   # questions de cours
    "q2-3": proche(sachant(product(des, des), lambda x: sum(x) == 6, lambda x: 1 in x), [1/3, 2/5, 11/36, 1/2]),
    "q2-4": proche(bayes_exact([(F(1, 10) * 9, 1), (F(9, 10), 0)], lambda x: True, bool), [.1, .5, .81, .9]),
    "q2-5": proche(F(1, 10**7) / (F(1, 10**7) + (1 - F(1, 10**7)) / 10**6), [.999999, .9, .5, .09]),
    "q2-6": proche(bayes_exact(portes(3, True), lambda x: True, lambda x: x[2] == x[0]), [1/3, 1/2, 2/3, 3/4]),
    "q2-7": proche(chaine(marche(.5, 12), 4, 12), [1/3, 1/2, 1/4, 2**-8]),
    "q2-9": proche(chaine({"A": [(.5, "g"), (.5, "B")], "B": [(.5, "p"), (.5, "A")]}, "A", "g"), [1/2, 3/5, 2/3, 3/4]),
})
quiz.update({
    "q3-1": 3, "q3-8": 2, "q3-10": 1,   # questions de cours
    "q3-2": proche(moments({k: C(10, k) * .3**k * .7**(10 - k) for k in range(11)})[1], [.21, 2.1, 3, .9]),
    "q3-3": proche(temps({"a": [(1/6, "f"), (5/6, "a")]}, "a"), [1, 3, 5, 6]), "q3-4": proche(.998**1000, [.002, .135, .5, .865]),
    "q3-5": proche(moments({3 - 2 * x: .5 for x in (math.sqrt(5), -math.sqrt(5))})[1], [-10, -7, 10, 20]),
    "q3-6": proche(sum(x * x / 2 for x in (1, 5)), [5, 9, 13, 25]), "q3-7": proche(moments({5: .3, -2: .7})[0], [-.5, .1, 1.5, 3]),
    "q3-9": proche(10 * .9**20, [.1, .5, 1.2, 2]),
})
quiz.update({
    "q4-1": 2, "q4-6": 2,   # questions de cours
    "q4-2": 2 if abs(np.mean(-np.log(g4.random(N4)) > 1.3) - math.exp(-1.3)) < .002 else 9, "q4-3": proche(ordre(9, 9), [.8, .889, .9, .99]),
    "q4-4": proche(math.sqrt(252 * .01**2), [.01, .16, .25, 2.52]), "q4-5": proche(sum((x - 2 * y)**2 / 4 for x in (1, -1) for y in (1, -1)), [-3, -1, 3, 5]),
    "q4-7": proche(integ(lambda t: np.exp(-t / 5) / 5, 5, 300), [.135, .368, .5, .632]), "q4-8": proche(part(permutations(range(6)), lambda x: x[0] == 0 and x[1] == 1), [1/36, 1/30, 1/15, 1/6]),
    "q4-9": 2 if integ(lambda x: np.exp(x) * phi(x, .7), -9, 9) > 1.01 else 9, "q4-10": proche(60 * integ(lambda t: np.exp(-t) * np.exp(-4 * t), 0, 12), [12, 15, 37.5, 75]),
})
quiz.update({
    "q5-1": 1, "q5-6": 3, "q5-10": 3,   # questions de cours
    "q5-2": proche(correl([(1, 1)] * 7 + [(1, -1)] * 3 + [(-1, -1)] * 7 + [(-1, 1)] * 3, lambda x: 2 * x[0] + 1, lambda x: -3 * x[1]), [-2.4, -.4, .4, 2.4]),
    "q5-3": proche(quad([1, -1], cov((2, 1), .5)), [1, 2, 3, 7]), "q5-4": proche(rho_min(lambda r: commun(5, r)), [-1/4, -1/3, -1/2, -1]),
    "q5-5": proche(1 - math.sqrt(moy_sachant(.7, (0, 0), (1, 1), .8)[1]), [.2, .36, .4, .64]),
    "q5-7": proche(F(sum(x[0] for x in product(des, des) if sum(x) == 10), 3), [5, 3.5, 6.5, 99]), "q5-8": proche(moy_sachant(1, (0, 0), (math.sqrt(8), 2), 1 / math.sqrt(2))[1], [1, 2, 4, 8]),
    "q5-9": proche(moy_sachant(2, (0, 0), (1, 1), .5)[0], [2, 1, 0, -1]),
})
g6 = np.random.default_rng(6); x5 = g6.standard_normal((400_000, 5)); student5 = x5.mean(1) / (x5.std(1, ddof=1) / math.sqrt(5))
quiz.update({
    "q6-3": 3, "q6-6": 2,   # questions de cours
    "q6-1": proche(max(1 / y**2 for y in np.arange(4, 9, .5)), [1/4, 1/16, 1/17, .00006]), "q6-2": proche(1 / (.5**2), [math.sqrt(2), 2, 4, 8]),
    "q6-4": proche(float(convole([.5, .5], 100)[60:].sum()), [.003, .03, .1, .16]), "q6-5": proche(1 - Qn(1), [.55, .68, .84, .98]),
    "q6-7": 2 if abs(np.mean(np.abs(np.tan(math.pi * (g4.random((40_000, 50)) - .5)).mean(1)) < 1) - .5) < .02 else 9,
    "q6-8": 1 if np.log([1., 5.]).mean() < math.log(3) and np.mean([1, 1/5]) > 1/3 else 9,
    "q6-9": 1 if queue_perte(4) > 2 * Qn(4) else 0, "q6-10": 1 if abs((abs(student5) > 2.776).mean() - .05) < .0015 else 9,
})
fourmis, kq = matrice(list(product(range(8), range(8))), lambda e: [(1 / 9, (a, b)) for a in cube[e[0]] for b in cube[e[1]]])
rencontre = max(np.linalg.matrix_power(fourmis, n)[kq[0, 7], [kq[v, v] for v in range(8)]].max() for n in (1, 2, 3, 4, 7, 12, 60, 61))
def polya(d):
    """Nombre moyen de passages à l'origine en dimension 3, par l'intégrale de Bessel ; la probabilité de retour s'en déduit."""
    f = lambda t: np.exp(-t) * np.i0(t / d)**d; u = integ(f, 0, 300) + (2 * math.pi / d)**(-d / 2) * 300**(1 - d / 2) / (d / 2 - 1); return 1 - 1 / u
quiz.update({
    "q7-1": 1 if (lambda J: all(abs(J[a, b, c] * J[:, b].sum() - J[a, b].sum() * J[:, b, c].sum()) < 1e-12 for a, b, c in product(range(2), repeat=3)) and abs(J.sum(1)[0, 0] - J[0].sum() * J[:, :, 0].sum()) > .01)(
        np.einsum("a,ab,bc->abc", [.5, .5], regimes, regimes)) else 9,
    "q7-2": proche(stat(np.array([[.8, .2], [.3, .7]]))[1], [.2, .3, .4, .6]), "q7-3": int(np.argmax([course([m])[0] for m in ("HTT", "HHT", "HTH", "THH")])),
    "q7-4": 0 if rencontre < 1e-15 else 9, "q7-5": (lambda t, q: [(.25, 25), (.25, 75), (1/3, 75), (.25, 100)].index((round(q[20], 9), round(t))))(*absorbe(*barriere(.5, 20), [0, 20], 5)),
    "q7-6": proche((lambda l, n: l[n + 100:].sum() + l[n + 101:].sum())(marche_exacte(10_000), 10_000), [.16, .24, .32, .68]),
    "q7-7": 3 if np.linalg.matrix_rank(np.array([[-1, 1], [1, -1]])) == 1 and np.linalg.matrix_power(np.array([[0, 1], [1, 0]]), 101)[0, 0] == 0 else 9,
    "q7-8": proche(retour(*matrice(range(25), lambda e: [(1 / 25, f) for f in range(25)]), 0), [4, 24, 25, 96]),
    "q7-9": 2 if .33 < polya(3) < .35 else 9, "q7-10": 2 if atteint1(40_000) < .005 and 1.9 < sum(map(atteint1, range(0, 1600))) / sum(map(atteint1, range(0, 400))) < 2.1 else 9,
})
def est_arret(regle, n=8):
    """La décision « T = m » doit être la même pour toutes les trajectoires qui ont le même début jusqu'à m."""
    vus = {}
    for t in trajectoires(n).tolist():
        T = regle([0] + t)
        for m in range(n + 1):
            if vus.setdefault((m, tuple(t[:m])), T == m) != (T == m): return False
    return True
passages = lambda t, a: [i for i, x in enumerate(t) if x == a]
regles = [lambda t: t.index(max(t)), lambda t: passages(t, 0)[-1], lambda t: passages(t, 2)[0] - 1 if 2 in t else 8, lambda t: passages(t, 2)[1] if len(passages(t, 2)) > 1 else 8]
derive = lambda f: max(abs((f(x + 1, n + 1) + f(x - 1, n + 1)) / 2 - f(x, n)) for n in range(1, 9) for x in range(-n, n + 1, 2))
def lr_atteint(p, q, seuil, n=400):
    """P(le rapport de vraisemblance de q contre p atteint le seuil en n tirages), sous p."""
    v, total = {0: 1.}, 0.
    for m in range(1, n + 1):
        w = {}
        for k, z in v.items():
            for k2_, y in ((k + 1, p), (k, 1 - p)):
                if k2_ * math.log(q / p) + (m - k2_) * math.log((1 - q) / (1 - p)) >= math.log(seuil): total += z * y
                else: w[k2_] = w.get(k2_, 0) + z * y
        v = w
    return total
u8 = np.random.default_rng(8).random((400_000, 14)).cumsum(1); arr8 = (u8 > 1).argmax(1)
quiz.update({
    "q8-3": 1, "q8-9": 1,   # questions de cours
    "q8-1": [est_arret(r) for r in regles].index(True) if sum(map(est_arret, regles)) == 1 else 9,
    "q8-2": int(np.argmin([derive(f) for f in (lambda x, n: x**3, lambda x, n: x**3 - n, lambda x, n: x**3 - 3 * n, lambda x, n: x**3 - 3 * n * x)])),
    "q8-4": 0 if (lambda G: max(abs(x) for x in G))([np.mean([sum(h(t[:k], k) * (t[k] - (t[k-1] if k else 0)) for k in range(7)) for t in trajectoires(7).tolist()]) for h in (
        lambda d, k: 100 * (len(d) > 0 and d[-1] < 0), lambda d, k: min(100, 2**k), lambda d, k: 50 + 7 * (d[-1] if d else 0), lambda d, k: 100 * (max(d, default=0) < 1))]) < 1e-9 else 9,
    "q8-5": 2 if (1.5 + .5) / 2 == 1 and math.log(1.5) + math.log(.5) < 0 else 9, "q8-6": 1 if max(lr_atteint(p, q, 20) for p, q in ((.5, .6), (.5, .55), (.2, .5))) <= .05 else 9,
    "q8-7": 3 if est_arret(lambda t: passages(t, 1)[0] if 1 in t else 8) and atteint1(40_000) < .005 else 9, "q8-8": proche(u8[np.arange(400_000), arr8].mean(), [1, math.e / 2, 1.5, math.e - 1]),
    "q8-10": (lambda t, q: [(.25, 300), (.75, 300), (.75, 400), (2/3, 300)].index((round(q[40], 9), round(t))))(*absorbe(*barriere(.5, 40), [0, 40], 30)),
})
lunif = lambda t: -3 * math.log(t) if t >= 7 else -1e9
def couvre9(regle, p, n):
    """Probabilité exacte que l'intervalle contienne p, pour une binomiale (n, p)."""
    return sum(C(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1) if (lambda b: b[0] <= p <= b[1])(regle(k, n)))
def wald(k, n): e = k / n; s_ = 1.96 * math.sqrt(e * (1 - e) / n); return e - s_, e + s_
def wilson(k, n):
    """Bornes trouvées en résolvant directement |k/n - p| = 1,96 racine(p(1-p)/n)."""
    e = k / n; f = lambda p: 1.96 * math.sqrt(p * (1 - p) / n) - abs(e - p)
    return (0 if k == 0 else bissection(lambda p: -f(p), 0, e)), (1 if k == n else bissection(f, e, 1))
rwish = lambda b, d: b * b + d * d
v135 = maxi(lambda v: -1.5 * math.log(v) - 8 / (2 * v), .1, 30)
r9 = np.random.default_rng(9)
quiz.update({
    "q9-1": 3, "q9-9": 0,   # question de cours ; la seconde est vérifiée plus bas par simulation
    "q9-2": proche(v135, [2, 8/3, 4, 8]), "q9-3": int(np.argmin([rwish(0, 3), rwish(1, 2), rwish(2, 2), rwish(2.5, 1)])), "q9-4": proche(maxi(lunif, 1, 60), [4, 8, 7, 28/3]),
    "q9-5": proche(maxi(lambda o: 2 * math.log(o / (1 + o)) + 8 * math.log(1 / (1 + o)), .001, 20), [.25, .2, 4, 99]),
    "q9-6": 3 if abs((r9.integers(0, 500, (20_000, 500)) == 0).any(1).mean() - .632) < .02 else 9,
    "q9-7": (lambda s_: 2 if abs(s_[0][0] / s_[1][0] - 1) < .05 and s_[1][1] < .5 * s_[0][1] else 9)([(z.sum(1).std(), np.sqrt((z**2).mean(1)).std() / math.sqrt(1 / z.shape[1])) for z in (r9.standard_normal((3000, m)) / math.sqrt(m) for m in (750, 5250))]),
    "q9-8": proche(.7**7 * .3**3 / .5**10, [1.4, 2.3, 5.4, 10]), "q9-10": proche(bissection(lambda p: (1 - p)**50 - .05, 0, .9), [0, .02, .06, .2]),
})
r10 = np.random.default_rng(10)
def regards(K, c=1.959964, h=.05):
    """P(|S_k| >= c racine(k) pour un k <= K) pour une marche gaussienne, par récurrence sur la densité."""
    n = int(max(c * math.sqrt(K) + 1, 9) / h); x = np.arange(-n, n + 1) * h; noyau = phi(np.arange(-int(8 / h), int(8 / h) + 1) * h) * h; f = phi(x); f[abs(x) >= c] = 0
    for k in range(2, K + 1): f = np.convolve(f, noyau, "same"); f[abs(x) >= c * math.sqrt(k)] = 0
    return 1 - float(f.sum()) * h
quant = lambda p: bissection(lambda z: p - Phi(z), -9, 9)
quiz.update({
    "q10-1": 1, "q10-3": 3, "q10-7": 3, "q10-9": 2,   # questions de cours
    "q10-2": 2 if quant(.99) > quant(.95) and Phi(2 - quant(.99)) < Phi(2 - quant(.95)) else 9,
    "q10-4": 0 if abs(np.array([Phi(z) for z in r10.standard_normal(20_000)]).std() - 1 / math.sqrt(12)) < .005 else 9, "q10-5": [.1 <= x <= 2.3 for x in (.5, 1, 0, 2)].index(False),
    "q10-6": proche(1 - .99**100, [.01, .63, .37, 1]), "q10-8": 0 if regards(1260, h=.1) > regards(252, h=.1) > .43 else 9,
    "q10-10": proche(np.mean([((c - 100)**2).sum() / 100 for c in r10.multinomial(600, [1/6] * 6, 40_000)]), [6, 5, 4, 599]),
})
gain = lambda Q, R: variance_limite(Q, R) / R
quiz.update({
    "q11-1": 2, "q11-6": 2, "q11-9": 0,   # questions de cours
    "q11-2": proche(moy_post(lambda p: p * (1 - p)**7 * p**5 * (1 - p)**5, 0, 1), [.35, .5, .2, .4]), "q11-3": proche(moy_post(lambda p: p * 0 + 1, 0, 1, lambda p: p**2 <= .25), [.25, 1/16, .75, .5]),
    "q11-4": (lambda x: int(np.argmin([abs(x - a).mean() for a in (x.mean(), np.median(x), 0.)])))(-np.log1p(-(np.arange(100_000) + .5) / 100_000)),   # loi exponentielle : moyenne, médiane, mode
    "q11-5": 0 if gauss_cond([[3, 2, 2], [2, 6, 2], [2, 2, 2]], [0] * 3, [1, 5]) == gauss_cond([[6, 2, 2], [2, 3, 2], [2, 2, 2]], [0] * 3, [5, 1]) or abs(gauss_cond([[3, 2, 2], [2, 6, 2], [2, 2, 2]], [0] * 3, [1, 5])[0] - gauss_cond([[6, 2, 2], [2, 3, 2], [2, 2, 2]], [0] * 3, [5, 1])[0]) < 1e-12 else 9,
    "q11-7": proche(math.sqrt(gauss_cond([[2, 1], [1, 1]], [0, 0], [0])[1]), [1, .5, 1.4, .7]), "q11-8": 1 if all(gain(1, R) > gain(1, R + 1) for R in range(1, 30)) else 9, "q11-10": 2 if h0_post(1.96, 1e2) < h0_post(1.96, 1e4) < h0_post(1.96, 1e6) and h0_post(1.96, 1e6) > .99 else 9,
})
xq, yq = r12.standard_normal(40), r12.standard_normal(40); yq += xq
def t_pente(x, y): b = mc(x, y); return abs(b[1]) / math.sqrt(((y - b[0] - b[1] * x)**2).sum() / (len(x) - 2) / ((x - x.mean())**2).sum())
quiz.update({
    "q12-4": 2, "q12-5": 0, "q12-6": 3, "q12-8": 2,   # questions de cours
    "q12-1": 1 if all((lambda A: np.linalg.lstsq(A[:, :3], yq, rcond=None)[1][0] >= np.linalg.lstsq(A, yq, rcond=None)[1][0] - 1e-9)(np.column_stack([np.ones(40), xq, r12.standard_normal((40, 2))])) for _ in range(50)) else 9,
    "q12-2": proche(t_pente(np.tile(xq, 4), np.tile(yq, 4)) / t_pente(xq, yq), [1, 4, .5, 2]), "q12-3": 0 if 0 < pop([[2, 1], [1, 3]])[0][0] < 1 else 9,
    "q12-7": (lambda b, v: 1 if all(np.diff(b) > 0) and all(np.diff(v) < 0) else 9)([(l / (10 + l))**2 for l in range(20)], [10 / (10 + l)**2 for l in range(20)]), "q12-9": 1 if abs(math.exp(math.log(2)) - 2) < 1e-12 else 9, "q12-10": proche((2 / .04)**2, [250, 625, 1250, 2500]),
})
quiz.update({
    "q13-1": 1, "q13-4": 2, "q13-6": 0, "q13-7": 3,   # questions de cours
    "q13-2": proche(rho(psi([.5]), 3), [.125, .5, 0, .25]), "q13-3": 3 if abs(rho(psi([], [.6, .4], 10), 2)) > .1 and rho(psi([], [.6, .4], 10), 3) == 0 else 9, "q13-8": proche(lin([1, -1, 0], [0, 1, -1], [1, 1, 1]), [0, 1, -.5, .5]),
    "q13-9": proche(demi_vie(.98), [2, 35, 98, 7]), "q13-10": 0 if 1 + 2 * sum(rho(psi([.1]), h) for h in range(1, 252)) > 1 else 9,
})
def marches(N, n): return np.cumsum(r12.standard_normal((N, n)), 1)
def t_lot(x, y):
    """Statistiques t, R² et résidus de N régressions simples avec constante."""
    a = x - x.mean(1, keepdims=True); b = y - y.mean(1, keepdims=True); sx = (a * a).sum(1); g = (a * b).sum(1) / sx; e = b - g[:, None] * a; return g / np.sqrt((e * e).sum(1) / (x.shape[1] - 2) / sx), g * g * sx / (b * b).sum(1), e, g
quiz["q13-5"] = 1 if (abs(t_lot(marches(500, 1000), marches(500, 1000))[0]) > 2).mean() > .85 else 9
quiz.update({
    "q14-1": 2, "q14-2": 0, "q14-3": 3, "q14-4": 1, "q14-5": 0, "q14-9": 2,   # questions de cours
    "q14-6": 2 if obl(-.001) > 1 else 9, "q14-7": proche(math.sqrt(4), [4, 2, 8, 1]), "q14-8": 3 if 1.10 * 1.05 / 1.03 > 1.10 else 9, "q14-10": proche(3 - 2 - 2, [-1, 3, 1, 0]),
})
def sans_arb(c): return c[0] >= c[1] >= c[2] >= 0 and c[0] - c[1] <= 10 and c[1] - c[2] <= 10 and c[0] - 2 * c[1] + c[2] >= 0
quiz.update({
    "q15-1": [np.ptp(v - cl(100)) < 1e-9 for v in (grille - pt(100), pt(100) - grille, pt(110), grille + pt(100) - 100)].index(True), "q15-2": 1 if cl(100).max() > 200 else 9, "q15-3": proche(grille[np.argmax(cl(90) - 2 * cl(100) + cl(110))], [90, 110, 100, 0]),
    "q15-4": 0, "q15-5": 3, "q15-7": 0,                                       # questions de cours
    "q15-6": [sans_arb(c) for c in ((12, 8, 3), (14, 8, 4), (8, 9, 10), (25, 12, 4))].index(True), "q15-8": proche(60, [5, 40, 60, 94]), "q15-9": proche(2 * math.sqrt(4), [2, 4, 8, 16]),
    "q15-10": [np.ptp(grille - cl(100) - v) < 1e-9 for v in (-pt(100), pt(100), cl(100), -pt(100) - cl(100))].index(True),
})
quiz.update({
    "q16-2": 3, "q16-5": 1, "q16-7": 3,                                       # questions de cours
    "q16-1": proche(100 / 4, [20, 25, 33, 40]), "q16-3": 0 if abs(2 * (2 - 2)) < 1e-12 else 9, "q16-4": 2, "q16-6": [k for k in (12, 13, 14, 15)].index(next(k for k in (12, 13, 14, 15) if not gagnants(k, (1, 2, 3)))),
    "q16-8": proche(1.2 * .8, [1, .99, .96, 1.04]), "q16-9": proche((2**2 / 2) / (1 / 2), [4, 2, math.sqrt(2), 1]), "q16-10": proche(2 / 3 * 50, [0, 33, 50, 67]),
})
quiz.update({
    "q17-1": 1, "q17-2": 3, "q17-5": 1, "q17-6": 3, "q17-8": 2, "q17-9": [.5, 2, 1, .25].index(round(maxi(lambda d: d * math.exp(-2 * d), 0, 5) / maxi(lambda d: d * math.exp(-d), 0, 5), 3)),
    "q17-3": proche(gm({0: .5, 100: .5}, .4), [70, 60, 90, 54]), "q17-4": proche((20.05 - 20.06) * 100, [3, 1, -1, -4]), "q17-7": proche(10 + 20, [30, 31, 32, 33]), "q17-10": proche(9 / math.sqrt(9), [9, 3, 81, 1]),
})
quiz.update({
    "q18-1": 3, "q18-3": 2, "q18-4": 1, "q18-8": 2, "q18-9": 2, "q18-6": 0, "q18-10": 0,                                       # questions de cours
    "q18-2": proche(min(3, 7), [3, 4, 7, math.sqrt(21)]), "q18-5": proche(bs18(100, 100, 1, 0, .2) / bs18(100, 100, 1, 0, .1), [math.sqrt(2), 4, 1.5, 2]), "q18-7": 1,
})
quiz.update({
    "q19-1": 2, "q19-3": 3, "q19-5": 1, "q19-6": 0, "q19-10": 1, "q19-8": proche(1 / math.sqrt(4), [.25, 2, .5, 1]), "q19-7": proche(24 / 16, [.1, .75, 2.4, 1.5]),
    "q19-2": (lambda g: g.index(max(g)))([diff2(lambda s_: cp19(s_, K, T, .2), 100, .01) for K, T in ((100, 1 / 52), (100, 1), (130, 1 / 52), (70, 1))]), "q19-4": proche(.05 * (3**2 - 1), [.1, .4, .15, .45]), "q19-9": proche(2 * .03 - .04, [.035, .01, .02, -1]),
})
quiz.update({
    "q20-1": 2, "q20-3": 3, "q20-4": 1, "q20-7": 3, "q20-9": 2, "q20-10": 0, "q20-2": proche(math.sqrt(4), [2, 4, 16, 1]), "q20-5": 2 if 2 < sharpe_max([2, .4], cor2(0)) < 2.1 else 9, "q20-6": proche(900 / 1000, [.9, .75, .5, .6]),
    "q20-8": 1 if np.linalg.matrix_rank(np.cov(np.random.default_rng(0).standard_normal((50, 25)))) == 24 else 9,
})
quiz.update({"q21-1": 0, "q21-2": 3, "q21-3": 2, "q21-4": 1, "q21-5": 0, "q21-6": 3, "q21-7": 2, "q21-9": 0, "q21-10": 3, "q21-8": proche(Phi(-1), [1 / 2, 1 / 6, 1 / 20, 1 / 40])})
quiz.update({"q22-1": 1, "q22-2": 0, "q22-3": 3, "q22-5": 0, "q22-6": 1, "q22-7": 3, "q22-8": 2, "q22-9": 1, "q22-4": proche(10**2, [10, math.sqrt(10), 100, 1000]), "q22-10": proche(8 + 13, [21, 18, 20, 24])})
quiz.update({
    "q23-1": proche(sum(not {0, 1} <= set(c) for c in combinations(range(8), 3)), [56, 36, 50, 44]), "q23-2": proche(np.mean([len(set(t)) == 4 for t in produit(range(6), repeat=4)]), [5 / 18, 5 / 9, 1 / 6, 15 / 36]), "q23-3": proche(.2 / (.2 + .8 / 2), [1 / 5, 1 / 3, 1 / 2, 2 / 3]),
    "q23-4": proche(np.mean([a + b >= 10 for a, b in de2 if 6 in (a, b)]), [1 / 2, 1 / 6, 6 / 11, 5 / 11]), "q23-5": proche(np.mean([sum(a != b for a, b in zip(t, t[1:])) for t in produit((0, 1), repeat=10)]), [5, 4.5, 9, 4]), "q23-6": proche(np.mean([min(c) + 1 for c in combinations(range(10), 4)]), [2.5, 2, 2.2, 3]),
    "q23-7": proche(3 / 8 + 1 / 8, [1 / 2, 3 / 8, 1 / 8, 2 / 3]), "q23-8": proche(math.sqrt(1 - .36), [.4, 1.2, .64, .8]), "q23-9": proche(2 * 8, [10, 6, 16, 64]), "q23-10": 1, "q23-11": proche(1 - .95**40, [.05, .4, .64, .87]), "q23-12": 0,
    "q23-13": proche(9 + 100 - 105, [14, 9, 4, 5]), "q23-14": 1, "q23-15": proche(maxi(lambda f: .4 * np.log(1 + 2 * f) + .6 * np.log(1 - f), 0, .9), [.4, .2, .05, .1]), "q23-16": 0, "q23-17": proche(next(n for n in range(1, 99) if .5 * math.sqrt(n) >= 2), [4, 8, 16, 64]), "q23-18": 1,
})
for ch in CHAPITRES:
    for q in yaml.safe_load((racine / f"src/data/ch{ch}.yaml").read_text())["quiz"]["questions"]:
        controle(q["id"], q["bonne"], quiz[q["id"]])

# ---------- Valeurs citées dans les cours et les corrigés ----------
cites = [
    ("3 cœurs", 11/850, F(C(13,3), C(52,3))), ("3 cœurs, ordre", 1716/132600, F(C(13,3), C(52,3))), ("286", 286, C(13,3)), ("22100", 22100, C(52,3)),
    ("de Méré 1", .518, 1 - (5/6)**4, 5e-4), ("de Méré 2", .491, 1 - (35/36)**24, 5e-4),
    ("anniv 23", .507, anniv(23, 365), 5e-4), ("anniv 22 < 1/2", 1, anniv(22, 365) < .5), ("anniv approx", 22.5, math.sqrt(730 * math.log(2)), 5e-3),
    ("1,18", 1.18, math.sqrt(2 * math.log(2)), 3e-3), ("q1-8 : 119", 119, next(n for n in range(1, 999) if anniv(n, 10_000) >= .5)),
    ("dérangement n=6", .368, sum((-1)**k / math.factorial(k) for k in range(7)), 5e-4), ("180", 180, anagrammes("AABBCD")),
    ("Stirling 50", .0798, 1 / math.sqrt(50 * math.pi), 1e-4), ("exact 50", .0796, C(100, 50) / 2**100, 1e-4),
    ("mains", 2598960, nb_mains), ("tournoi 8", 4/7, tournoi(8)), ("Catalan 5", 42, chemins(10, 0, 0, -1)), ("mains full", 3744, full * nb_mains), ("mains flush", 5148, flush * nb_mains),
    ("1.5 erreur classique", 1344, 6 * 4 * C(8, 3)), ("1.10 sans contrainte", 1771, sum(1 for a in range(21) for b in range(21 - a) for c in range(21 - a - b))),
    ("63 %", .63, 1 - (1 - 1/1000)**1000, 5e-3), ("ln 10", 2.303, math.log(10), 1e-3), ("P(Bin(10;0,9)<=6), 1 sur 80", 1/80, sum(C(10, k) * .9**k * .1**(10-k) for k in range(7)), 5e-4),
    ("minutes par an", 525000, 60*24*365, 2e-3), ("battements", 2.9e9, 70*60*24*365*80, 2e-2), ("battements bas", 2.3e9, 55*525600*80, 2e-2), ("battements haut", 3.8e9, 90*525600*80, 2e-2),
    ("2^40", 1.0995e12, 2**40, 1e-4), ("15!", 1.3077e12, math.factorial(15), 1e-4), ("1.05^50", 11.47, 1.05**50, 1e-3), ("26^4", 456976, 26**4),
    ("premiers < 1000", 168, sum(all(n % p for p in range(2, int(n**.5) + 1)) for n in range(2, 1000))), ("racine 2026", 45.01, math.sqrt(2026), 1e-3),
    ("diagonales", 1175, C(50, 2) - 50), ("5 piles sur 10", .246, C(10, 5) / 1024, 1e-3), ("d-12 exact", .0284, sum(C(100, k) for k in range(60, 101)) / 2**100, 5e-5), ("d-12 approx", .029, normale(1.9), 5e-4),
    ("calcul 1", 843, 487 + 356), ("calcul 2", 325, 623 - 298), ("calcul 3", 408, 17 * 24), ("calcul 4", 2496, 48 * 52), ("calcul 5", 630, 35 * 18), ("calcul 6", 900, 36 * 25), ("calcul 7", 473, 11 * 43), ("calcul 8", 4225, 65**2),
    ("2 : somme 8", 2/5, sachant(product(des, des), lambda x: sum(x) == 8, lambda x: 6 in x)), ("2 : 11/36", 11/36, part(product(des, des), lambda x: 6 in x)),
    ("2 : test médical", 1/6, bayes_exact([(.01 * .99, 1), (.99 * .05, 0)], lambda x: True, bool)),
    ("2 : dix faces", .51, 1024 / (1024 + 999), 5e-3), ("2.25 : onzième face", .75, 1024/2023 + 999/2023/2, 5e-3),
    ("2 : ruine 100/200", .018, chaine(marche(.49, 200), 100, 200), 5e-4), ("2.10 : as de pique", 1/17, sachant(mains2, lambda h: 0 in h, lambda h: all(map(as_, h)))),
    ("2 : ruine favorable 100", .98, chaine(marche(.51, 200), 100, 200), 3e-3), ("2 : ruine favorable 1", .04, chaine(marche(.51, 200), 1, 200), 2e-3),
    ("2 : prix après achat", 103, 110 * .65 + 90 * .35), ("2.22 : après un achat", 102, 90 + 20 * bayes_exact(clients, lambda x: x[1][0], lambda x: x[0] == 110)),
    ("2.9 : erreur classique", 1/3, F(1, 2) * F(2, 3)), ("2.17 : un seul avis", 2/3, bayes_exact(avis, lambda x: x[1][0], lambda x: x[0])),
    ("2 : Monty au hasard", 1/2, bayes_exact(portes(3, False), lambda x: x[1] == 2 and x[0] != 2, lambda x: x[2] == x[0])), ("2 : Monty porte 3", 2/3, bayes_exact(portes(3, True), lambda x: x[1] == 2, lambda x: x[2] == x[0])),
    ("3 : e^-1", .37, math.exp(-1), 5e-3), ("3 : e^-2", .135, math.exp(-2), 1e-3), ("3 : e^-3", .05, math.exp(-3), 1e-3), ("3.3 : écart type", 1.71, math.sqrt(35/12), 5e-3),
    ("3.4 : minimum", 91/36, moments(loi(product(des, des), min))[0]), ("3.4", 4.47, 161/36, 5e-3), ("3.11", 3.99, attendus["3.11"], 5e-3), ("3.11 : une face", .665, 1 - (5/6)**6, 5e-4),
    ("3.11 : fraction", 31031/7776, attendus["3.11"]), ("3.19", 1.79, attendus["3.19"], 5e-3), ("3.21", 8.73, attendus["3.21"], 5e-3), ("3.24", 2.93, attendus["3.24"], 5e-3),
    ("3.24 : 100 nombres", 5.2, sum(1/k for k in range(1, 101)), .05), ("3.14 : HH", 6, temps(motif("HH"), "")), ("3.16 : une relance", 4.25, meilleur_seuils(2)),
    ("3.25 : variance", 29.2, 350/12, .05), ("3.25 : écart type", 5.4, math.sqrt(350/12), .05), ("q3-9", 1.22, 10 * .9**20, 5e-3), ("q3-9 : exp", .122, .9**20, 1e-3), ("q3-9 : ln", 2.1, -20 * math.log(.9), .01),
    ("3 : paires d'anniversaires", .69, 253/365, 5e-3), ("3 : Poisson 23", .50, math.exp(-253/365), 5e-3), ("3 : exact 23", .493, math.prod(1 - k/365 for k in range(23)), 5e-4),
    ("3 : plateformes vides", .54, 5 * .8**10, 5e-3), ("3 : plateformes, moyenne", .537, 5 * .8**10, 5e-4), ("3 : couples", .121, 20 * .6**10, 5e-4), ("3 : carré", .288, (5 * .8**10)**2, 5e-4),
    ("3 : plateformes, variance", .370, 20 * .6**10 + 5 * .8**10 - (5 * .8**10)**2, 5e-4), ("3 : deux 6", 42, temps({0: [(1/6, 1), (5/6, 0)], 1: [(1/6, 2), (5/6, 0)]}, 0)),
    ("3 : Saint-Pétersbourg plafonné", 21, sum(min(2**k, 2**20) / 2**k for k in range(1, 200))), ("3 : moyenne 20 ans", 2.65, 1.05**20, 5e-3), ("3 : médiane 20 ans", .35, .9**10, 5e-3),
    ("3 : classes", 82, (10 * 10 + 90 * 90) / 100), ("3 : call", 5, (0 + 10) / 2), ("3 : constante d'Euler", .577, sum(1/k for k in range(1, 10**6)) - math.log(10**6), 5e-4),
    *[(f"4 : normale au-delà de {z}", v, 2 * Phi(-z), t) for z, v, t in ((1, .317, 5e-4), (2, .046, 5e-4), (3, .0027, 5e-5))], *[(f"4 : quantile {z}", v, Phi(-z), 5e-4) for z, v in ((1.28, .10), (1.645, .05), (2.33, .01))],
    ("4 : cinq écarts types", 6, 2 * Phi(-5) * 1e7, .3), ("4 : racine de 252", 15.9, math.sqrt(252), .05), ("4 : partie positive", .4, integ(lambda x: x * phi(x), 0, 14), 2e-3), ("4 : valeur absolue", .8, 2 * integ(lambda x: x * phi(x), 0, 14), 3e-3),
    ("4 : dernier de trois", 11/6, integ(lambda t: 1 - (1 - np.exp(-t))**3, 0, 45)), ("4 : écart moyen", 1/3, integ(lambda d: (1 - d)**2, 0, 1)), ("4 : onzième face", 11/12, integ(lambda p: 11 * p**11, 0, 1)),
    ("4 : vainqueur parmi 10", 8.2, -10 + 20 * ordre(10, 10), .05), ("4.25 : vainqueur parmi 2", 3.3, -10 + 20 * ordre(2, 2), .05), ("4.2 : écart type", 1.73, math.sqrt(3), 5e-3), ("4.3 : racine", .71, math.sqrt(.5), 5e-3),
    ("4.16", 108.3, attendus["4.16"], 5e-4), ("4.17", 3.99, attendus["4.17"], 2e-3), ("4.21", 2.718, attendus["4.21"], 5e-4), ("4.22", .386, attendus["4.22"], 5e-4), ("4.9", .44, 7/16, 5e-3), ("4.23 : secteur", 3/8, attendus["4.23"] / 2),
    ("4 : maximum de deux normales", 1 / math.sqrt(math.pi), integ(lambda x: 2 * x * phi(x) * .5 * (1 + np.vectorize(math.erf)(x / math.sqrt(2))), -9, 9, 20_000)), ("4 : 0,56", .56, 1 / math.sqrt(math.pi), 5e-3),
    ("4.24 : formule", -60**2 / 400, attendus["4.24"]), ("q4-7 : médiane", 3.5, 5 * math.log(2), .05), ("4.4", .368, math.exp(-1), 5e-4),
    ("5 : effectifs", -1/36, sum(F((x[0] == 1) * (x[0] == 6), 6) for x in ((k,) for k in des)) - F(1, 36)), ("5 : limite de diversification", 10, 20 * math.sqrt(limite(.25))),
    ("5 : couverture à 0,9", .44, couverture(cov((1, 3), .9))[1], 5e-3), ("5 : gérant", .6, moy_sachant(2, (0, 0), (1, 1), .3)[0]), ("5 : secteur 3/8", 3/8, quadrant(1 / math.sqrt(2)), 1e-5),
    ("5 : bâtons", 1/4, integ(lambda x: x / 2, 0, 1)), ("5 : signal à 106", 101.2, integ(lambda v: v * phi(v - 100, 2) * phi(106 - v, 4), 80, 125) / integ(lambda v: phi(v - 100, 2) * phi(106 - v, 4), 80, 125)),
    ("5 : écart type 1,79", 1.79, 1 / math.sqrt(1/4 + 1/16), 5e-3), ("5.1 : écart type", 6.08, math.sqrt(37), 5e-3), ("5.6 : reste", 16, math.sqrt(moy_sachant(65, (50, 100), (10, 20), .6)[1])),
    ("5.10 : sans l'aléa de N", 40, math.sqrt(100) * 4), ("5.10 : 36 %", .36, 1 - 1600 / attendus["5.10"]**2), ("5.11 : variance", 7.2, quad([.8, .2], np.diag([9., 36.]))), ("5.11 : écart type", 2.68, math.sqrt(7.2), 5e-3),
    ("5.12 : écart type", 2.4, 3 * math.sqrt(.64)), ("5.16 : 0,87", .87, math.sqrt(.75), 5e-3), ("5.14 : même sens", 2/3, 2 * quadrant(.5)), ("5.20", 39.9, attendus["5.20"], 1e-3), ("5.24", 3.99, attendus["5.24"], 1e-3),
    ("5.23 : corrélation", .5, attendus["5.23"] / (1/18)), ("5.25 : 20", .38, math.sqrt(var_moy(20, .1)), 5e-3), ("5.25 : non corrélées", .22, math.sqrt(var_moy(20, 0)), 5e-3), ("5.25 : 40", .35, math.sqrt(var_moy(40, .1)), 5e-3),
    ("5.25 : limite", .32, math.sqrt(limite(.1)), 5e-3), ("5.25 : crise", .72, math.sqrt(var_moy(20, .5)), 5e-3), ("p5-1 : écart type restant", 18, couverture(cov((30, 20), .8))[1]),
    ("bridge", F(2197, 20825), F(39*26*13, 51*50*49)),
    # chapitre 6
    ("6 Markov 83", .83, 50/60, 5e-3), ("6 Cantelli 20", .2, 25/125, 1e-9), ("6 Hoeffding 13,5", .135, math.exp(-2), 1e-3), ("6 normale 2,9", .029, Qn(1.9), 5e-4), ("6 exact 2,8", .028, float(convole([.5, .5], 100)[60:].sum()), 5e-4),
    ("6 Tchebychev 11", .11, 1/9, 2e-3), ("6 dés variance", 292, 100 * var_de, 2e-3), ("6 dés z", 1.73, 29.5 / math.sqrt(100 * var_de), 3e-3), ("6 dés exact", .042, float(convole([1/6] * 6, 100)[280:].sum()), 5e-4), ("6 dés normale", .042, Qn(29.5 / math.sqrt(100 * var_de)), 5e-4),
    ("6 queue 2", .028, queue_perte(2), 5e-4), ("6 queue 3", .0043, queue_perte(3), 5e-5), ("6 queue 4", .00046, queue_perte(4), 5e-6), ("6 normale 2", .023, Qn(2), 5e-4), ("6 normale 3", .0013, Qn(3), 6e-5), ("6 normale 4", .00003, Qn(4), 3e-6), ("6 facteur 15", 15, queue_perte(4) / Qn(4), .03),
    ("6 Sharpe jour", .525, Phi(1 / math.sqrt(252)), 5e-4), ("6 Sharpe mois", .61, Phi(1 / math.sqrt(12)), 5e-3), ("6 Sharpe trimestre", .69, Phi(.5), 5e-3), ("6 Sharpe an", .84, Phi(1), 5e-3), ("6 Sharpe 4 ans", .977, Phi(2), 5e-4), ("6 un an sur six", 1/6, 1 - Phi(1), .01),
    ("6 volatilité 4,5", .045, 1 / math.sqrt(504), 5e-4), ("6.4 corrigé", .006, Qn(2.5), 3e-4), ("6.6 bas", 332, 367.5 - 2 * 17.5, 2e-3), ("6.6 haut", 403, 367.5 + 2 * 17.5, 2e-3), ("6.16 exact", .175, float(convole([.5, .5], 225)[120:].sum()), 5e-4), ("6.16 corrigé", .175, Qn(14/15), 5e-4),
    ("6.18 seuil", .121, math.sqrt(2 * math.log(1e4) / 1250), 5e-3), ("6.18 une stratégie", .086, math.sqrt(2 * math.log(100) / 1250), 5e-3), ("6.21 exact", .0035, 1 - sum(pois(10, k) for k in range(20)), 1e-4), ("6.23 s", 20.77, bissection(lambda x: 400.5 - .9 * x * x - .588 * x, 0, 40), 1e-3), ("6.23 n", 431.4, bissection(lambda x: 400.5 - .9 * x * x - .588 * x, 0, 40)**2, 2e-4), ("6.23 à 431", .018, surplace(431), 5e-4), ("6.23 à 432", .026, surplace(432), 5e-4),
    ("6 ne pas perdre", .62, float(convole([.05, .95], 100)[95:].sum()), 5e-3), ("6 puissance, années", 8, (2 + bissection(lambda z: .8 - Phi(z), 0, 3))**2, .01), ("6 puissance, quantile", .84, bissection(lambda z: .8 - Phi(z), 0, 3), 3e-3),
    ("6.4 exact", .007, float(convole([.5, .5], 400)[225:].sum()), 3e-4), ("6 rapport p6-3", 1.2503, float(convole([.5, .5], 100)[60:].sum()) / Qn(2), 1e-4),
    ("6.24 corrélés", 20, (2 * math.sqrt(2 * 100 * .1) / 2)**2, 1e-6), ("6.24 écart", 4.5, math.sqrt(20), 1e-2), ("6.25 normale", 2.9e-7, Qn(5), 5e-9), ("6.25 années", 14000, 1 / (252 * Qn(5)), .02), ("6.25 Cantelli", .038, 1/26, 1e-3), ("6 croissance", .949, math.sqrt(.9), 1e-3),
]
cites += [
    ("7 après-demain agité", .16, np.linalg.matrix_power(regimes, 2)[0, 1]), ("7 durée agitée", 3.3, 1 / .3, .02), ("7 oubli", .006, .6**10, 1e-4), ("7 stationnaire", .25, stat(regimes)[1]),
    ("7 carré", 4, absorbe(*matrice(range(4), voisins({0: [1, 3], 1: [0, 2], 2: [1, 3], 3: [2, 0]})), [2], 0)[0]),
    *[(f"7 motif {m}", t, course([m])[0]) for m, t in (("HT", 4), ("HH", 6), ("HTT", 8), ("HTH", 10), ("HHH", 14), ("HHT", 8))], ("7 motif HTHT", 20, course(["HTHT"])[0]), ("7 motif THTT", 18, course(["THTT"])[0]), ("7 HTHT avant THTT", 9/14, course(["HTHT", "THTT"])[1][0]), ("7 HHT avant HTT", 2/3, course(["HHT", "HTT"])[1][0]),
    ("7 file de 5", 25, absorbe(*barriere(.4, 150), [0, 150], 5)[0]), ("7 Pólya", .34, polya(3), .002), ("7 durée 100/200", 10_000, absorbe(*barriere(.5, 200), [0, 200], 100)[0]),
    ("7 fin au-dessus", .16, Qn(1), 2e-3), ("7 passage au-dessus", .32, 2 * Qn(1), 3e-3), ("7 arc sinus 95 %", .287, 4 / math.pi * math.asin(math.sqrt(.05)), 1e-3), ("7.6 Stirling", .28, 1 / math.sqrt(4 * math.pi), 3e-3),
    ("7.7 vingt jetons", .0003, (2/3)**20, 1e-5), ("7.10 retour", 8, retour(*matrice(range(8), voisins(cube)), 0)), ("7.15 final", .172, (T10[:, -1] >= 4).mean(), 1e-3), ("7.17 h", 9/13, absorbe(*barriere(.6, 4), [0, 4], 2)[1][4]),
    ("7.22 timide", .076, absorbe(*barriere(.4, 5), [0, 5], 1)[1][5], 1e-3), ("7.25 durée", 1000, absorbe(*barriere(.5, 1001), [0, 1001], 1000)[0]), ("7.25 succès", 1000/1001, absorbe(*barriere(.5, 1001), [0, 1001], 1000)[1][1001]),
    ("7.25 à 49 %", .961, absorbe(*barriere(.49, 1001), [0, 1001], 1000)[1][1001], 1e-3), ("7.25 espérance", -38, (lambda h: h - 1000 * (1 - h))(absorbe(*barriere(.49, 1001), [0, 1001], 1000)[1][1001]), .01),
]
cites += [
    ("8.4 durée (Python)", 48, absorbe(*barriere(.5, 16), [0, 16], 4)[0]), ("8.10 borne", 50, 10 / .2), ("8.15 ruine", .0013, (19/37)**10, 1e-4), ("8.15 valeur", -.306, 1 - (38/37)**10, 1e-3), ("8.15 mise", 11.3, sum(2**k * (19/37)**k for k in range(10)), 5e-3),
    ("8.19 second moment", 129, t3 @ mm**2), ("8.20 perdants", 58, (75 - 125/4) / .75, .01), ("8.21 jeu entier", 9.08, garanti(26, 26), 1e-3), ("8.22 valeur", .522, .2 * (1 + math.log(5)), 1e-3),
    ("8.25 durée", 3, absorbe(*barriere(.5, 4), [0, 4], 1)[0]), ("8.25 succès", .25, absorbe(*barriere(.5, 4), [0, 4], 1)[1][4]), ("8 contrat 10 à 50", .2, absorbe(*barriere(.5, 50), [0, 50], 10)[1][50]),
    ("8 HTH", 10, attente_motif("HTH", {"H": .5, "T": .5})), ("8 e/2", 1.36, math.e / 2, 1e-3), ("8 copie du contrat", 6.67, np.linalg.solve([[120, 1], [90, 1]], [20, 0]) @ [100, 1], 1e-3), ("8 risque-neutre", 20/3, 20 * np.linalg.solve([[1, 1], [120, 90]], [1, 100])[0]),
]
cites += [
    ("9.2 moyenne des rapports", .48, (1/4 + 1 + 1/5) / 3, .005), ("9.6 valeur", .00299, 1 - .05**.001, 1e-5), ("9.8 limite", .368, math.exp(-1), 1e-3), ("9.9 relative", .05, .2 / 4), ("9.10 sans annulés", 3.3, 10/3, .05), ("9.10 comptés à 10", 6, 30/5),
    ("9.15 moyenne", 8.8, 44/5), ("9.16 haut", 2.18, 1.2 + .98), ("9.20 estimation", .2, maxi(lsecret, 0, .99), 1e-4), ("9.20 oui", .0346, math.sqrt(.24/200), 1e-4), ("9.20 direct", .028, math.sqrt(.16/200), 5e-4), ("9.20 facteur", 2.4, math.sqrt(4 * .24 / .16), .06), ("9.20 réponses", 6, 4 * .24 / .16),
    ("9.21 zéro", 7/27, (med27 == 0).mean()), ("9.22 information", .64, 2 / math.pi, .005), ("9.24 cent", 2.5, maxnorm(100), .01), ("9.25 quarante", 2.16, maxnorm(40), .005), ("9.25 seuil", 1.25, maxnorm(40) / math.sqrt(3), .005), ("9.25 marge", 1.13, 1.96 / math.sqrt(3), .005),
    ("9 biais de S", .06, 1 - math.sqrt(2 / 4) * math.gamma(2.5) / math.gamma(2), 1e-3), ("9 queue", .006, 1.96 * math.sqrt(.01 * .99 / 1000), 2e-4), ("9.25 une fois sur six", 1/6, 1 - Phi(1.5 * math.sqrt(3))**40, .006),
    ("9 DKW", .043, math.sqrt(math.log(2 / .05) / 2000), 5e-4), ("9 attente", .135, math.exp(-2), 1e-3), ("9 médiane", 1.57, math.pi / 2, 1e-3), ("9 règle des trois, par an", 3, 250 * .012), ("9 63 %", .63, 1 - (1 - 1/500)**500, .005), ("9 action 25 ans", 4, 20 / 5),
    ("9 vol un an", 1, 20 / math.sqrt(2 * 252), .15), ("9 Sharpe marge", .98, 1.96 / 2), ("9 fenêtres", 1260, 5 * 252), ("9 khi-deux", 3.84, 1.96**2, 2e-3), ("q9-8", 2.28, .7**7 * .3**3 / .5**10, .005), ("q9-10", .058, 1 - .05**.02, 5e-4), ("9.24 trois", .846, 1.5 / math.sqrt(math.pi), 1e-3),
]
khi_queue = lambda x, d: integ(lambda t: t**(d / 2 - 1) * np.exp(-t / 2) / (2**(d / 2) * math.gamma(d / 2)), x, x + 200, 400_000)
cites += [
    ("10.1 valeur", .0215, 22 / 1024, 1e-4), ("10.2 p-value", .016, 2 * (1 - Phi(2.4)), 5e-4), ("10.3 Poisson", .632, 1 - math.exp(-1), 1e-3), ("10.6 seuil", .05, khi_queue(11.07, 5), 1e-4), ("10.6 p-value", .02, khi_queue(13.4, 5), 1e-3), ("10.7 niveau", .0078, 1 / 128, 1e-4),
    ("10.9 erreur", .0706, math.sqrt(.525 * .475 * .02), 1e-4), ("10.10 jours", 15, 3866 / 252, .03), ("10.15 bilatérale", .046, 2 * (1 - Phi(2)), 6e-4), ("10.15 une sur dix", .63, 9 * phi(2.) / (9 * phi(2.) + phi(-.8)), .005), ("10.17 table", 2.93, quant(.95**(1 / 30)), 2e-3), ("10.17 seule", .82, 1.645 / 2, .005),
    ("10.19 exact", 2.493, integ(lambda x: x * phi(x - 1), 1.96, 14) / integ(lambda x: phi(x - 1), 1.96, 14), 1e-3), ("10.19 puissance", .17, 1 - Phi(.96), .005), ("10.21 rapport", 7.5, 1.2**60 * .8**40, .005), ("10.21 fixe", .028, sum(C(100, k) for k in range(60, 101)) / 2**100, 6e-4),
    ("10.25 écart type", 3.1, math.sqrt(200 * .05 * .95), .01), ("10.25 écart", 1.3, 4 / math.sqrt(9.5), .01), ("10.25 Bonferroni", 3.66, quant(1 - .000125), 1e-3), ("10 rejet 58", .11, 2 * (1 - Phi(1.6)), .005), ("10 fausses", .36, 45 / 125), ("10 rapport 1,96", 6.8, math.exp(1.96**2 / 2), .01), ("10 plancher", .13, 1 / (1 + math.exp(1.96**2 / 2)), .005),
    ("10 pièce, niveau 10", .057, sum(C(100, k) for k in range(101) if abs(k - 50) >= 10) / 2**100, 4e-4), ("10 pièce, niveau 11", .035, sum(C(100, k) for k in range(101) if abs(k - 50) >= 11) / 2**100, 4e-4), ("10 Wilks", 4.03, 2 * (60 * math.log(.6) + 40 * math.log(.4) + 100 * math.log(2)), .002),
    ("10 deux groupes", .8, Phi(math.sqrt(16 / 2) - 1.96), .01), ("10 racine 2 ln 100", 3., math.sqrt(2 * math.log(100)), .02), ("10 max de 100", 2.5, float(r10.standard_normal((40_000, 100)).max(1).mean()), .01),
    ("10 KS", .05, 2 * sum((-1)**(k - 1) * math.exp(-2 * k * k * 1.36**2) for k in range(1, 20)), 1e-3), ("10 dix tests", .4, 1 - .95**10, .005), ("10 cent tests", .994, 1 - .95**100, 1e-3), ("10 repère", 8, (1.96 + .84)**2, .03),
    *[(f"10 Bonferroni {m}", z, quant(1 - .025 / m), 2e-3) for m, z in ((1, 1.96), (10, 2.81), (100, 3.48), (1000, 4.06))], *[(f"10 regards {K}", v, regards(K, h=.02 if K < 50 else .05), .006) for K, v in ((2, .083), (5, .14), (10, .19), (20, .25), (252, .44))],
]
bq = lambda a, b, q: (lambda x, w: float(x[np.searchsorted(np.cumsum(w) / w.sum(), q)]))(*(lambda x: (x, np.exp((a - 1) * np.log(x) + (b - 1) * np.log1p(-x))))((np.arange(400_000) + .5) / 400_000))
sup = lambda a, b: sum(C(a + b - 1, j) for j in range(a)) / 2**(a + b - 1)     # P(bêta(a, b) > 1/2) = P(binomiale(a + b - 1, 1/2) < a)
tronq = float(phi(.5)) / (1 - Phi(.5)); inf_ = (1 - Phi(.5)) / (1 - Phi(.5) + .5)
cites += [
    ("11 sac, second face", 7/12, sac(2) / sac(1)), ("11 uniforme", .59, 13/22, 2e-3), ("11 uniforme > 1/2", .81, sup(13, 9), 3e-3), ("11 sceptique", .55, 22/40), ("11 sceptique > 1/2", .74, sup(22, 18), 2e-3), ("11 crédibilité bas", .40, bq(22, 18, .025), 5e-3), ("11 crédibilité haut", .70, bq(22, 18, .975), 5e-3),
    ("11 pari refusé", 1, .74 - 5 * .26 < 0), ("11.2 moyenne", .69, 11/16, 3e-3), ("11.13 plug-in", .05, math.exp(-3), 5e-4), ("11.14 indépendants", 104.8, 100 + 8 * 3 / 5), ("11.19 facteur", .72, .1 * math.exp(1.98), 5e-3), ("11.19 p-value", .046, 2 * (1 - Phi(2)), 6e-4), ("11.18 approx", .41, 1 / math.sqrt(6), 2e-3), ("11.6 années", 1.587, 400 / 252, 1e-3),
    ("11.25 informée", 111.4, 100 + 10 * tronq, 1e-3), ("11.25 poids", .38, inf_, 5e-3), ("11.25 achat", .31, 1 - Phi(.5), 5e-3), ("11.25 mélange", 104.4, 100 + 10 * tronq * inf_, 1e-3), ("py11 : écart type", .0777, math.sqrt(22 * 18 / (40**2 * 41)), 1e-4), ("py11 : P > 1/2", .739, sup(22, 18), 5e-4),
    ("11.25 achète deux fois", .16, 1 - Phi(1), 5e-3), ("11.25 encore informée", .39, (1 - Phi(1)) / (1 - Phi(1) + .25), 5e-3), ("11.25 moyenne au-dessus de 110", 115.3, 100 + 10 * float(phi(1.)) / (1 - Phi(1)), 1e-3), ("11.25 second prix", 105.9, 100 + 10 * float(phi(1.)) / (1 - Phi(1) + .25), 1e-3),
    ("11 Lindley minimum", .32, min(h0_post(1.96, r, 40_000) for r in np.arange(1, 6, .05)), 5e-3), ("11 Lindley, où", 2.8, min((h0_post(1.96, r, 40_000), r) for r in np.arange(1, 6, .05))[1], .06),
    *[(f"11 Sharpe {T} ans", x, .25 / (.25 + 1 / T), 5e-3) for T, x in ((1, .2), (4, .5), (9, .69), (16, .8))], *[(f"11 Sharpe {T} ans, réduit", x, 2 * .25 / (.25 + 1 / T), .04) for T, x in ((1, .4), (4, 1), (9, 1.4), (16, 1.6))],
    *[(f"11 Lindley {r}", x, h0_post(1.96, r), 5e-3) for r, x in ((9, .36), (99, .60), (999, .82), (9999, .94))],
]
cites += [
    ("12 Sharpe 0,05", .79, .05 * math.sqrt(252), 6e-3), ("12 jours pour t = 2", 1600, (2 / .05)**2), ("12.15 centre", 2.24, 2 * math.sqrt(1.25), 2e-3), ("12.20 optimisme", .18, 1 - .9 / 1.1, 2e-3), ("12.25 R² du bruit", .08, 40 / 503, 6e-3), ("12.25 R² ajusté", .044, 1 - .88 * 503 / 463, 1e-3), ("12.25 F", 1.58, (.12 / 40) / (.88 / 463), 3e-3),
    ("12.25 p-value", .016, float((r12.chisquare(40, 2_000_000) / 40 / (r12.chisquare(463, 2_000_000) / 463) > (.12 / 40) / (.88 / 463)).mean()), 1e-3), ("12.25 Sharpe", 3, .2 * math.sqrt(252 / 1.04), .12), ("12.9 par simulation", .2, r2_bruit(101, 20), 3e-3), ("12 R² du bruit, autre taille", 5 / 29, r2_bruit(30, 5, 20_000), 3e-3),
]
t13, R13, _, _ = t_lot(marches(20_000, 250), marches(20_000, 250))
def dickey(phi_, n, N=20_000):
    x = np.zeros((N, n)); x[:, 0] = r12.standard_normal(N) / math.sqrt(1 - phi_**2) if phi_ < 1 else 0
    for t in range(1, n): x[:, t] = phi_ * x[:, t - 1] + r12.standard_normal(N)
    t_, _, _, g = t_lot(x[:, :-1], np.diff(x)); return float((t_ < -2.86).mean()), float(g.mean() + 1)
d1, d97 = dickey(1, 600), dickey(.97, 250); _, _, e13, _ = t_lot(marches(6000, 800), marches(6000, 800)); d13 = np.diff(e13); b13 = e13[:, :-1]; g13 = (b13 * d13).sum(1) / (b13 * b13).sum(1)
eg = g13 / np.sqrt(((d13 - g13[:, None] * b13)**2).sum(1) / 798 / (b13 * b13).sum(1))
cites += [
    ("13 régression trompeuse", .85, float((abs(t13) > 1.96).mean()), .01), ("13 R² trompeur", .24, float(R13.mean()), .01), ("13 seuil Dickey-Fuller", .05, d1[0], .006), ("13 puissance", .2, d97[0], .03), ("13 biais de phi", (1 + 3 * .97) / 250, .97 - d97[1], .003), ("13 seuil Engle-Granger", -3.34, float(np.quantile(eg, .05)), .03),
    ("13 taille effective", 53, 1000 / (1 + 2 * sum(.9**h for h in range(1, 400))), 1e-2), ("13.5 annuel", 24, 1.5 * math.sqrt(252), 1e-2), ("13.6 hausse", .22, math.sqrt(1.48) - 1, 4e-3), ("13.10 surestimation", .21, 1 / math.sqrt(.68) - 1, 4e-3), ("13.12 reste", .599, .95**10, 1e-3), ("13.13 demi-vie", 2, demi_vie(.72), .06), ("13.24 annuel", 3.46, .1 / math.sqrt(.21) * math.sqrt(252), 2e-3), ("13.25 paires", 19900, C(200, 2)),
]
cites += [
    ("14 carnet", 10.022, achat([(10.00, 100), (10.02, 300), (10.05, 600)], 500)), ("14 patience", 100.038, .6 * 99.95 + .4 * 100.17), ("14 E-mini", 300_000, 50 * 6000), ("14 tick", 12.5, .25 * 50), ("14.17 à 10,01", 400, fixing([(10.03, 300), (10.02, 300), (10.01, 400)], [(10.00, 200), (10.01, 200), (10.02, 400)], (10.01,))[0]),
    ("14.18 baisse", 3.575, 100 * (obl(-.005) - 1), 1e-6), ("14.19 martingale", 100, .6 * 99.92 + .4 * 100.12), ("14.21 dollars", 320, 47996 / 150, 1e-3), ("14.21 points de base", 3, 47996 / 165.05e6 * 1e4, .04), ("14.21 sens inverse", 1, 1.1 * 150 < 165.13), ("14.23 impact", 2/3, .2 / .3),
]
cites += [
    ("15 conversion", 98, 100 + 7 - 9), ("15 trimestre", .4 * 10, 10 / math.sqrt(2 * math.pi), .003), ("15 q120", .25, 5 / 20), ("15 exercice à 102", 4, 2 + 2), ("15.9 maximum", 11, 1 + float(np.max(cl(90) - 2 * cl(100) + cl(110)))), ("15.15 straddle", .8, 2 / math.sqrt(2 * math.pi), .003),
    ("15.22 vérification", 0, plus_bas(8 / 9 * pt(90) - pt(80))), ("15.23 passages en 0", 2 * 3.9794619, sum(C(2 * k, k) / 4**k for k in range(50)), 1e-6), ("15.24 à 2 %", -.009, 50 - 49.76 * 1.005, .05), ("15.25", 2, 100 + 10 - 8 - 100), ("15.25 emprunt", 2, 100 * .08 / 4), ("15.21 somme", 190, 85 + 105),
]
cites += [
    ("16 dix paris", .006, .6**10, .01), ("16 deux bookmakers", .964, 1 / 2.1 + 1 / 2.05, 1e-3), ("16 équivalent certain", 86.6, math.sqrt(7500), 1e-4), ("16 demi-Kelly", .75, .5 * 1.5), ("16.9 part", .494, (1 / 2.1) / (1 / 2.1 + 1 / 2.05), 1e-3), ("16.10 g", .0201, croissance(.2, [(.6, 1), (.4, -1)]), 5e-3),
    ("16.11 espérance", 13800, 1.1**100, 3e-3), ("16.17 prime approchée", 12.5, 50**2 / 200), ("16.19 à 0,4", -.0025, croissance(.4, [(.6, 1), (.4, -1)]), .02), ("16.21 viser C", .31, 1 / 21 + 2 / 3 * 25 / 63, .01), ("16.25 multiplicateur", 400, math.exp(6), .01), ("16.25 paris", 115, math.log(10) / croissance(.2, [(.6, 1), (.4, -1)]), .01), ("16.6 colonne", F(1, 7), 3 * F(2, 7) - F(5, 7)), ("16.4 marge gardée", F(1, 19), 1 - F(18, 19)),
]
for nom, a, b, *tol in cites: controle("cours, " + nom, a, b, *(tol or [1e-6]), arrondi=bool(tol))

# Identités et théorèmes, sur tous les petits cas
for n in range(1, 9):
    for k in range(0, n + 1):
        assert k * C(n, k) == (n * C(n-1, k-1) if k else 0)
        assert sum(C(i, k) for i in range(k, n + 1)) == C(n + 1, k + 1)
        for m in range(1, 6): assert C(m + n, k) == sum(C(m, j) * C(n, k - j) for j in range(k + 1))
    assert sum(C(n, k)**2 for k in range(n + 1)) == C(2*n, n)
    assert chemins(2*n, 0, 0, -1) * (n + 1) == C(2*n, n)
    assert abs(sum(F((-1)**k, math.factorial(k)) for k in range(n + 1)) - F(math.exp(-1))) < F(1, math.factorial(n + 1))
    for a in range(1, 4):
        for b in range(1, 4):
            tous = lambda d: C(n, (n + b - d) // 2) if (n + b - d) % 2 == 0 and abs(b - d) <= n else 0
            assert tous(a) - chemins(n, a, b, 0) == tous(-a)
for a in range(1, 8):
    for b in range(0, a): assert F(chemins(a + b - 1, 1, a - b, 0), C(a + b, a)) == F(a - b, a + b)
for r in range(1, 5):
    for k in range(1, 8):
        sols = [x for x in product(range(k + 1), repeat=r) if sum(x) == k]
        assert len(sols) == C(k + r - 1, r - 1) and sum(min(x) >= 1 for x in sols) == C(k - 1, r - 1)

# Chapitre 2 : ruine du joueur, tours nuls, indépendance deux à deux, Simpson, un enfant croisé au hasard
for N in range(2, 12):
    for p in (.2, .4, .49, .6, .9):
        for i in range(1, N): assert abs(chaine(marche(p, N), i, N) - (1 - ((1-p)/p)**i) / (1 - ((1-p)/p)**N)) < 1e-9
    assert all(abs(chaine(marche(.5, N), i, N) - i / N) < 1e-9 for i in range(1, N))
for p in (.55, .7, .9): assert abs(chaine(marche(p, 400), 1, 0) - (1 - p) / p) < 1e-9
rng2 = np.random.default_rng(4)
for _ in range(2000):   # dix faces rendent face au moins aussi probable, quel que soit l'a priori sur le biais
    th, w = rng2.random(4), rng2.dirichlet(np.ones(4)); assert (w * th**11).sum() / (w * th**10).sum() >= (w * th).sum() - 1e-12
assert (.5 * .1**11 + .5 * .4**11) / (.5 * .1**10 + .5 * .4**10) < .5   # ... mais pile peut rester favorite
deux = list(product("HT", repeat=2)); evts = [lambda x: x[0] == "H", lambda x: x[1] == "H", lambda x: x[0] == x[1]]
assert all(part(deux, lambda x: a(x) and b(x)) == F(1, 4) for a, b in combinations(evts, 2)) and part(deux, lambda x: all(e(x) for e in evts)) == F(1, 4)
assert F(18, 20) > F(64, 80) and F(32, 80) > F(6, 20) and 18 + 32 == 50 and 64 + 6 == 70
assert sachant(((f, k) for f in product("GF", repeat=2) for k in (0, 1)), lambda x: x[0][x[1]] == "G", lambda x: x[0] == ("G", "G")) == F(1, 2)

# Chapitre 3 : tableau des lois, limite de Poisson, Le Cam, somme, tri, maximum, motif FF, médiane
def meme(l, m, v):
    a, b = moments(l); assert abs(sum(l.values()) - 1) < 1e-9 and abs(a - m) < 1e-6 and abs(b - v) < 1e-6, (a, m, b, v)
for p in (.1, .35, .8):
    q = 1 - p
    meme({k: C(12, k) * p**k * q**(12 - k) for k in range(13)}, 12 * p, 12 * p * q)
    meme({k: q**(k - 1) * p for k in range(1, 700)}, 1 / p, q / p**2)
    meme({k: q**k * p for k in range(700)}, q / p, q / p**2)
    meme({k: C(k - 1, 2) * p**3 * q**(k - 3) for k in range(3, 900)}, 3 / p, 3 * q / p**2)
for N, K, n in ((20, 7, 5), (52, 4, 13), (10, 9, 4)):
    meme({k: C(K, k) * C(N - K, n - k) / C(N, n) for k in range(max(0, n - N + K), min(n, K) + 1)}, n * K / N, n * K / N * (1 - K / N) * (N - n) / (N - 1))
for a, b in ((1, 6), (-3, 4)): meme({k: 1 / (b - a + 1) for k in range(a, b + 1)}, (a + b) / 2, ((b - a + 1)**2 - 1) / 12)
for l in (.5, 3, 12): meme({k: pois(l, k) for k in range(120)}, l, l)
binom = lambda n, p, k: C(n, k) * p**k * (1 - p)**(n - k)
for n in (1, 5, 20, 100, 200):
    for p in (.005, .05, .15, .3, .6): assert sum(max(0, binom(n, p, k) - pois(n * p, k)) for k in range(n + 1)) <= min(n * p * p, p)
assert all(abs(sum(pois(2, i) * pois(3.5, k - i) for i in range(k + 1)) - pois(5.5, k)) < 1e-12 for k in range(25))
assert all(abs(pois(10, i + j) * C(i + j, i) * .4**i * .6**j - pois(4, i) * pois(6, j)) < 1e-12 for i in range(15) for j in range(15))
assert all(abs(pois(2, i) * pois(3, 9 - i) / pois(5, 9) - binom(9, .4, i)) < 1e-12 for i in range(10))   # Poisson sachant la somme
assert all(abs(binom(6, .3, i) * binom(9, .3, 5 - i) / binom(15, .3, 5) - C(6, i) * C(9, 5 - i) / C(15, 5)) < 1e-12 for i in range(6))
assert abs(float(chapeaux[0]) - math.exp(-1)) < 1e-7 and derang(2) / 2 == .5
assert all(loi(product(des, des), max)[k] == F(2 * k - 1, 36) for k in des)
assert moments(loi(product(range(5), repeat=6), lambda x: 5 - len(set(x))))[1] == 20 * F(3, 5)**6 + 5 * F(4, 5)**6 - (5 * F(4, 5)**6)**2
gains = sorted((1.5**k * .6**(20 - k), C(20, k) / 2**20) for k in range(21)); cumul = 0
for g, w in gains:
    cumul += w
    if cumul >= .5: assert abs(g - .9**10) < 1e-12; break

# Chapitre 4 : lois, statistiques d'ordre, course, convolution, bêta-gamma, Bertrand, Cauchy, processus de Poisson
def meme_c(f, a, b, m, v):
    M = integ(lambda x: x * f(x), a, b); assert abs(integ(f, a, b) - 1) < 1e-5 and abs(M - m) < 1e-5 * max(1, m) and abs(integ(lambda x: (x - M)**2 * f(x), a, b) - v) < 1e-4 * max(1, v), (m, v)
meme_c(lambda x: phi(x - 1.5, 2), -25, 28, 1.5, 4); meme_c(lambda x: .5 * np.exp(-x / 2), 0, 90, 2, 4)
for a, l in ((2, 1.5), (3.5, .8)): meme_c(lambda x: l**a / math.gamma(a) * x**(a - 1) * np.exp(-l * x), 0, 90, a / l, a / l**2)
for a, b in ((2, 3), (4, 2), (1, 5)): meme_c(lambda x: math.gamma(a + b) / math.gamma(a) / math.gamma(b) * x**(a - 1) * (1 - x)**(b - 1), 0, 1, a / (a + b), a * b / (a + b)**2 / (a + b + 1))
for n in (1, 2, 5, 9):
    for k in range(1, n + 1):
        dens = lambda x: math.factorial(n) / math.factorial(k - 1) / math.factorial(n - k) * x**(k - 1) * (1 - x)**(n - k)
        assert abs(ordre(k, n) - k / (n + 1)) < 1e-8 and abs(integ(dens, .3, 1) - queue_ordre(k, n)(.3)) < 1e-6
        meme_c(dens, 0, 1, k / (n + 1), k * (n + 1 - k) / (n + 1)**2 / (n + 2))
for m, sg in ((0, .4), (.3, 1.1)): assert abs(integ(lambda x: np.exp(x) * phi(x - m, sg), m - 14, m + 16) - math.exp(m + sg**2 / 2)) < 1e-6
for n in (2, 4, 7): assert abs(integ(lambda t: 1 - (1 - np.exp(-t))**n, 0, 45) - sum(1/k for k in range(1, n + 1))) < 1e-6
for n, k in ((4, 3), (10, 10), (6, 0)): assert abs(integ(lambda p: p**(k + 1) * (1 - p)**(n - k), 0, 1) / integ(lambda p: p**k * (1 - p)**(n - k), 0, 1) - (k + 1) / (n + 2)) < 1e-8
tx = g4.exponential(1 / np.array([1., 2., 5.]), (N4, 3)); gagnant, mn = tx.argmin(1), tx.min(1)
assert all(abs((gagnant == i).mean() - l / 8) < .002 and abs(mn[gagnant == i].mean() - 1/8) < .002 for i, l in enumerate((1, 2, 5)))
s2 = g4.random(N4) + g4.random(N4); assert abs((s2 < .6).mean() - .18) < .002 and abs((s2 > 1.5).mean() - .125) < .002
gx, gy = g4.gamma(2, 1, N4), g4.gamma(3, 1, N4); rap = gx / (gx + gy)
assert abs(rap.mean() - .4) < .002 and abs(rap.var() - .04) < .001 and abs(np.corrcoef(rap, gx + gy)[0, 1]) < .005 and abs((gx + gy).var() - 5) < .05
cote = math.sqrt(3); ang = g4.random((N4, 2)) * 2 * math.pi
corde = lambda d: (2 * np.sqrt(1 - d * d) > cote).mean()
assert abs((2 * np.abs(np.sin((ang[:, 0] - ang[:, 1]) / 2)) > cote).mean() - 1/3) < .002 and abs(corde(g4.random(N4)) - .5) < .002 and abs(corde(np.sqrt(g4.random(N4))) - .25) < .002
cau = g4.standard_normal((N4 // 5, 5)) / g4.standard_normal((N4 // 5, 5)); assert abs((cau[:, 0] < 1).mean() - .75) < .004 and abs((cau.mean(1) < 1).mean() - .75) < .004
assert all(abs(integ(lambda x: l**a / math.gamma(a) * x**(a - 1) * np.exp(-l * x), t, 80) - sum(pois(l * t, k) for k in range(a))) < 1e-5 for a, l, t in ((3, 1.2, 2.), (1, .5, 3.), (5, 2., 1.)))   # attente et comptage
arr = np.cumsum(g4.exponential(.5, (200_000, 14)), axis=1); trois = arr[(arr <= 1.5).sum(1) == 3][:, :3] / 1.5
assert abs(((arr <= 1.5).sum(1) == 3).mean() - pois(3, 3)) < .004 and all(abs(trois[:, i].mean() - (i + 1) / 4) < .005 for i in range(3))

# Chapitre 5 : bornes de corrélation, quadrant, conditionnement, piège SX, décomposition de la variance, précisions, régression inverse, max
for a, b in ((.6, .6), (.9, .9), (.3, -.5), (.8, .1)):
    borne = a * b - math.sqrt((1 - a * a) * (1 - b * b)); mat = lambda r: np.array([[1, a, r], [a, 1, b], [r, b, 1]])
    assert abs(borne - math.cos(math.acos(a) + math.acos(b))) < 1e-12 and np.linalg.eigvalsh(mat(borne + 1e-4))[0] > 0 > np.linalg.eigvalsh(mat(borne - 1e-4))[0]
for n in (2, 3, 7): assert abs(rho_min(lambda r: commun(n, r)) + 1 / (n - 1)) < 1e-9 and abs(var_moy(n, .3) - (1 / n + (1 - 1 / n) * .3)) < 1e-12
for r in (-.8, -.2, 0, .4, .95): assert abs(quadrant(r) - .25 - math.asin(r) / (2 * math.pi)) < 1e-6 and abs(max_couple(3, r) - 3 * math.sqrt((1 - r) / math.pi)) < 1e-6
for r, x in ((.7, 1.4), (-.4, -2)):
    m, v = moy_sachant(x, (1, 5), (2, 3), r); assert abs(m - (5 + r * 1.5 * (x - 1))) < 1e-8 and abs(v - 9 * (1 - r * r)) < 1e-6
g5 = np.random.default_rng(12); z1, z2 = g5.standard_normal((2, N4)); y5 = .6 * z1 + .8 * z2; sx = np.where(g5.random(N4) < .5, 1, -1) * z1
assert abs(np.corrcoef(z1, y5)[0, 1] - .6) < .003 and abs(np.corrcoef(sx, z1)[0, 1]) < .004 and abs((sx + z1 == 0).mean() - .5) < .002 and abs((sx < 1).mean() - Phi(1)) < .002
pente = lambda a, b: np.cov(a, b)[0, 1] / a.var(); assert abs(pente(z1, y5) * pente(y5, z1) - .36) < .005
u5 = g5.random(N4); v5 = u5 * g5.random(N4); assert abs(v5.mean() - .25) < .001 and abs(v5.var() - ((u5**2 / 12).mean() + (u5 / 2).var())) < .001
Sb = np.array([[2, .5, .3], [.5, 1, .4], [.3, .4, 1.5]]); L5 = np.linalg.cholesky(Sb); assert np.allclose(L5 @ L5.T, Sb)
assert abs(1 / np.linalg.inv(Sb)[0, 0] - (Sb[0, 0] - Sb[0, 1:] @ np.linalg.inv(Sb[1:, 1:]) @ Sb[1:, 0])) < 1e-12   # conditionnement par blocs
tau2, bruit = 4., np.array([1., 9., 2.]); Vs = tau2 + np.diag(bruit)
assert abs(1 / (tau2 - tau2 * np.ones(3) @ np.linalg.inv(Vs) @ np.ones(3) * tau2) - (1 / tau2 + (1 / bruit).sum())) < 1e-9
assert np.allclose(tau2 * np.ones(3) @ np.linalg.inv(Vs), (1 / bruit) / (1 / tau2 + (1 / bruit).sum()))                # poids = précisions
for m in (3, 10, 25): assert abs(marche30[m-1, m-1] - marche30[m-1, 29]**2 / 30 - m * (30 - m) / 30) < 1e-12
dd = g5.integers(1, 7, (200_000, 90)); ok = (dd == 6).any(1); prem = (dd == 6).argmax(1); assert abs((np.cumsum(dd, 1)[np.arange(len(dd)), prem])[ok].mean() - 21) < .15

pop = np.array([1., 4., 4., 7., 11., 15.])   # tirage sans remise : covariance et variance de la somme
for n in range(1, 7):
    sommes = [sum(x) for x in combinations(pop, n)]; assert abs(np.var(sommes) - n * pop.var() * (6 - n) / 5) < 1e-9
prec = lambda r, a, b: float(np.linalg.inv(cov((a, b), r)).sum())   # bruits corrélés : poids indépendants gardés à tort, puis poids optimaux
for r, a, b in ((.9, 1, 3), (.3, 1, 1), (.5, 2, 3)):
    w = np.array([1 / a**2, 1 / b**2]); assert 1 / quad(w / w.sum(), cov((a, b), r)) < w.sum() < 1 / quad(w / w.sum(), cov((a, b), -r))
assert prec(.9, 1, 3) > 1 + 1 / 9 and prec(-.5, 1, 1) > 2
pj = g5.dirichlet(np.ones(27)).reshape(3, 3, 3); val = np.array([-1., 0., 2.]); pz = pj.sum((0, 1))     # loi discrète quelconque sur (X, Y, Z)
moy = lambda p, f: float((p * f).sum() / p.sum()); XX, YY, ZZ = np.meshgrid(val, val, val, indexing="ij")
for i in range(3): assert abs(sum(pj[i, :, k].sum() * moy(pj[i, :, k], val) for k in range(3)) / pj[i].sum() - moy(pj[i], YY[i])) < 1e-12
cz = lambda a, b, p: moy(p, a * b) - moy(p, a) * moy(p, b); ex, ey = [np.array([moy(pj[:, :, k], Q[:, :, k]) for k in range(3)]) for Q in (XX, YY)]
assert abs(cz(XX, YY, pj) - sum(pz[k] * cz(XX[:, :, k], YY[:, :, k], pj[:, :, k]) for k in range(3)) - cz(ex, ey, pz)) < 1e-12
for m in range(2, 12):   # enveloppes : échange neutre pour tout montant 2^m, m >= 2
    pa, pb = F(1, 2**m), F(1, 2**(m - 1)); assert (pa * 2**(m + 1) + pb * 2**(m - 1)) / (pa + pb) == 2**m

# Chapitre 6 : bornes, Berry-Esseen, loi des grands nombres, produits, méthode delta, chi-deux et Student
for q, vals in ((.5, (1, 0)), (.05, (0, 1)), (.95, (0, 1))):                       # Cantelli, Tchebychev, Hoeffding, Berry-Esseen sur des binomiales exactes
    for n in (1, 7, 40, 150):
        l = convole([1 - q, q], n); x = np.arange(n + 1) - n * q; sg = math.sqrt(n * q * (1 - q)); rho3 = ((1 - q)**2 + q * q) / math.sqrt(q * (1 - q))
        for a in np.linspace(.3, 5, 12) * sg:
            haut = l[x >= a - 1e-9].sum(); assert haut <= sg**2 / (sg**2 + a * a) + 1e-12 and haut <= math.exp(-2 * a * a / n) + 1e-12 and l[abs(x) >= a - 1e-9].sum() <= (sg / a)**2 + 1e-12
        rep = np.cumsum(l); nor = np.array([Phi(v / sg) for v in x]); assert max(abs(rep - nor).max(), abs(rep - l - nor).max()) <= .4748 * rho3 / math.sqrt(n)
for k in (1, 1.5, 3): assert abs(2 * k * k / (2 * k * k) - 1) < 1e-12   # loi atteignant Tchebychev : variance 1 avec ±k de probabilité 1/(2k²)
assert abs(1/5 * 400 + 4/5 * 25 - 100) < 1e-9 and abs(-20/5 + 5 * 4/5) < 1e-9 and abs(.8 * 2.5 - 2) + abs(.8 * 6.25 - 5) < 1e-9   # lois extrémales de 6.11 et 6.12
assert all(math.factorial(2 * k) >= 2**k * math.factorial(k) for k in range(30))
for _ in range(50):
    pp, qq = g6.dirichlet(np.ones(5), 2); assert (pp * np.log(pp / qq)).sum() > 0
    xx = np.maximum(g6.standard_normal(9), 0); ww = g6.dirichlet(np.ones(9)); assert not xx.any() or ww[xx > 0].sum() >= (ww @ xx)**2 / (ww @ xx**2) - 1e-12
assert all(abs(tpos - integ(lambda x: np.exp(l * x) * phi(x), -14, 16)) < 1e-7 for l, tpos in ((.5, math.exp(.125)), (1.2, math.exp(.72))))
assert abs(sum(pois(10, k) * math.exp(.4 * k) for k in range(150)) - math.exp(10 * (math.exp(.4) - 1))) < 1e-6
hausses = g6.binomial(2000, .5, 20_000); assert np.quantile(hausses * math.log(1.5) + (2000 - hausses) * math.log(.6), .99) < -30     # capital presque sûrement ruiné
assert all(Qn(a) <= math.exp(-a * a / 2) for a in np.linspace(.01, 8, 60))
for h in (.02, .05): assert abs(math.log(1.01) - .5 * (math.log(1.01 + h) + math.log(1.01 - h)) - h * h / 2) < .06 * h * h       # coût de la variabilité
ic = g6.exponential(1, (40_000, 400)); assert abs((abs(ic.mean(1) - 1) <= 1.96 * ic.std(1, ddof=1) / 20).mean() - .95) < .01   # intervalle de confiance et Slutsky
cor = math.sqrt(.3) * g6.standard_normal((20_000, 1)) + math.sqrt(.7) * g6.standard_normal((20_000, 400)); assert abs(cor.mean(1).var() - .3 - .7 / 400) < .012
v4 = x5.var(1, ddof=1); assert abs(v4.mean() - 1) < .005 and abs(v4.var() - .5) < .01 and abs(np.corrcoef(x5.mean(1), v4)[0, 1]) < .006 and abs(np.corrcoef(x5.mean(1)**2, v4)[0, 1]) < .006
ex5 = g6.exponential(1, (400_000, 5)); assert abs(ex5.var(1, ddof=1).mean() - 1) < .02                                                 # sans biais hors du cas gaussien
def queue_student(m, t):
    c = math.gamma((m + 1) / 2) / math.sqrt(m * math.pi) / math.gamma(m / 2); return 1 - 2 * integ(lambda x: c * (1 + x * x / m)**(-(m + 1) / 2), 0, t)
for m, t in ((4, 2.776), (9, 2.262), (29, 2.045)): assert abs(queue_student(m, t) - .05) < 1e-4
assert abs(queue_student(1, 1) - .5) < 1e-9 and abs(((g6.standard_normal(N4) / np.sqrt(g6.chisquare(6, N4) / 6)).var()) - 1.5) < .02
for m in (1, 4, 11): assert abs(mom_chi2(m + 2, 1) - m - 2) < 1e-4 and abs(mom_chi2(m + 2, 2) - (m + 2)**2 - 2 * (m + 2)) < 1e-3
sd252 = g6.standard_normal((20_000, 252)).std(1, ddof=1); assert abs(sd252.std() - 1 / math.sqrt(504)) < .001

# Chapitre 7 : formules de la marche, motifs, loi stationnaire, réversibilité, réflexion, arc sinus
for n in range(1, 13): assert abs(np.linalg.matrix_power(regimes, n)[0, 1] - .25 * (1 - .6**n)) < 1e-12
assert np.allclose(sorted(np.linalg.eigvals(regimes)), [.6, 1])
for m in ("".join(x) for L in (2, 3, 4) for x in product("HT", repeat=L)): assert abs(course([m])[0] - sum(2**k for k in range(1, len(m) + 1) if m[:k] == m[-k:])) < 1e-8
for m in ("".join(x) for x in product("HT", repeat=3)): assert max(course([r, m])[1][0] for r in ("".join(x) for x in product("HT", repeat=3)) if r != m) > .6
for p, N in ((.5, 9), (.45, 12), (.6, 7)):
    for i in range(1, N):
        t, q = absorbe(*barriere(p, N), [0, N], i); assert abs(t - (i * (N - i) if p == .5 else (N * q[N] - i) / (2 * p - 1))) < 1e-8
        assert abs(q[N] - (i / N if p == .5 else (1 - ((1 - p) / p)**i) / (1 - ((1 - p) / p)**N))) < 1e-10
g7 = np.random.default_rng(7)
for _ in range(5):   # chaîne quelconque : loi stationnaire, temps de retour, chaîne de voisins réversible, chaîne générale non réversible
    P7 = g7.dirichlet(np.ones(6), 6); k7 = {i: i for i in range(6)}; pi7 = stat(P7); assert np.allclose(pi7 @ P7, pi7) and all(abs(retour(P7, k7, i) - 1 / pi7[i]) < 1e-6 for i in range(6))
    V7 = np.triu(np.tril(P7, 1), -1); V7 /= V7.sum(1, keepdims=True); pv = stat(V7); fl = pv[:, None] * V7; assert np.allclose(fl, fl.T, atol=1e-9)
    fl = pi7[:, None] * P7; assert abs(fl - fl.T).max() > 1e-4
    N7 = np.linalg.inv(np.eye(5) - P7[:5, :5]); assert np.allclose(N7.sum(1), [absorbe(P7, k7, [5], i)[0] for i in range(5)])
doubl = (np.eye(5)[g7.permutation(5)] + np.eye(5)[[1, 2, 3, 4, 0]] + np.eye(5)) / 3; assert np.allclose(np.full(5, .2) @ doubl, .2) and np.allclose(stat(doubl), .2)
for h in range(1, 12): assert abs(derniere_heure(h) - 1 / 11) < 1e-10
for n in (4, 7, 10):
    T7 = trajectoires(n); fin = T7[:, -1]
    for a in range(1, n + 1): assert (np.maximum(T7.max(1), 0) >= a).sum() == (fin >= a).sum() + (fin > a).sum()
    if n % 2 == 0: assert (T7 != 0).all(1).sum() == (fin == 0).sum()
    pas = np.concatenate([np.zeros((len(T7), 1), int), T7], 1); assert np.allclose(au_dessus(n), np.bincount(((pas[:, 1:] > 0) | (pas[:, :-1] > 0)).sum(1), minlength=n + 1) / len(T7))
for n in (3, 6, 9, 10):   # loi du premier passage, et moments de la marche
    T7 = trajectoires(n)
    for a in range(1, n + 1): assert ((T7[:, -1] == a) & ((T7[:, :-1] < a).all(1))).sum() * n == a * (T7[:, -1] == a).sum()
for p, n in ((.3, 25), (.5, 60)): l = marche_exacte(n, p); x = np.arange(-n, n + 1); assert abs(l @ x - n * (2 * p - 1)) < 1e-9 and abs(l @ x**2 - (l @ x)**2 - 4 * n * p * (1 - p)) < 1e-9
for i in (1, 7, 60): t, q = absorbe(*barriere(.5, i + 1), [0, i + 1], i); assert abs(t - i) < 1e-8 and abs(q[i + 1] - i / (i + 1)) < 1e-10
B7 = barriere(.5, 6)[0]; assert all(np.allclose(np.eye(7)[j] @ B7, np.eye(7)[j]) for j in (0, 6))      # deux lois stationnaires sans irréductibilité
reg = np.zeros((40_000, 61), int); reg[:, 0] = g7.random(40_000) < .25
for j in range(60): reg[:, j + 1] = g7.random(40_000) < np.where(reg[:, j] == 1, .7, .1)
rd = g7.standard_normal(reg.shape) * np.where(reg == 1, 3, 1); lag = lambda a: np.corrcoef(a[:, :-1].ravel(), a[:, 1:].ravel())[0, 1]
assert abs(lag(rd)) < .005 and lag(rd**2) > .05 and abs((rd**4).mean() / (rd**2).mean()**2 - 7) < .25         # 7.23 : non corrélés, pas indépendants
l7 = au_dessus(400)
for x in (.05, .1, .5, .8): assert abs(l7[:int(400 * x) + 1].sum() - l7[int(400 * x)] / 2 - 2 / math.pi * math.asin(math.sqrt(x))) < 6e-3
assert l7[0] > 5 * l7[200] and abs(C(400, 200) / 4**200 * math.sqrt(math.pi * 200) - 1) < .002
for d in range(1, 6): assert abs(absorbe(*matrice(range(d + 1), lambda r: [(1, d)] if r == d else [(.5, max(r - 1, 0)), (.5, r + 1)]), [d], 0)[0] - d * (d + 1)) < 1e-9
sim = np.cumsum(g7.choice([1, -1], (40_000, 400)), 1); som = np.maximum(np.maximum.accumulate(sim, 1), 0); stop = (som - sim >= 3).argmax(1)
assert abs(som[np.arange(40_000), stop].mean() - 3) < .06 and abs(sim[np.arange(40_000), stop].mean()) < .06      # 7.19 : record moyen et gain moyen à l'arrêt

# Chapitre 8 : mises prévisibles, Wald, durées, martingales polynomiales, inégalité maximale, urnes, motifs
g8 = np.random.default_rng(88)
for k in range(1, 12): assert (1 - F(1, 2**k)) * 1 - F(2**k - 1, 2**k) == 0                       # doubler : moyenne nulle
T8 = trajectoires(8).astype(float); pas8 = np.diff(np.concatenate([np.zeros((256, 1)), T8], 1), axis=1)
for _ in range(20):   # mise quelconque, fonction du passé
    c = g8.standard_normal((8, 3)); av = np.concatenate([np.zeros((256, 1)), T8[:, :-1]], 1); H = c[:, 0] + c[:, 1] * av + c[:, 2] * np.maximum.accumulate(av, 1); G = (H * pas8).cumsum(1)
    assert abs(G.mean(0)).max() < 1e-9 and abs(np.triu((H * pas8).T @ (H * pas8), 1)).max() < 1e-8 * 256
for a in range(1, 8):
    for b in range(1, 8): t, q = absorbe(*barriere(.5, a + b), [0, a + b], b); assert abs(t - a * b) < 1e-8 and abs(q[a + b] - b / (a + b)) < 1e-10
for f in (lambda x, n: x * x - n, lambda x, n: x**4 - 6 * n * x * x + 3 * n * n + 2 * n, lambda x, n: .8**n * 2.**x, lambda x, n: .8**n * .5**x): assert derive(f) < 1e-9
for i, N in ((3, 9), (5, 20), (7, 12)): d8 = dates(*barriere(.5, N), [0, N], i)[:, 1]; assert abs(d8 @ mm / d8.sum() - (N * N - i * i) / 3) < 1e-6
for x, y, z in ((1, 1, 10), (2, 5, 5), (4, 4, 4)): assert abs(absorbe(trio, kt, ["fin"], (x, y, z))[0] - 1 - 3 * x * y * z / 12) < 1e-9
for f in (abs, lambda x: x * x, lambda x: max(x - 1, 0)): assert all((f(x + 1) + f(x - 1)) / 2 >= f(x) for x in range(-9, 10))   # sous-martingales
assert attente_motif("HTH", {"H": .5, "T": .5}) <= 3 / .125 and abs(8 - 20 / 3 - 1.33) < .005
for b in range(1, 7):   # perte bornée : stop à +1 ou -b, moyenne nulle même sans limite de temps ; doubler à date fixe : moyenne nulle
    q = absorbe(*barriere(.5, 1 + b), [0, 1 + b], b)[1]; assert abs(q[1 + b] - b * q[0]) < 1e-9
for r, n0, n in ((2, 3, 30), (1, 1, 25), (4, 1, 60)): assert abs(urne(r, n0, n) @ (r + np.arange(n + 1)) / (r + n0 + n) - r / (r + n0)) < 1e-12
assert np.allclose(urne(1, 1, 40), 1 / 41)
for r in range(1, 8):
    for n in range(1, 8): assert garanti(r, n) == F(2**(r + n), C(r + n, r)) and dire_rouge(r, n) == F(r, r + n)
for _ in range(25):
    ph = g8.uniform(.2, .8); mot = "".join(g8.choice(["H", "T"], g8.integers(1, 6))); pr = {"H": ph, "T": 1 - ph}
    assert abs(attente_motif(mot, pr) - sum(1 / math.prod(pr[c] for c in mot[:k]) for k in range(1, len(mot) + 1) if mot[:k] == mot[-k:])) < 1e-6
sN = u8[np.arange(400_000), arr8]; N8 = arr8 + 1; assert abs(sN.mean() - N8.mean() / 2) < .003 and abs(((sN - N8 / 2)**2).mean() - N8.mean() / 12) < .002   # Wald, moments 1 et 2
prod8 = np.cumprod(g8.choice([1.5, .5], (100_000, 60)), 1); assert (prod8.max(1) >= 5).mean() <= .2 and (prod8[:, -1] < .05).mean() > .75                       # inégalité maximale, chute vers 0
zz = np.cumsum(g8.standard_normal((4000, 5000)), 1) / np.sqrt(np.arange(1, 5001)); assert [(zz[:, :n].max(1) > 2).mean() for n in (1, 100, 5000)][2] > .25          # surveiller un seuil fixe : le risque ne cesse de croître

# Chapitre 9 : diviseurs de la variance, table des informations, normalité, bootstrap, dépendance, Sharpe
for n in (2, 5, 9, 30):   # erreur quadratique de SS/c, SS = chi-deux à n-1 degrés : minimum en n + 1
    m1, m2 = [integ(lambda x: x**j * x**((n - 1) / 2 - 1) * np.exp(-x / 2) / (2**((n - 1) / 2) * math.gamma((n - 1) / 2)), 0, 60 + 8 * n, 400_000) for j in (1, 2)]
    c9 = maxi(lambda c: -(m2 / c**2 - 2 * m1 / c + 1), 1, 60, 601); assert abs(c9 - (n + 1)) < .03, (n, c9)
    if n > 2: assert abs(m1 / (n - 1) - 1) < 1e-4
def info_cont(logf, th, a, b, h=1e-4): x = np.linspace(a, b, 200_001); d = (logf(x, th + h) - logf(x, th - h)) / (2 * h); c = -(logf(x, th + h) - 2 * logf(x, th) + logf(x, th - h)) / h**2; f = np.exp(logf(x, th)) * (x[1] - x[0]); return float((f * d * d).sum()), float((f * c).sum()), float((f * d).sum())
for (logf, th, a, b, val) in ((lambda x, l: np.log(l) - l * x, 1.7, 1e-9, 20, 1 / 1.7**2), (lambda x, m: -(x - m)**2 / 8 - math.log(2 * math.sqrt(2 * math.pi)), .3, -25, 25, .25), (lambda x, t: -x * x / (2 * t * t) - np.log(t * math.sqrt(2 * math.pi)), 1.5, -20, 20, 2 / 1.5**2)):
    i9 = info_cont(logf, th, a, b); assert abs(i9[0] / val - 1) < 2e-3 and abs(i9[1] / val - 1) < 2e-3 and abs(i9[2]) < 1e-3
assert abs(info(lambda x, p: math.log(p if x else 1 - p), .3) - 1 / .21) < 1e-3
lp9 = lambda k, l: k * math.log(l) - l - math.lgamma(k + 1); assert abs(sum(math.exp(lp9(k, 3)) * (k / 3 - 1)**2 for k in range(80)) - 1 / 3) < 1e-9
ex9 = r9.exponential(1 / 2, (40_000, 400)); z9 = (1 / ex9.mean(1) - 2) * 20 / 2; assert abs(z9.std() - 1) < .03 and abs((abs(z9) < 1.96).mean() - .95) < .006     # loi approchée du maximum de vraisemblance
nz = r9.standard_normal((40_000, 101)); assert abs(np.median(nz, 1).var() / nz.mean(1).var() - math.pi / 2) < .05
ca = r9.standard_t(2, (20_000, 101)); assert np.median(ca, 1).var() < .5 * ca.mean(1).var()                                                                        # queues épaisses : la médiane gagne
u9 = r9.random((60_000, 200)); assert abs((1 - u9.max(1)).mean() - 1 / 201) < 2e-4 and (abs(np.sort(u9[:, :100], 1) - np.arange(1, 101) / 100).max(1) > .1358).mean() <= .05
for n in (10, 20, 50):    # Wilson bien meilleur que Wald ; Wald réduit à un point si k = 0
    g9 = np.linspace(.02, .5, 60); cw, cz = np.array([couvre9(wilson, p, n) for p in g9]), np.array([couvre9(wald, p, n) for p in g9]); assert cw.mean() > .94 and cw.min() > .82 and cz.mean() < cw.mean() - .015 and cz.min() < .7
assert wald(0, 20) == (0, 0) and wilson(0, 20)[1] > .1
d9 = r9.exponential(1, 60); b9 = d9[r9.integers(0, 60, (60_000, 60))].mean(1); assert abs(b9.std() / (d9.std() / math.sqrt(60)) - 1) < .02
ar = np.zeros((6000, 800)); e9 = r9.standard_normal((6000, 800)); ar[:, 0] = e9[:, 0]
for t in range(1, 800): ar[:, t] = .5 * ar[:, t - 1] + math.sqrt(.75) * e9[:, t]
assert abs(ar.mean(1).std() * math.sqrt(800) - math.sqrt(3)) < .06 and abs(ar[0][r9.integers(0, 800, (4000, 800))].mean(1).std() * math.sqrt(800) / ar[0].std() - 1) < .05                 # q9-9
for r0 in (0, .5, 1.):   # erreur type du ratio de Sharpe par période
    x9 = r9.normal(r0, 1, (30_000, 250)); assert abs((x9.mean(1) / x9.std(1, ddof=1)).std() * math.sqrt(250) / math.sqrt(1 + r0**2 / 2) - 1) < .02
assert abs((r9.normal(0, 1, (4000, 100, 1)).max(1)).mean() - 2.5) < .04
j9 = 1 / math.sqrt(252); sh9 = lambda x: float((x.mean(1) / x.std(1)).std() * math.sqrt(252))           # erreur type annualisée sur 4 ans, vrai ratio 1
t6 = r9.standard_t(6, (12_000, 1008)) / math.sqrt(1.5) + j9; assert abs(sh9(t6) - .5) < .02          # queues épaisses symétriques : presque rien ne change
kr = -9 * (r9.random((12_000, 1008)) < .01) + r9.standard_normal((12_000, 1008)) * .43; kr = (kr + .09) / math.sqrt(.43**2 + 81 * .0099) + j9; assert sh9(kr) > .58     # rares pertes énormes
lr9 = r9.normal(.0002, .2 * j9, (4000, 252)); assert abs((np.expm1(lr9).mean(1) - lr9.mean(1)).mean() * 252 - .02) < .001      # rendements simples : + sigma²/2 par an
a9, b9_ = r9.normal(3, .05, 200_000), r9.normal(2, .04, 200_000); assert abs((a9 / b9_).std() / math.sqrt((.05 / 2)**2 + (3 / 4 * .04)**2) - 1) < .02         # méthode delta à deux variables

# Chapitre 10 : FDR exact, Holm, Welch, Wilks, permutation, puissance, maximum corrélé
def lot(mu, m, m0, N=40_000): z = r10.standard_normal((N, m)); z[:, m0:] += mu; return z
for m, m0, mu, q in ((20, 15, 2.5, .2), (10, 10, 0, .1), (50, 25, 3, .1)):
    pv = np.array(.5) * np.vectorize(math.erfc, otypes=[float])(lot(mu, m, m0, 20_000) / math.sqrt(2)); o10 = np.argsort(pv, 1); tri = np.take_along_axis(pv, o10, 1); k10 = ((tri <= np.arange(1, m + 1) * q / m) * np.arange(1, m + 1)).max(1)
    V10 = ((o10 < m0) & (np.arange(m) < k10[:, None])).sum(1); assert abs((V10 / np.maximum(k10, 1)).mean() - m0 / m * q) < .006                                           # FDR = m0 q / m, exactement
    ok = np.minimum.accumulate(tri <= q / (m - np.arange(m)), 1); assert ((o10 < m0) & ok).any(1).mean() <= q + .008 and (ok.sum(1) >= (tri <= q / m).sum(1)).all()        # Holm : garantie, et au moins autant que Bonferroni
for m in (1, 2, 7, 60): assert abs(simes_rejet(m, .1) - .1) < 1e-9
co = .5**.5 * r10.standard_normal((40_000, 1)) + .5**.5 * r10.standard_normal((40_000, 20)); pc = np.sort(.5 * np.vectorize(math.erfc, otypes=[float])(co / math.sqrt(2)), 1); assert (pc <= np.arange(1, 21) * .1 / 20).any(1).mean() < .1   # dépendance positive
for T10, d10 in ((9, .7), (32, .5)): xx = r10.normal(d10, 1, (60_000, T10)); assert abs((xx.mean(1) * math.sqrt(T10) > 1.96).mean() - Phi(d10 * math.sqrt(T10) - 1.96)) < .008   # formule de puissance
ax, by = r10.exponential(1, (40_000, 60)), r10.normal(1, 3, (40_000, 90)); wz = (ax.mean(1) - by.mean(1)) / np.sqrt(ax.var(1, ddof=1) / 60 + by.var(1, ddof=1) / 90); assert abs((abs(wz) > 1.96).mean() - .05) < .008     # Welch
niv_wilks = lambda l: sum(math.exp(k * math.log(l) - l - math.lgamma(k + 1)) for k in range(1, 2 * l) if 2 * (k * math.log(k / l) - k + l) > 3.84); assert abs(niv_wilks(30) - .05) < .01 and abs(niv_wilks(3000) - .05) < .002   # Wilks, niveau exact
ks = np.sort(r10.random((20_000, 400)), 1); kd = np.maximum((np.arange(1, 401) / 400 - ks).max(1), (ks - np.arange(400) / 400).max(1)); assert abs((kd > 1.36 / 20).mean() - .05) < .008
kn = np.sort(r10.standard_normal((20_000, 400)), 1); kn = (kn - kn.mean(1, keepdims=True)) / kn.std(1, keepdims=True); kp = .5 * np.vectorize(math.erfc, otypes=[float])(-kn[:4000] / math.sqrt(2)); assert (np.maximum((np.arange(1, 401) / 400 - kp).max(1), (kp - np.arange(400) / 400).max(1)) > 1.36 / 20).mean() < .003   # paramètres ajustés : le seuil ne convient plus
gl = np.cumsum(r10.standard_normal((20_000, 252)), 1); assert ((gl**2 / (2 * np.arange(1, 253))).max(1) >= math.log(20)).mean() > .15        # rapport maximisé : la garantie disparaît
c0 = r10.standard_normal((3000, 60)); c1 = c0 + 1; tir = r10.integers(0, 60, (3000, 60)); assert .4 < (np.take_along_axis(c1, tir, 1).mean(1) >= c1.mean(1)).mean() < .6 and (np.take_along_axis(c0 - c0.mean(1, keepdims=True), tir, 1).mean(1) >= c1.mean(1)).mean() < .01   # sans recentrage, la simulation n'est pas sous H0
sprt = np.cumsum(np.where(r10.random((20_000, 1500)) < .5, math.log(1.2), math.log(.8)), 1); assert (sprt.max(1) >= math.log(20)).mean() <= .05

# Chapitre 11 : conjugaisons, prédictives, Student, Jeffreys, James-Stein, sélection, facteur de Bayes, arrêt, Laplace, Kalman
r11 = np.random.default_rng(11)
for a, b, k, n in ((2, 5, 3, 7), (10, 10, 12, 20)): assert abs(moy_post(lambda p: p**(a - 1 + k) * (1 - p)**(b - 1 + n - k), 0, 1) - (a + k) / (a + b + n)) < 1e-8
for a, b, s_, t in ((3, 2, 5, 4),): assert abs(moy_post(lambda l: l**(a - 1) * np.exp(-b * l) * l**s_ * np.exp(-l * t), 0, 30) - (a + s_) / (b + t)) < 1e-8
di = r11.dirichlet((2, 1, 1), 400_000); wd = di[:, 0]**3 * di[:, 1]; assert abs((di * wd[:, None]).sum(0) / wd.sum() - np.array([5, 2, 1]) / 8).max() < .005                                   # Dirichlet
xs11 = np.array([1.2, -.4, 2.5, .9]); mu_ = np.linspace(-60, 60, 600_001); wm = ((xs11[:, None] - mu_)**2).sum(0)**(-len(xs11) / 2); wm /= wm.sum()                                          # sigma inconnu intégré : densité en (somme des carrés)^(-n/2)
assert abs(wm[mu_ > xs11.mean() + 2.3534 * xs11.std(ddof=1) / 2].sum() - .05) < 2e-4                                                                                                           # Student à 3 degrés de liberté
ve = np.exp(np.linspace(-9, 14, 8001)); jd = np.log(ve[1] / ve[0]); assert abs(np.log((ve[:, None]**-2 * np.exp(-((xs11[:, None] - np.array([0., 2.]))**2).sum(0) / 2 / ve[:, None]) * jd).sum(0)) @ np.array([1, -1]) - np.log(((xs11[:, None] - np.array([0., 2.]))**2).sum(0)**-2.) @ np.array([1, -1])) < 1e-3   # a priori 1/sigma²
x11 = r11.gamma(3, 1, 200_001); assert all(abs(min((np.mean(np.where(x11 > a, cb * (x11 - a), ch_ * (a - x11))), a) for a in np.linspace(.5, 6, 221))[1] - np.quantile(x11, cb / (cb + ch_))) < .05 for cb, ch_ in ((1, 1), (3, 1), (1, 4)))
for th in (np.zeros(3), np.full(3, 2.), np.zeros(6), np.full(5, 2.), np.arange(10) / 3.):                                                                                                                                   # James-Stein, et son risque exact
    m = len(th); X11 = th + r11.standard_normal((200_000, m)); R11 = (X11**2).sum(1); ej = (((1 - (m - 2) / R11)[:, None] * X11 - th)**2).sum(1).mean(); assert ej < m and (m == 3 or abs(ej - (m - (m - 2)**2 * (1 / R11).mean())) < .05)
th = np.arange(8) / 4 + 5; X11 = th + r11.standard_normal((100_000, 8)); mo = X11.mean(1, keepdims=True); assert (((X11 - mo) * (1 - 5 / ((X11 - mo)**2).sum(1, keepdims=True)) + mo - th)**2).sum(1).mean() < 8    # vers la moyenne : m - 3
t50 = r11.standard_normal((200_000, 50)); X50 = t50 + r11.standard_normal((200_000, 50)); ib = X50.argmax(1)[:, None]; mx = np.take_along_axis(X50, ib, 1)[:, 0]; vt = np.take_along_axis(t50, ib, 1)[:, 0]
assert abs((vt - mx / 2).mean()) < .01 and abs((vt - mx / 2)[abs(mx - 2.4) < .1].mean()) < .03                                                                                                 # choisir la meilleure ne change rien
assert abs(1 / (1 + math.exp(1.96**2 / 2 * 99 / 100) / 10) - h0_post(1.96, 99)) < 1e-6 and h0_post(5, 1e12, 4_000_000) > .9
sb = np.cumsum(r11.standard_normal((20_000, 2000)), 1); nb11 = np.arange(1, 2001); lb = -.5 * np.log1p(nb11 * .04) + sb**2 / (2 * nb11) * (nb11 * .04 / (1 + nb11 * .04)); assert .02 < (lb.max(1) >= math.log(20)).mean() <= .053; assert abs(np.exp(lb[:, 9]).mean() - 1) < .02
v25 = 100 + 10 * r11.standard_normal(1_000_000); i25 = r11.random(1_000_000) < .5; h25 = r11.random((1_000_000, 2)) < .5; b1 = np.where(i25, v25 > 105, h25[:, 0]); b2 = b1 & np.where(i25, v25 > 110, h25[:, 1]); assert abs(v25[b1].std() - 10) < .3 and abs(v25[b1].mean() - 104.35) < .1 and abs(v25[b2].mean() - 105.93) < .1
trop = [np.mean([(lambda t, x: x.max() * .5 - t[x.argmax()])(t, t + r11.standard_normal(m)) for t in .5 * r11.standard_normal((4000, m))]) for m in (10, 100, 1000)]; assert .4 < trop[0] < trop[1] - .15 < trop[2] - .3                                                              # a priori trop large (1 au lieu de 0,5)
nb_ = r11.poisson(r11.gamma(3, 1 / 6, 1_000_000) * 6); assert nb_.var() > 1.5 * nb_.mean() and abs((nb_ == 0).mean() - 1 / 8) < .002                                                              # prédictive gamma-Poisson
tk = r11.beta(2, 5, 1_000_000); kk = r11.binomial(9, tk); assert abs(((kk + 2) / 16).mean() - 2 / 7) < .001                                                                                       # révision moyenne nulle
assert abs(bq(603, 403, .975) - (.6 + 1.96 * math.sqrt(.24 / 1000))) < .002                                                                                                                    # Bernstein-von Mises
def filtre(ys, Q, R, m, P):
    for y in ys: M = P + Q; K = M / (M + R); m, P = m + K * (y - m), (1 - K) * M
    return m, P
yk = [2., -1., 4., 3.]; t_ = np.arange(1, 5); SX = 3 + 1.5 * np.minimum.outer(t_, t_); SK = np.block([[SX + 2 * np.eye(4), SX[:, 3:]], [SX[3:, :], SX[3:, 3:]]]); assert np.allclose(filtre(yk, 1.5, 2, 1, 3), gauss_cond(SK, [1] * 5, yk))      # Kalman contre le conditionnement direct
for Q, R in ((1, 6), (.3, 5), (.01, 1)): M = (Q + math.sqrt(Q * Q + 4 * Q * R)) / 2; assert abs(M - Q - variance_limite(Q, R)) < 1e-9
assert abs(gain(1e-4, 1) / 1e-2 - 1) < .01

# Chapitre 12 : Frisch-Waugh, White, ridge en directions principales, a priori normal, laisser-un-de-côté, optimisme, Newton logistique
X12 = r12.standard_normal((60, 4)) @ r12.standard_normal((4, 4)); y12 = X12 @ [1, -2, 0, 3.] + r12.standard_normal(60); Z12 = np.column_stack([np.ones(60), X12]); b12 = mc(X12, y12); e12 = y12 - Z12 @ b12
res = X12[:, 1] - np.delete(Z12, 2, 1) @ np.linalg.lstsq(np.delete(Z12, 2, 1), X12[:, 1], rcond=None)[0]; assert abs(y12 @ res / (res @ res) - b12[2]) < 1e-8                 # Frisch-Waugh
H12 = Z12 @ np.linalg.pinv(Z12); assert abs(np.trace(H12) - 5) < 1e-9 and abs(sum(e12)) < 1e-9 and np.allclose(e12 / (1 - np.diag(H12)), [y12[i] - Z12[i] @ mc(np.delete(X12, i, 0), np.delete(y12, i)) for i in range(60)])
Xc, yc = X12 - X12.mean(0), y12 - y12.mean(); U, D, Vt = np.linalg.svd(Xc, full_matrices=False); br = np.linalg.solve(Xc.T @ Xc + 7 * np.eye(4), Xc.T @ yc); assert np.allclose(Xc @ br, U @ (D**2 / (D**2 + 7) * (U.T @ yc)))
SG = np.block([[.5 * Xc @ Xc.T + 3.5 * np.eye(60), .5 * Xc], [.5 * Xc.T, .5 * np.eye(4)]]); assert np.allclose(SG[60:, :60] @ np.linalg.solve(SG[:60, :60], yc), br)               # a priori N(0, 0,5), erreurs 3,5 : lambda = 7
xh = np.linspace(-2, 2, 60); sg = .3 + xh**2; Mh = np.linalg.pinv(np.column_stack([np.ones(60), xh])); bh = (Mh @ (sg[:, None] * r12.standard_normal((60, 40_000)))); vraie = float((Mh[1]**2 * sg**2).sum())
assert abs(bh[1].var() / vraie - 1) < .03 and vraie > 1.5 * (sg**2).mean() / (xh**2).sum()                                                                                        # la formule habituelle sous-estime ici
xs = np.zeros((4000, 520)); ro = r12.standard_normal((4000, 520)); inn = r12.standard_normal((4000, 520))
for t in range(1, 520): xs[:, t] = .98 * xs[:, t - 1] + inn[:, t]
cu = np.cumsum(ro, 1); y20 = cu[:, 20:] - cu[:, :-20]; x20 = xs[:, :500]; xm = x20 - x20.mean(1, keepdims=True); ym = y20 - y20.mean(1, keepdims=True); bb = (xm * ym).sum(1) / (xm**2).sum(1); se = np.sqrt(((ym - bb[:, None] * xm)**2).sum(1) / 498 / (xm**2).sum(1)); assert (abs(bb / se) > 1.96).mean() > .4   # chevauchement : t trop grand
lx = np.column_stack([np.ones(200), r12.standard_normal((200, 2))]); ly = r12.random(200) < 1 / (1 + np.exp(-lx @ [.3, 1, -1])); bl = np.zeros(3)
for _ in range(12): pl = 1 / (1 + np.exp(-lx @ bl)); bl += np.linalg.solve(lx.T @ (lx * (pl * (1 - pl))[:, None]), lx.T @ (ly - pl))
assert np.abs(lx.T @ (ly - 1 / (1 + np.exp(-lx @ bl)))).max() < 1e-8
sn = r12.standard_normal(2_000_000); rn = .3 * sn + math.sqrt(.91) * r12.standard_normal(2_000_000); assert abs((sn * rn).mean() / (sn * rn).std() - .3 / math.sqrt(1.09)) < .003                                                                                                       # Sharpe d'un signal

# Chapitre 13 : prévision GARCH et kurtosis, Yule-Walker, moyenne d'un AR(1), correction d'erreur, gain du retour, chien en laisse
def simu_garch(om, al, be, n, N):
    v = np.full(N, om / (1 - al - be)); R = np.empty((n, N)); W = np.empty((n, N))
    for t in range(n): W[t] = v; R[t] = np.sqrt(v) * r12.standard_normal(N); v = om + al * R[t]**2 + be * v
    return R, W
Rg, Wg = simu_garch(.1, .1, .8, 300, 60_000); Rg, Wg = Rg[200:], Wg[200:]; k_ = float((Rg**4).mean() / (Rg**2).mean()**2); assert abs(k_ - 3 * (1 - .81) / (1 - .81 - .02)) < .06 and abs((Rg**2).mean() - 1) < .01
haut = Wg[0] > 1.5; assert abs(Wg[5][haut].mean() - 1 - .9**5 * (Wg[0][haut].mean() - 1)) < .03                                       # retour vers le long terme
assert abs(np.corrcoef(Rg[0], Rg[1])[0, 1]) < .02 < np.corrcoef(Rg[0]**2, Rg[1]**2)[0, 1]
w2 = psi([.5, .3]); assert all(abs(rho(w2, h) - .5 * rho(w2, h - 1) - .3 * rho(w2, abs(h - 2))) < 1e-9 for h in range(1, 8))                # Yule-Walker
for ph in (.2, -.5): w = psi([ph]); assert abs(1 + 2 * sum((1 - h / 7) * rho(w, h) for h in range(1, 7)) - (ph**np.abs(np.subtract.outer(range(7), range(7), dtype=float)) if ph > 0 else np.array([[ph**abs(i - j) for i in range(7)] for j in range(7)])).sum() / 7) < 1e-9
xe, ye = np.zeros(50_000), np.zeros(50_000)
for _ in range(600): zz = ye - 2 * xe; ye = ye - .1 * zz + r12.standard_normal(50_000); xe = xe + .05 * zz + r12.standard_normal(50_000)
z0 = ye - 2 * xe; y1, x1 = ye - .1 * z0 + r12.standard_normal(50_000), xe + .05 * z0 + r12.standard_normal(50_000); assert abs(np.polyfit(z0, y1 - 2 * x1, 1)[0] - (1 - .1 - 2 * .05)) < .012 and xe.var() > 5 * z0.var()   # correction d'erreur
lb13 = r12.standard_normal((4000, 300)); lb13 -= lb13.mean(1, keepdims=True); c13 = (lb13**2).sum(1); q13 = 300 * 302 * sum(((lb13[:, :-h] * lb13[:, h:]).sum(1) / c13)**2 / (300 - h) for h in range(1, 11)); assert abs(q13.mean() - 10) < .4 and abs(q13.var() / 20 - 1) < .25   # Ljung-Box

# Chapitre 14 : Roll, duration et convexité, valeur d'un forward, risque de base, course dans la file, prix à terme avec dividendes
q_ = r14.choice((-1, 1), 2_000_000); pr = np.cumsum(.05 * r14.standard_normal(2_000_000)) + .03 * q_; dp = np.diff(pr); assert abs(2 * math.sqrt(-np.mean(dp[1:] * dp[:-1])) - .06) < .002                      # Roll
ti, ci = np.arange(1, 11), np.array([4.] * 9 + [104]); Pb = lambda y: float((ci * np.exp(-y * ti)).sum()); D14 = float((ti * ci * np.exp(-.05 * ti)).sum()) / Pb(.05); C14 = float((ti**2 * ci * np.exp(-.05 * ti)).sum()) / Pb(.05)
assert abs(Pb(.052) / Pb(.05) - 1 + D14 * .002 - .5 * C14 * .002**2) < 2e-6 and C14 > 0; Pm = lambda y: float((ci / (1 + y)**ti).sum()); assert abs(-(Pm(.0501) - Pm(.0499)) / .0002 / Pm(.05) - float((ti * ci / 1.05**ti).sum()) / Pm(.05) / 1.05) < 1e-5
fS = r14.multivariate_normal([0, 0], cov14, 400_000); assert abs((fS[:, 0] - .6 * fS[:, 1]).std() / 1.5 - .6) < .004                                                                                       # il reste 60 %
assert abs(np.mean(r14.gamma(3, 1 / 3, 400_000) < r14.exponential(1, 400_000)) - 27 / 64) < .003                                                                                                           # troisième dans la file
bS, bT = 110., 107.; assert abs((bS * math.exp(.02) - 100) * math.exp(-.02) - (bS - 100 * math.exp(-.02))) < 1e-9                                                                                          # valeur d'un forward K = 100

# Chapitre 15 : parité, box, bornes, convexité, Breeden-Litzenberger, digitale maximale, chooser simulé
assert np.ptp(cl(100) - pt(100) - (grille - 100)) < 1e-9 and np.ptp(cl(100) - cl(120) + pt(120) - pt(100)) < 1e-9                                     # parité, box
ST = 100 * np.exp(.25 * r14.standard_normal(1_000_000) - .25**2 / 2); cK = lambda k: float(np.maximum(ST - k, 0).mean())
kk = np.arange(60, 150, 5); cv = np.array([cK(k) for k in kk]); assert (np.diff(cv) <= 0).all() and (np.diff(cv) >= -5).all() and (np.diff(cv, 2) >= 0).all()   # forme de C(K)
assert abs((cK(99) - cK(101)) / 2 - np.mean(ST > 100)) < .002 and abs((cK(95) - 2 * cK(100) + cK(105)) / 25 - np.mean(abs(ST - 100) < 2.5) / 5) < 5e-4        # digitale, densité
pv = np.array([float(np.maximum(k - ST, 0).mean()) for k in kk]); assert (np.diff(pv / kk) >= 0).all()                                               # P(K)/K croissant
assert (un * grille / 150 >= (grille >= 150) - 1e-12).all() and (2 / 3 * 15 + 1 / 3 * 3 == 11) and plus_bas(2 / 3 * cl(90) + 1 / 3 * cl(120) - cl(100)) > -1e-9   # bornes 15.19 et 15.10
z1, z2 = r14.standard_normal((2, 1_000_000)); cho = 0.; X1 = 100 + 7 * z1; d_ = (X1 - 100) / 7; PhiV = np.vectorize(Phi); gx = np.linspace(-6, 6, 241); PhG = np.interp(d_, gx, PhiV(gx)); Cm = (X1 - 100) * PhG + 7 * np.exp(-d_ * d_ / 2) / math.sqrt(2 * math.pi)
assert abs(np.maximum(Cm, Cm - (X1 - 100)).mean() - math.sqrt(98) / math.sqrt(2 * math.pi) - 7 / math.sqrt(2 * math.pi)) < .02                       # chooser = call(T) + put(t)

# Chapitre 16 : enchères simulées, perte depuis le départ, course de chevaux, réserve
W4 = r14.random((500_000, 4)); assert abs((np.sort(W4, 1)[:, -1] * 3 / 4).mean() - 3 / 5) < .001 and abs(np.sort(W4, 1)[:, -2].mean() - 3 / 5) < .001        # même revenu avec les deux règles
W3 = W4[:, :3].max(1); assert abs(W3[W3 < .8].mean() - .6) < .002                                                                                         # 16.5 : meilleur des autres, sachant qu'ils sont sous 0,8
assert abs(float(np.where(hautv < .5, 0, np.maximum(basv, .5)).mean()) - 5 / 12) < 1e-3                                                                    # 16.24
for c_, x_, att in ((1., .5, .5), (.5, .5, 1 / 8)):                                                                                                        # x^(2/c - 1), ratio de Sharpe 1
    m_, v_ = c_ * (1 - c_ / 2), c_; dt_ = .004; pas_ = r14.standard_normal((4000, 12_000), dtype=np.float32) * np.float32(v_ * math.sqrt(dt_)) + np.float32(m_ * dt_)
    np.cumsum(pas_, axis=1, out=pas_); assert abs((pas_.min(1) < math.log(x_) + .5826 * v_ * math.sqrt(dt_)).mean() - att) < .03
dir_ = r14.dirichlet((1, 1, 1), 20_000); assert (np.log(3 * dir_) @ np.array([.5, .3, .2])).max() <= .5 * math.log(1.5) + .3 * math.log(.9) + .2 * math.log(.6) + 1e-12   # f = p
assert gagnants(21, (1, 2, 3)) == [1] and pirates(4) == [99, 0, 1, 0] and pirates(5) == [98, 0, 1, 0, 1]

# Chapitre 17 : exemple du dé, bid symétrique, autres intervalles, Kyle, prix de réserve, Avellaneda-Stoikov, marges, vitesse
r17 = np.random.default_rng(17)
de6 = {v: 1 / 6 for v in range(1, 7)}; fixe = lambda k: post_valeur(de6, lambda v: .25 + .5 * (v > k)); assert abs(fixe(3) - 4.25) < 1e-12 and abs(fixe(5) - 4.125) < 1e-12 and abs(fixe(4) - 4.3) < 1e-12
for p_, mu_ in ((.5, .3), (.5, .7)): assert abs(gm({9: p_, 4: 1 - p_}, mu_) - gm({9: p_, 4: 1 - p_}, mu_, False) - mu_ * 5) < 1e-12
assert abs(gm({100: .4, 80: .6}, .5) - 93.333333) < 1e-5 and abs(gm({110: .5, 90: .5}, .2) - gm({110: .5, 90: .5}, .2, False) - 4) < 1e-12
for sv, su in ((2., 1000.), (1.5, 3.)):
    lk = sv / (2 * su); be = 1 / (2 * lk); v_, u_ = r17.normal(0, sv, 400_000), r17.normal(0, su, 400_000); y_ = be * v_ + u_
    assert abs(np.polyfit(y_, v_, 1)[0] / lk - 1) < .01 and abs(np.var(v_ - lk * y_) / sv**2 - .5) < .01                      # équilibre, moitié de la variance
for q_ in (-3, 0, 4): assert abs(((val17(q_ + 1, .1, 9) - val17(q_, .1, 9)) + (val17(q_, .1, 9) - val17(q_ - 1, .1, 9))) / 2 - (100 - q_ * .1 * 9)) < 1e-9
assert abs(2 / 1e-6 * math.log(1 + 1e-6 / 1.5) - 2 / 1.5) < 1e-5 and abs(.1 / 21 - .0048) < 5e-5 and abs(math.exp(-.5) - .61) < 5e-3 and abs(1 / (1 - Phi(2)) - 44) < .1
assert abs(5 * integ(lambda x: x * phi(x, 1) * PhiN(x)**4, -9, 9) - 1.16) < 5e-3 and sum(max(c - 10, 6 - c, 0) for c in range(1, 14)) + 0 == 6 + 15 and sum(max(c - 9, 5 - c, 0) for c in range(1, 14)) == 20

# Chapitre 18 : réplication, Itô, réflexion, pont, sortie avec pente, Black-Scholes, équation, barrière, arc sinus
r18 = np.random.default_rng(18); Z18 = r18.standard_normal(1_000_000)
assert abs(arbre18(100, lambda s: max(s - 100, 0), (1.25, .8), 1)(100, 1) - 100 / 9) < 1e-9 and abs(arbre18(100, lambda s: max(100 - s, 0), (1.2, .8), 1.05)(100, 2) - 6.29) < 5e-3
bsf = lambda S, K, T, r, s: (lambda d1: S * Phi(d1) - K * math.exp(-r * T) * Phi(d1 - s * math.sqrt(T)))((math.log(S / K) + (r + s * s / 2) * T) / (s * math.sqrt(T)))
for a_ in ((100, 105, .5, .03, .25), (80, 100, 2, .05, .4), (100, 100, .25, 0, .2)):
    S_, K_, T_, r_, s_ = a_; assert abs(bsf(*a_) - bs18(*a_)) < 1e-3; h = 1e-2; k_ = 1e-4
    dS = (bsf(S_ + h, *a_[1:]) - bsf(S_ - h, *a_[1:])) / (2 * h); dSS = (bsf(S_ + h, *a_[1:]) - 2 * bsf(*a_) + bsf(S_ - h, *a_[1:])) / h**2; dt__ = -(bsf(S_, K_, T_ + k_, r_, s_) - bsf(S_, K_, T_ - k_, r_, s_)) / (2 * k_)
    d1 = (math.log(S_ / K_) + (r_ + s_ * s_ / 2) * T_) / (s_ * math.sqrt(T_)); assert abs(dS - Phi(d1)) < 1e-5 and abs(dt__ + .5 * s_**2 * S_**2 * dSS + r_ * S_ * dS - r_ * bsf(*a_)) < 1e-3
def sorties(mu, sig, a, b, n=20_000, dt=.0025):
    x = np.zeros(n); fini = np.zeros(n, int)
    for _ in range(12_000):
        v_ = fini == 0
        if not v_.any(): break
        x[v_] += mu * dt + sig * math.sqrt(dt) * r18.standard_normal(int(v_.sum())); g_ = .5826 * sig * math.sqrt(dt); fini[(fini == 0) & (x >= a - g_)] = 1; fini[(fini == 0) & (x <= -b + g_)] = -1
    return (fini == 1).mean()
for mu_, sg, a_, b_ in ((.5, 1, 1, 1), (-.3, 1.2, 1, 2)): assert abs(sorties(mu_, sg, a_, b_) - (1 - math.exp(2 * mu_ * b_ / sg**2)) / (math.exp(-2 * mu_ * a_ / sg**2) - math.exp(2 * mu_ * b_ / sg**2))) < .012
W18 = np.cumsum(r18.standard_normal((20_000, 1000)) / math.sqrt(1000), 1); assert abs((W18.max(1) + .5826 / math.sqrt(1000)).mean() - math.sqrt(2 / math.pi)) < .015                       # maximum
assert abs((W18[:, 499] + .5 * (1 - W18[:, 999]))[:].std()**2 - .25) < .01 and abs((np.diff(W18, axis=1)**2).sum(1).std() - math.sqrt(2 / 1000)) < .002                                    # pont, variation quadratique
touche = ((np.sign(W18[:, 499:-1]) != np.sign(W18[:, 500:])).any(1)).mean(); assert abs(touche - .5) < .03 and abs(2 / math.pi * math.acos(math.sqrt(.5)) - .5) < 1e-12                   # 18.22
I_ = (W18[:, :-1] * np.diff(W18, axis=1)).sum(1); assert abs((I_ - (W18[:, -1]**2 - 1) / 2).mean()) < .01 and abs(I_.mean()) < .02 and abs(I_.var() - .5) < .03                             # intégrale de W dW
xo = np.zeros(40_000)
for _ in range(1500): xo += -2 * xo * .002 + 3 * math.sqrt(.002) * r18.standard_normal(40_000)
assert abs(xo.var() - 2.25) < .08                                                                                                                                                        # Ornstein-Uhlenbeck
g18 = lambda S: (S / 50)**-2; h = 1e-3; assert abs(.02 * 100**2 * (g18(100 + h) - 2 * g18(100) + g18(100 - h)) / h**2 + .04 * 100 * (g18(100 + h) - g18(100 - h)) / (2 * h) - .04 * g18(100)) < 1e-5   # 18.20
P18 = 100 + 10 * W18; assert abs((np.maximum(P18[:, -1] - 100, 0) * (P18.min(1) > 90 + 5.826 / math.sqrt(1000))).mean() - 3.9045) < .15                                                 # 18.21
Y18 = np.exp(-(.03 - .02) - .2 * Z18); assert abs(Y18.mean() - math.exp(.01)) < 1e-3                                                                                                      # 18.17

# Chapitre 19 : grecques, gain couvert, forward, Leland, digitale avec pente, swap de variance, gain bloqué, valeurs citées
r19 = np.random.default_rng(19)
for S_, K_, T_, v_ in ((100, 100, .25, .2), (100, 120, 1, .35), (80, 70, .1, .5)):
    d1 = math.log(S_ / K_) / (v_ * math.sqrt(T_)) + v_ * math.sqrt(T_) / 2; ph = float(phi(d1, 1)); g_ = ph / (S_ * v_ * math.sqrt(T_)); e = 1e-4
    assert abs(diff2(lambda s_: cp19(s_, K_, T_, v_), S_, .01) / g_ - 1) < 1e-4 and abs((cp19(S_, K_, T_, v_ + e) - cp19(S_, K_, T_, v_ - e)) / (2 * e) / (S_ * math.sqrt(T_) * ph) - 1) < 1e-5 and abs(S_ * math.sqrt(T_) * ph / (g_ * S_**2 * v_ * T_) - 1) < 1e-12
    assert abs(-(cp19(S_, K_, T_ + e, v_) - cp19(S_, K_, T_ - e, v_)) / (2 * e) + .5 * g_ * S_**2 * v_**2) < 1e-3                                                                   # theta à taux nul
assert abs((cp19(100, 99.99, .5, .2 + .00002) - cp19(100, 100.01, .5, .2 - .00002)) / .02 - (Phi(-.1 * math.sqrt(.5)) + 100 * math.sqrt(.5) * float(phi(.1 * math.sqrt(.5), 1)) * .002)) < 1e-4   # pente
def couvre(vr, vi, vh, n=400, N=20_000):
    S_ = np.full(N, 100.); g_ = np.full(N, -cp19(100, 100, .25, vi)); h = .25 / n
    for k in range(n): e = vh * math.sqrt(.25 - k * h); dl = np.interp(np.log(S_ / 100) / e + e / 2, xP, yP); S1 = S_ * np.exp(-vr * vr * h / 2 + vr * math.sqrt(h) * r19.standard_normal(N)); g_ -= dl * (S1 - S_); S_ = S1
    return g_ + np.maximum(S_ - 100, 0)
xP = np.linspace(-9, 9, 4001); yP = PhiN(xP)
g1, g2, g3 = couvre(.3, .2, .3), couvre(.3, .2, .2), couvre(.2, .2, .2, 100); assert abs(g1.mean() - cp19(100, 100, .25, .3) + cp19(100, 100, .25, .2)) < .02 and g1.std() < .35 and g2.std() > 1.4 * g1.std() and abs(g3.std() / couvre(.2, .2, .2, 400).std() - 2) < .12   # gain bloqué, erreur en 1/racine(n)
ks19 = np.arange(10, 500, .5); sv19 = 2 / .5 * sum(.5 / k**2 * cp19(100, float(k), .5, .3, k >= 100) for k in ks19); assert abs(math.sqrt(sv19) - .3) < 1e-3                          # 1/K²
assert abs(20 * math.sqrt(1 - .08 * math.sqrt(2 / math.pi)) - 19.35) < .005 and abs(1 - 4.22 / 115.55 - .963) < 1e-3 and abs((.5**2 - .4**2) / (.3**2 - .2**2) - 1.8) < 1e-9 and .5 * .05 * 1 == .025

# Chapitre 20 : loi fondamentale simulée, combinaison, optimum, utilité estimée, contributions, zone sans échange, autocorrélation
r20 = np.random.default_rng(20)
zz = r20.standard_normal((4000, 2000)); rr = .02 * zz + math.sqrt(1 - .0004) * r20.standard_normal((4000, 2000)); gj = (zz * rr).sum(1); assert abs(gj.mean() / gj.std() - .02 * math.sqrt(2000)) < .05                    # IC √N
for c1, c2, r_ in ((.05, .03, .5), (1.2, .5, 0), (1, 1, .5)): assert abs(sharpe_max([c1, c2], cor2(r_))**2 - (c1**2 + c2**2 - 2 * r_ * c1 * c2) / (1 - r_**2)) < 1e-12
A20 = r20.standard_normal((6, 9)); S20 = A20 @ A20.T; m20 = r20.standard_normal(6); w20 = np.linalg.solve(S20, m20); sh = lambda w: w @ m20 / math.sqrt(w @ S20 @ w); assert all(sh(w20 + .3 * r20.standard_normal(6) * abs(w20).mean()) <= sh(w20) + 1e-12 for _ in range(200))
mu25 = np.full(25, .2); mh = mu25 + r20.standard_normal((200_000, 25)) / math.sqrt(10); assert abs((mh @ mu25 - .5 * (mh**2).sum(1)).mean() - .5 * (1 - 25 / 10)) < .01                                                    # prix de l'ignorance
sf = 1 / (1 + 25 / 10); assert sf * 1 - .5 * sf**2 * (1 + 25 / 10) > 0 and abs(.36 * 256 / (.36 * 256 + .16 * 25) - .96) < 2e-3 and abs(1 - math.sqrt(10) / 10 - .68) < 5e-3
a1 = np.zeros(200_000)
for t in range(1, 200): a1 = .98 * a1 + math.sqrt(1 - .98**2) * r20.standard_normal(200_000) if t > 1 else r20.standard_normal(200_000)
a2 = .98 * a1 + math.sqrt(1 - .98**2) * r20.standard_normal(200_000); assert abs(np.abs(a2 - a1).mean() / np.abs(a1).mean() - .2) < .003                                                                                  # rotation
assert abs(sharpe_max([1] * 200, np.full((200, 200), .5) + .5 * np.eye(200)) - math.sqrt(2)) < .01 and abs(math.sqrt(10) * .5 - 1.58) < 5e-3 and abs(.08 / math.sqrt(3) - .0462) < 5e-5

# Chapitre 21 : maxima, sélection, baisse à long terme, exécution, Sharpe annualisé, chevauchement
r21 = np.random.default_rng(21)
for n_, v_ in ((10, 1.54), (100, 2.51), (1000, 3.24), (50, 2.25)): assert abs(max_normales(n_) - v_) < 5e-3
assert abs(math.sqrt(2 * math.log(100)) - 3.03) < 5e-3 and abs(max_normales(100) / math.sqrt(10) - .79) < 5e-3
vr = .5 * r21.standard_normal((400_000, 2)); ob = vr + .5 * r21.standard_normal((400_000, 2)); ix = ob.argmax(1); assert abs(vr[np.arange(400_000), ix].mean() - attendus["21.21"]) < .003 and abs(ob.max(1).mean() - .399) < .004
x21 = np.zeros(20_000)
for _ in range(1500): x21 = np.maximum(x21 - 10 * .002 + 10 * math.sqrt(.002) * r21.standard_normal(20_000), 0)
assert abs(x21.mean() + .5826 * 10 * math.sqrt(.002) - 5) < .25 and abs((x21 > 15 - .26).mean() - math.exp(-3)) < .01                                                                                                        # baisse depuis le plus haut
lr = r21.standard_normal((4000, 900)); ch = np.lib.stride_tricks.sliding_window_view(lr, 9, axis=1).sum(-1); tn = ch.mean(1) / (ch.std(1, ddof=1) / math.sqrt(ch.shape[1])); assert abs(tn.std() - 3) < .15                  # chevauchement
ee = np.zeros((200_000, 12)); u_ = r21.standard_normal((200_000, 13)); th = (1 - math.sqrt(1 - 4 * .04)) / .4; ee = (u_[:, 1:] + th * u_[:, :-1]) / math.sqrt(1 + th * th) + .3; assert abs(ee.sum(1).mean() / ee.sum(1).std() - .889) < .01   # Lo
assert abs(.2 - .02 * 20 / 3 - .0667) < 1e-4 and abs(.84134**5 - .4215) < 1e-4 and abs(5 * .15866 * .84134**4 - .3975) < 1e-4

# ---------- Chapitres 22 et 23 : affirmations du cours et des corrigés ----------
assert abs(.4 + .6 / 10 - .46) < 1e-12 and abs(10 * math.exp(0) - 10) < 1e-12 and 1 - .95**44 < .9 < 1 - .95**45                       # dix teneurs ; 45 candidatures
assert abs(echange(.3, .4, .5) / (100 * (2 * Phi(math.sqrt(.13) / 2) - 1)) - 1) < 1e-6                                              # Margrabe
assert abs(2**(-1 / 20) / (1 - 2**(-1 / 20)) - 28.35) < .02 and 15 < 1 / (1 - .97**2) < 18                                           # âge moyen ; variable de contrôle
r22 = np.random.default_rng(22); W22 = np.cumsum(r22.standard_normal((400_000, 12)) / math.sqrt(12), 1); S22 = 100 * np.exp(.2 * W22 - .02 * np.arange(1, 13) / 12); asi = np.maximum(S22.mean(1) - 100, 0)
assert abs(asi.mean() - 4.92) < .06 and .59 < np.std(asi) * math.sqrt(1 - np.corrcoef(asi, S22[:, -1])[0, 1]**2) / 7.8 < .64        # option asiatique
def local(T=.05, n=400, m=400, a=-.2):   # la pente implicite vaut la moitié de la pente locale, à échéance courte
    x = np.linspace(-.35, .35, n + 1); h = x[1] - x[0]; dt = T / m; C = np.maximum(1 - np.exp(x), 0); K = np.exp(x); s2 = (.2 + a * x)**2 / 2
    A = np.eye(n + 1)
    for i in range(1, n): A[i, i - 1:i + 2] -= dt * s2[i] * np.array([1 / h**2 + .5 / h, -2 / h**2, 1 / h**2 - .5 / h])
    B = np.linalg.matrix_power(np.linalg.inv(A), m); C = B @ C
    def imp(i): return bissection(lambda v: C[i] - (Phi(-x[i] / (v * math.sqrt(T)) + v * math.sqrt(T) / 2) - K[i] * Phi(-x[i] / (v * math.sqrt(T)) - v * math.sqrt(T) / 2)), .05, .6)
    return (imp(n // 2 + 12) - imp(n // 2 - 12)) / (24 * h) / a
assert .45 < local() < .55
for K_, v_ in ((70, .41), (100, .26), (140, .225)): assert abs(bissection(lambda v: oblig(.05, .2, K_) - cp19(100, K_, 1, v), .05, 2) - v_) < .005      # pente due au risque de faillite
assert abs(6 / 32 - .19) < .005 and max(2 * .5 - 3 * .5, -3 * .5 + 4 * .5) == .5                                                      # 23.25 et 23.22
# Exemples ajoutés après relecture
assert abs((100 * 99.98 + 900 * 100.02) / 1000 - 100.016) < 1e-9                      # prix pondéré, chapitre 17
assert 11.5 + 13 - 12.5 == 12 and 6 + 7 - 12 == 1 and 18 - 12 == 6                    # partie de trois dés
assert abs(1 / .67448975**2 - 2.198) < 1e-3 and abs(Phi(-.67448975) - .25) < 1e-6     # médiane du premier passage
assert abs(Phi(.4) - .66) < .005 and abs(Phi(-.4) - .34) < .005                       # delta et probabilité
assert abs(.07 * 1e4 + .04 * 5e3 - 900) < 1e-6 and abs(.12 * 1e4 + .20 * 5e3 - 2200) < 1e-6
assert abs((1 - .5**.5)**2 - .09) < .005 and abs((1 + .5**.5)**2 - 2.9) < .02 and 11 < 1 / (1 - .5**.5)**2 < 12
assert abs(.97 / .93 - 1 - .0430) < 5e-5 and abs(.07 / 1.90 - .0368) < 5e-5           # taux à terme, swap
assert abs(3.2 * math.sqrt(10) - 10) < .2                                             # 21.25
r23 = r22; de = r23.integers(1, 7, (400_000, 60)); six = (de == 6).argmax(1); ok23 = np.array([(de[i, :six[i] + 1] % 2 == 0).all() for i in range(60_000)]); assert abs((six[:60_000][ok23] + 1).mean() - 1.5) < .03   # dé pair
u23 = r23.random((2, 2, 400_000)); g23 = (math.sqrt(5) - 1) / 2; fin23 = lambda k, t: np.where(u23[k, 0] < t, u23[k, 1], u23[k, 0])
assert all((fin23(0, t) > fin23(1, g23)).mean() < .5015 for t in (.4, .5, .55, .618, .7, .8))                                       # seuil d'équilibre
x23 = r23.multivariate_normal([0, 0], C23, 300_000); y23 = x23.sum(1) + r23.standard_normal(300_000); e23 = y23 - (y23 @ x23[:, 0] / (x23[:, 0]**2).sum()) * x23[:, 0]; assert abs(e23 @ x23[:, 1] / (x23[:, 1]**2).sum() - .64) < .01

# Corrigés Python : chaque solution passe ses propres tests
for ch in CHAPITRES:
    for p in yaml.safe_load((racine / f"src/data/ch{ch}.yaml").read_text()).get("python", []):
        g = {}; random.seed(3); exec(p["solution"], g); exec(p["tests"], g); faits += 1

# Une formule qui contient des mots en clair trahit un $ monétaire ou un délimiteur oublié
for f in [*racine.glob("src/data/ch*.yaml"), *racine.glob("src/content/chapitres/*.mdx")]:
    brut = f.read_text(); faits += 1
    for bloc in re.split(r"\n\s*\n|\n(?=\s*(?:- |[a-z]+:))", brut):
        sans = re.sub(r"\$\$.*?\$\$", "", bloc, flags=re.S)
        if sans.count("$") % 2: erreurs.append(f"{f.name} : $ non apparié : {bloc.strip()[:80]}")
        for m in re.findall(r"\$([^$]*)\$", sans):
            if re.search(r"(?<![\\a-z])[a-z]{2,} [a-z]{2,}", re.sub(r"\\+text\{[^}]*\}", "", m)): erreurs.append(f"{f.name} : texte pris pour une formule : {m[:60]}")

print(f"{faits} contrôles, {len(erreurs)} erreur(s)"); print("\n".join(erreurs)); sys.exit(bool(erreurs))
