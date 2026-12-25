"""Grille de score : regroupements, WoE, régression logistique, points, contrôles.

Événement : prêt passé en perte dans les 120 mois après le versement (fenêtre de 60 mois en comparaison).
Construction : prêts 2010-2012 (70 %), vérification : les 30 % restants, test : 2013-2014, jamais utilisés.
Lancer après 02_preparer.py. Les tableaux vont dans tables/.
"""
from pathlib import Path
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.ensemble import HistGradientBoostingClassifier

R = Path(__file__).resolve().parents[1]
T = R / "tables"
rng = np.random.default_rng(2026)
HORIZON = 120

d = pd.read_parquet(R / "data/02_propre/prets.parquet")
d = d[d.annee.between(2010, 2014)].copy()
d["date_versement"] = pd.to_datetime(d.date_versement)
# fenêtre de 120 mois complète au 30/09/2026 (écarte aussi quelques dates de versement dans le futur)
d = d[d.date_versement <= pd.Timestamp("2016-09-30")].reset_index(drop=True)
for h in (60, HORIZON):
    d[f"perte_{h}"] = (d.mois_avant_perte <= h).astype(int)
d["perte"] = d[f"perte_{HORIZON}"]
d["perdu"] = d.montant_perdu.where(d.perte == 1, 0.0).fillna(0.0)
d["montant_prete"] = d.montant

# 1. Regroupements lisibles, fixés à partir du métier et de la construction seulement
SECTEURS = {"44": "Commerce de détail", "45": "Commerce de détail", "42": "Commerce de gros",
            "72": "Hôtels et restaurants", "31": "Industrie", "32": "Industrie", "33": "Industrie",
            "23": "Construction", "48": "Transport", "49": "Transport", "62": "Santé",
            "54": "Services aux entreprises", "56": "Services aux entreprises", "51": "Services aux entreprises",
            "52": "Finance et immobilier", "53": "Finance et immobilier", "11": "Agriculture",
            "71": "Loisirs et services personnels", "81": "Loisirs et services personnels"}
d["secteur"] = d.secteur.map(SECTEURS).fillna("Autres")
TRANCHES = ["jusqu'à 25 000", "25 001 à 50 000", "50 001 à 150 000", "150 001 à 350 000", "350 001 à 1 million", "plus d'1 million"]
d["montant"] = pd.cut(d.montant, [0, 25_000, 50_000, 150_000, 350_000, 1_000_000, np.inf], labels=TRANCHES).astype(str)
d["emplois"] = pd.cut(d.emplois.fillna(0), [-1, 0, 5, 20, np.inf],
                      labels=["0 ou non renseigné", "1 à 5", "6 à 20", "plus de 20"]).astype(str)
VARIABLES = ["montant", "type_credit", "garantie", "anciennete", "secteur", "forme", "emplois"]
# Emplois : déclarés par la banque, jamais vérifiés par la SBA, et "0 ou non renseigné" sort moins risqué que "1 à 5".
# On ne pourrait pas l'expliquer à un comité : la variable est testée mais écartée de la grille.
ECARTEES = ["emplois"]
MINIMUM = 500  # sous 500 prêts à la construction, une modalité reçoit un poids neutre

# 70 / 30 tiré avec l'empreinte de chaque ligne : le partage ne change pas d'un lancement à l'autre
est_app = (d.annee <= 2012) & (d.cle.str[:8].map(lambda c: int(c, 16)) % 100 < 70)
app, verif, test = d[est_app].copy(), d[(d.annee <= 2012) & ~est_app].copy(), d[d.annee >= 2013].copy()

# 0. Quand les pertes arrivent, selon le montant : la raison de la fenêtre de 120 mois (prêts 2010-2012 seulement, le test n'est pas regardé)
GROS = 350_000  # sert à décrire les gros prêts, pas à décider
c0 = d[d.annee <= 2012]
mois = [12, 24, 36, 48, 60, 72, 84, 96, 108, 120]
g = c0.groupby("montant").mois_avant_perte
courbe = pd.DataFrame({m: g.apply(lambda s, m=m: (s <= m).mean()) for m in mois}).loc[TRANCHES]
courbe.loc["ensemble"] = [(c0.mois_avant_perte <= m).mean() for m in mois]
courbe.rename_axis("montant").to_csv(T / "quand_arrivent_les_pertes.csv")
print((courbe * 100).round(1).to_string())
tailles = {"350 000 $ au plus": c0[c0.montant_prete <= GROS], "plus de 350 000 $": c0[c0.montant_prete > GROS], "tous": c0}
vues = pd.DataFrame([dict(prets=n, a_5_ans=(x.mois_avant_perte.dropna() <= 60).mean(), a_10_ans=(x.mois_avant_perte.dropna() <= 120).mean(),
                          encore_en_cours=(x.statut == "EXEMPT").mean(), soldes_avant_5_ans=(x.mois_avant_solde <= 60).mean()) for n, x in tailles.items()])
vues.to_csv(T / "pertes_vues_selon_la_fenetre.csv", index=False); print(vues.round(3).to_string(index=False))
# risque de l'année, parmi les prêts ni remboursés ni perdus au début de l'année
lignes = []
for n, x in tailles.items():
    fin = x.mois_avant_perte.fillna(np.inf).combine(x.mois_avant_solde.fillna(np.inf), min)
    for a in range(1, 11):
        lignes.append(dict(prets=n, annee=a, vivants=int((fin > 12 * (a - 1)).sum()),
                           perdus=int(((x.mois_avant_perte > 12 * (a - 1)) & (x.mois_avant_perte <= 12 * a)).sum())))
annuel = pd.DataFrame(lignes); annuel["risque"] = annuel.perdus / annuel.vivants
annuel.to_csv(T / "risque_par_annee.csv", index=False); print(annuel.pivot(index="annee", columns="prets", values="risque").round(4).to_string())


def poids(df, v, y="perte"):
    """WoE = ln(part des prêts sans perte / part des prêts perdus). Positif = moins risqué."""
    t = df.groupby(v)[y].agg(prets="size", pertes="sum")
    bons, mauvais = t.prets - t.pertes, t.pertes
    t["taux_perte"] = t.pertes / t.prets
    t["woe"] = np.log(((bons + 0.5) / bons.sum()) / ((mauvais + 0.5) / mauvais.sum()))
    t.loc[t.prets < MINIMUM, "woe"] = 0.0
    t["iv"] = (bons / bons.sum() - mauvais / mauvais.sum()) * t.woe
    return t


tables = {v: poids(app, v) for v in VARIABLES}
iv = pd.DataFrame({f"iv_{h}_mois": {v: poids(app, v, f"perte_{h}").iv.sum() for v in VARIABLES} for h in (60, HORIZON)})
iv = iv.sort_values(f"iv_{HORIZON}_mois", ascending=False)
iv.rename_axis("variable").to_csv(T / "valeur_information.csv"); print("\nIV\n", iv.round(3).to_string())
RETENUES = [v for v in iv.index if iv.loc[v, f"iv_{HORIZON}_mois"] >= 0.02 and v not in ECARTEES]  # seuil d'usage : 0,02


def en_woe(df, tab=None, cols=None):
    # une modalité jamais vue à la construction reçoit un poids neutre (0)
    tab = tab or tables
    return pd.DataFrame({v: df[v].map(tab[v].woe).fillna(0.0) for v in (cols or RETENUES)}, index=df.index)


modele = sm.Logit(app.perte, sm.add_constant(en_woe(app))).fit(disp=0)
print("\nCoefficients (tous doivent être négatifs)\n", pd.DataFrame({"coef": modele.params, "p": modele.pvalues}).round(4).to_string())
print("corrélation max entre variables", np.abs(np.triu(en_woe(app).corr().values, 1)).max().round(2))

# 2. Points : 600 points = 20 prêts sans perte pour 1 perte ; +20 points = risque relatif divisé par deux
FACTEUR = 20 / np.log(2)
DECALAGE = 600 - FACTEUR * np.log(20)
k = len(RETENUES)
grille = pd.concat([
    t.assign(variable=v, points=(-(t.woe * modele.params[v] + modele.params["const"] / k) * FACTEUR + DECALAGE / k).round())
    .rename_axis("modalite").reset_index() for v, t in tables.items() if v in RETENUES])
grille = grille[["variable", "modalite", "prets", "pertes", "taux_perte", "woe", "iv", "points"]]
grille.to_csv(T / "grille_de_score.csv", index=False)
print("\n", grille.round(3).to_string(index=False))
PTS = {v: g.set_index("modalite").points for v, g in grille.groupby("variable")}
NEUTRE = round(-modele.params["const"] / k * FACTEUR + DECALAGE / k)
for df in (app, verif, test):
    df["score"] = sum(df[v].map(PTS[v]).fillna(NEUTRE) for v in RETENUES)
    df["p"] = modele.predict(sm.add_constant(en_woe(df), has_constant="add"))


# 3. Qualité du classement. Les scores prennent peu de valeurs : on compte par valeur, ce qui rend les tirages rapides.
def compter(y, s):
    _, i = np.unique(np.asarray(s), return_inverse=True)
    y = np.asarray(y)
    return np.bincount(i, weights=y), np.bincount(i, weights=1 - y)  # du moins au plus risqué


def gini_ks(m, b):
    M, B = np.cumsum(m) / m.sum(), np.cumsum(b) / b.sum()
    aire = np.sum((b / b.sum()) * (M - (m / m.sum()) / 2))  # part des couples mal classés
    return 1 - 2 * aire, np.max(B - M)


def tirages(y, liste, n=500):
    """Gini de chaque score sur n échantillons retirés au hasard avec remise (les mêmes prêts pour tous les scores)."""
    y, idx = np.asarray(y), [np.unique(np.asarray(s), return_inverse=True)[1] for s in liste]
    out = np.empty((n, len(liste)))
    for a in range(n):
        w = np.bincount(rng.integers(0, len(y), len(y)), minlength=len(y))
        for j, i in enumerate(idx):
            out[a, j] = gini_ks(np.bincount(i, weights=w * y), np.bincount(i, weights=w * (1 - y)))[0]
    return out


gini = lambda y, s: gini_ks(*compter(y, s))[0]
q = []
for nom, x in [("construction 2010-2012", app), ("vérification 2010-2012", verif), ("test 2013-2014", test)]:
    b = np.quantile(tirages(x.perte, [-x.score]), [.025, .975])
    ge, ks = gini_ks(*compter(x.perte, -x.score))
    q.append(dict(echantillon=nom, prets=len(x), pertes=int(x.perte.sum()), taux_observe=x.perte.mean(), taux_prevu=x.p.mean(),
                  gini=ge, gini_bas=b[0], gini_haut=b[1], ks=ks, gini_perte_60=gini(x.perte_60, -x.score),
                  gini_petits=gini(x.perte[x.montant_prete <= GROS], -x.score[x.montant_prete <= GROS]),
                  gini_gros=gini(x.perte[x.montant_prete > GROS], -x.score[x.montant_prete > GROS])))
q = pd.DataFrame(q); q.to_csv(T / "qualite_grille.csv", index=False); print("\n", q.round(4).to_string(index=False))


# 4. Comparaisons sur le test
def logit(tab, cols, y="perte", **plus):
    A, B = en_woe(app, tab, cols).assign(**{n: app[n] for n in plus}), en_woe(test, tab, cols).assign(**{n: test[n] for n in plus})
    return sm.Logit(app[y], sm.add_constant(A)).fit(disp=0).predict(sm.add_constant(B))


def boosting(colonnes):
    X = pd.concat([app, test])[colonnes].copy()
    for c in X.select_dtypes(exclude="number"):
        X[c] = X[c].astype("category")
    m = HistGradientBoostingClassifier(max_iter=150, learning_rate=0.05, max_leaf_nodes=15, categorical_features="from_dtype", random_state=1)
    m.fit(X.iloc[:len(app)], app.perte)
    return m.predict_proba(X.iloc[len(app):])[:, 1]


scores = {
    "grille": -test.score,
    "grille sans le montant": logit(tables, [v for v in RETENUES if v != "montant"]),
    "grille + emplois (écartée)": logit(tables, RETENUES + ["emplois"]),
    "taux d'intérêt seul": test.taux,
    "grille + taux d'intérêt": logit(tables, RETENUES, taux=1),
    "modèle complexe, mêmes données": boosting(VARIABLES),
    "modèle complexe + programme américain": boosting(VARIABLES + ["programme"]),
    "modèle complexe + durée (interdit)": boosting(VARIABLES + ["duree_mois"]),
}
tab60 = {v: poids(app, v, "perte_60") for v in VARIABLES}
p60 = logit(tab60, RETENUES, "perte_60")
comp = pd.DataFrame([dict(modele=n, gini=gini(test.perte, s)) for n, s in scores.items()])
comp["cible"] = "perte en 120 mois"
comp = pd.concat([comp, pd.DataFrame([
    dict(modele="grille construite sur 60 mois", gini=gini(test.perte_60, p60), cible="perte en 60 mois"),
    dict(modele="taux d'intérêt seul", gini=gini(test.perte_60, test.taux), cible="perte en 60 mois"),
    dict(modele="grille construite sur 60 mois", gini=gini(test.perte, p60), cible="perte en 120 mois")])])
comp.to_csv(T / "comparaison_modeles.csv", index=False); print("\n", comp.round(3).to_string(index=False))
# écarts à 95 % entre les tris, sur les mêmes prêts
b = tirages(test.perte, [scores["grille"], scores["taux d'intérêt seul"], scores["modèle complexe, mêmes données"]], 300)
ec = pd.DataFrame([dict(ecart=n, bas=np.quantile(x, .025), haut=np.quantile(x, .975)) for n, x in
                   (("taux de la banque moins grille", b[:, 1] - b[:, 0]), ("modèle complexe moins grille", b[:, 2] - b[:, 0]))])
ec.to_csv(T / "ecarts_de_tri.csv", index=False); print(ec.round(3).to_string(index=False))

# 5. Classes de risque : bornes prises sur la construction, puis lues sur le test
bornes = [-np.inf] + list(np.unique(app.score.quantile([.1, .3, .5, .7, .9]))) + [np.inf]
noms = [f"C{i}" for i in range(len(bornes) - 1, 0, -1)]
for x in (app, verif, test):
    x["classe"] = pd.cut(x.score, bornes, labels=noms).astype(str)

# Perte attendue d'un dossier = risque de sa note x montant x part du prêt perdue en cas de perte.
# Les deux ingrédients sont mesurés sur la construction seulement.
RISQUE = app.groupby("classe").p.mean()
ko = app[app.perte == 1].groupby("montant")
SEVERITE = (ko.perdu.sum() / ko.montant_prete.sum()).loc[TRANCHES]
SEVERITE.rename("part_perdue").to_csv(T / "part_perdue_si_perte.csv"); print("\npart du prêt perdue\n", SEVERITE.round(3).to_string())
# Une étude plus longue vaut son prix si elle coûte moins que la perte qu'elle évite en plus.
# Hypothèses à remplacer par celles de la banque : l'étude normale coûte 200 $ de plus que la base,
# la complète 1 000 $ de plus que la normale ; chacune évite une perte sur dix de plus.
COUT_NORMALE, COUT_COMPLETE, PART_EVITEE = 200, 1_000, 0.10
SEUILS = [COUT_NORMALE / PART_EVITEE, COUT_COMPLETE / PART_EVITEE]  # 2 000 $ et 10 000 $ de perte attendue
ROUTES = ["Étude de base", "Étude normale", "Étude complète"]
for x in (app, verif, test):
    x["p"] = x.classe.map(RISQUE)
    x["perte_attendue"] = x.p * x.montant_prete * x.montant.map(SEVERITE).astype(float)
    x["perte_banque"] = x.perdu * (1 - x.part_garantie)
    x["regle"] = np.select([x.perte_attendue > SEUILS[1], x.perte_attendue > SEUILS[0]], [ROUTES[2], ROUTES[1]], ROUTES[0])


def resume(x, par):
    t = x.groupby(par).agg(prets=("perte", "size"), pertes=("perte", "sum"), pertes_60=("perte_60", "sum"), prevu=("p", "mean"),
                           prete=("montant_prete", "sum"), perdu=("perdu", "sum"), perdu_banque=("perte_banque", "sum"), attendu=("perte_attendue", "sum"),
                           avec_garantie=("garantie", lambda v: (v == "Avec garantie").mean()), score_min=("score", "min"), score_max=("score", "max"))
    t["taux_perte"] = t.pertes / t.prets
    z = 1.96; n, p = t.prets, t.taux_perte  # intervalle de Wilson à 95 %
    centre, demi = (p + z**2 / (2 * n)) / (1 + z**2 / n), z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    t["taux_bas"], t["taux_haut"] = centre - demi, centre + demi
    for c in ("prets", "pertes", "prete", "perdu"):
        t["part_" + c] = t[c] / t[c].sum()
    t["montant_moyen"], t["perte_par_dossier"], t["perte_pour_100"] = t.prete / t.prets, t.perdu / t.prets, 100 * t.perdu / t.prete
    t["attendue_par_dossier"], t["perte_banque_pour_100"] = t.attendu / t.prets, 100 * t.perdu_banque / t.prete
    return t.reset_index()


for par, fichier in (("classe", "classes_de_risque.csv"), ("regle", "regle_de_decision.csv"), ("montant", "pertes_par_montant.csv"), (["montant", "classe"], "pertes_par_montant_et_note.csv")):
    r = pd.concat([resume(x, par).assign(echantillon=n) for n, x in (("construction", app), ("vérification", verif), ("test 2013-2014", test))])
    r.to_csv(T / fichier, index=False); print("\n", r[r.echantillon == "test 2013-2014"].drop(columns=["echantillon", "taux_bas", "taux_haut"]).round(3).to_string(index=False))


# Si la banque ne comptait que sa part de la perte, après la garantie de l'État, combien d'études complètes ?
sp = pd.DataFrame([dict(perte_comptee=n, part_etudes_completes=(v > SEUILS[1]).mean()) for n, v in (("totale", test.perte_attendue), ("part de la banque", test.perte_attendue * (1 - test.part_garantie)))])
sp.to_csv(T / "regle_part_de_la_banque.csv", index=False); print("\n", sp.round(3).to_string(index=False))

# À nombre égal de dossiers étudiés à fond (un sur trois), que trouve-t-on selon la façon de choisir ?
h = rng.random(len(test))  # départage les ex aequo au hasard
tri = []
for nom, cle in (("la note", -test.score), ("le montant", test.montant_prete), ("la perte attendue", test.perte_attendue)):
    choisis = test.iloc[np.lexsort((h, -cle.to_numpy()))[:len(test) // 3]]
    tri.append(dict(choisir_selon=nom, part_dossiers=len(choisis) / len(test), part_pertes=choisis.perte.sum() / test.perte.sum(), part_perdu=choisis.perdu.sum() / test.perdu.sum()))
tri = pd.DataFrame(tri); tri.to_csv(T / "ou_passer_le_temps.csv", index=False); print("\n", tri.round(3).to_string(index=False))


# 6. Stabilité : PSI du score et de chaque variable (sous 0,10 stable, au-dessus de 0,25 alerte)
def psi(a, b):
    a, b = a.value_counts(normalize=True).align(b.value_counts(normalize=True), fill_value=0)
    a, b = a.clip(lower=1e-4), b.clip(lower=1e-4)
    return ((b - a) * np.log(b / a)).sum()


ps = pd.DataFrame({a: {"score": psi(app.classe, x.classe)} | {v: psi(app[v], x[v]) for v in RETENUES} for a, x in test.groupby("annee")})
ps.to_csv(T / "stabilite_psi.csv"); print("\nPSI\n", ps.round(3).to_string())

# 7. Pourquoi la grille prévoit trop de pertes : un programme arrêté en 2011 pesait sur la classe la plus risquée
c0 = pd.concat([app, verif])
gros_t, gros_a = test[test.montant_prete > 1_000_000], c0[c0.montant_prete > 1_000_000]
ce = c0.programme == "Community Express"
niveau = pd.DataFrame([dict(groupe=n, prets=len(x), taux_perte=x.perte.mean()) for n, x in [
    ("2010-2012, tous", c0), ("2010-2012, programme Community Express", c0[ce]), ("2010-2012, sans ce programme", c0[~ce]), ("2013-2014", test),
    ("classe C6 : 2010-2012", c0[c0.classe == "C6"]), ("classe C6 : 2010-2012, sans ce programme", c0[~ce & (c0.classe == "C6")]),
    ("classe C6 : 2013-2014", test[test.classe == "C6"]),
    ("plus d'1 million : 2010-2012", gros_a), ("plus d'1 million : 2013-2014", gros_t)]])
niveau.to_csv(T / "programme_arrete.csv", index=False); print("\n", niveau.round(4).to_string(index=False))

# Prêts notés, pour le modèle Excel (non publiés, reconstruits par ce script)
pd.concat([app.assign(echantillon="construction"), verif.assign(echantillon="vérification"), test.assign(echantillon="test")]
          ).to_parquet(R / "data/02_propre/prets_notes.parquet")
