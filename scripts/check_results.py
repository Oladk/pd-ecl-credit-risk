"""Contrôles : refait les chiffres clés depuis les fichiers bruts, en SQL, sans passer par 02 ni 03.

Écrit docs/journal_des_controles.md. Sort avec une erreur si un contrôle échoue.
"""
import hashlib
import re
import sys
import zipfile
from pathlib import Path
import duckdb
import openpyxl
import pandas as pd

R = Path(__file__).resolve().parents[1]
T = R / "tables"
lire = lambda n: pd.read_csv(T / f"{n}.csv")
rows = []
fr = lambda x, d=1: f"{x * 100:.{d}f}".replace(".", ",")


def check(nom, attendu, obtenu, ok=None):
    rows.append((nom, str(attendu), str(obtenu), bool(attendu == obtenu if ok is None else ok)))


# 1. Fichiers bruts identiques à ceux de la source
for s in pd.read_csv(R / "data/sources.csv").itertuples():
    with open(R / "data/01_brut" / s.fichier, "rb") as f:
        check(f"Empreinte de {s.fichier}", s.sha256[:12], hashlib.file_digest(f, "sha256").hexdigest()[:12])

# 2. Base refaite en SQL. dateadd au lieu de date_diff : une autre façon de compter dix ans.
con = duckdb.connect()
F = str(R / "data/01_brut/FOIA_7a_FY2010_FY2019_asof_260930.csv").replace("\\", "/")
con.sql(f"""CREATE TEMP TABLE p AS
WITH u AS (SELECT DISTINCT * FROM read_csv('{F}', all_varchar=true) WHERE CAST(ApprovalFY AS INT) BETWEEN 2010 AND 2014)
SELECT CAST(ApprovalFY AS INT) an, CAST(GrossApproval AS DOUBLE) m, CAST(FirstDisbursementDate AS DATE) v, CAST(ChargeOffDate AS DATE) c,
       CAST(GrossChargeOffAmount AS DOUBLE) x, CAST(SBAGuaranteedApproval AS DOUBLE) / CAST(GrossApproval AS DOUBLE) pg, LoanStatus s, CollateralInd g, BusinessAge a, LEFT(NaicsCode, 2) n, ProcessingMethod prog,
       s = 'CHGOFF' AND date_trunc('month', c) <= date_trunc('month', v) + INTERVAL 120 MONTH AS perdu,
       s = 'CHGOFF' AND date_trunc('month', c) <= date_trunc('month', v) + INTERVAL 60 MONTH AS perdu5
FROM u WHERE s NOT IN ('CANCLD', 'COMMIT') AND v IS NOT NULL AND NOT (s = 'CHGOFF' AND c IS NULL) AND v <= DATE '2016-09-30'""")
q = lire("qualite_grille").set_index("echantillon"); te = q.loc["test 2013-2014"]
n, perd = con.sql("SELECT count(*), sum(perdu::INT) FROM p WHERE an >= 2013").fetchall()[0]
check("Prêts du test, refaits en SQL", int(te.prets), n)
check("Prêts perdus du test, refaits en SQL", int(te.pertes), int(perd))
c0 = q.loc[["construction 2010-2012", "vérification 2010-2012"]].sum()
n, perd = con.sql("SELECT count(*), sum(perdu::INT) FROM p WHERE an <= 2012").fetchall()[0]
check("Prêts et pertes 2010-2012, refaits en SQL", (int(c0.prets), int(c0.pertes)), (n, int(perd)))

mt = lire("pertes_par_montant").query("echantillon == 'test 2013-2014'").set_index("montant").loc[["350 001 à 1 million", "plus d'1 million"]].sum(numeric_only=True)
a = con.sql("""SELECT sum((m > 350000)::INT) / count(*), sum(CASE WHEN m > 350000 THEN m END) / sum(m),
 sum(CASE WHEN perdu AND m > 350000 THEN x END) / sum(CASE WHEN perdu THEN x END),
 sum(CASE WHEN perdu AND m > 350000 THEN x END) / sum((m > 350000)::INT) FROM p WHERE an >= 2013""").fetchall()[0]
for nom, att, obt in (("des dossiers", mt.part_prets, a[0]), ("de l'argent prêté", mt.part_prete, a[1]), ("de l'argent perdu", mt.part_perdu, a[2])):
    check(f"Prêts de plus de 350 000 $ : part {nom} (%)", fr(att, 2), fr(obt, 2))
check("Prêts de plus de 350 000 $ : perte moyenne par dossier", round(mt.perdu / mt.prets), round(a[3]))
v5, v10 = con.sql("SELECT sum(perdu5::INT) / count(*), sum(perdu::INT) / count(*) FROM p WHERE s = 'CHGOFF' AND an <= 2012 AND m > 350000").fetchall()[0]
vu = lire("pertes_vues_selon_la_fenetre").set_index("prets").loc["plus de 350 000 $"]
check("Pertes connues des gros prêts vues à cinq et dix ans (%)", (fr(vu.a_5_ans), fr(vu.a_10_ans)), (fr(v5), fr(v10)))
ce = con.sql("SELECT avg(perdu::INT) FROM p WHERE an <= 2012 AND prog = 'Community Express'").fetchall()[0][0]
check("Pertes du programme arrêté en 2011 (%)", fr(lire("programme_arrete").set_index("groupe").taux_perte["2010-2012, programme Community Express"]), fr(ce))

# 3. Score et notes refaits en SQL avec les points publiés
g = lire("grille_de_score"); P = {(r.variable, r.modalite): r.points for r in g.itertuples()}
cl = lire("classes_de_risque"); cons = cl[cl.echantillon == "construction"].set_index("classe"); tes = cl[cl.echantillon == "test 2013-2014"].set_index("classe")
cas = lambda col, d, sinon: f"CASE {' '.join(f'WHEN {k} THEN {v}' for k, v in d.items())} ELSE {sinon} END"
tr = ["jusqu'à 25 000", "25 001 à 50 000", "50 001 à 150 000", "150 001 à 350 000", "350 001 à 1 million"]
mt_ = cas("m", {f"m <= {b}": P[("montant", k)] for b, k in zip((25000, 50000, 150000, 350000, 1000000), tr)}, P[("montant", "plus d'1 million")])
ga = cas("g", {"g = 'Y'": P[("garantie", "Avec garantie")]}, P[("garantie", "Sans garantie")])
ag = cas("a", {"a LIKE 'Startup%' OR a LIKE 'New%'": P[("anciennete", "Création ou moins de 1 an")], "a LIKE 'Less than%'": P[("anciennete", "2 à 4 ans")],
               "a LIKE 'Existing, 5%'": P[("anciennete", "5 ans et plus")], "a LIKE 'Existing or more%' OR a = 'Change of Ownership'": 147}, P[("anciennete", "Non renseigné")])
sec = {"44','45": "Commerce de détail", "42": "Commerce de gros", "72": "Hôtels et restaurants", "31','32','33": "Industrie", "23": "Construction", "48','49": "Transport",
       "62": "Santé", "51','54','56": "Services aux entreprises", "52','53": "Finance et immobilier", "11": "Agriculture", "71','81": "Loisirs et services personnels"}
se = cas("n", {f"n IN ('{k}')": P[("secteur", v)] for k, v in sec.items()}, P[("secteur", "Autres")])
bornes = " ".join(f"WHEN sc >= {cons.score_min[f'C{i}']} THEN 'C{i}'" for i in range(1, 6))
nt = con.sql(f"SELECT CASE {bornes} ELSE 'C6' END k, count(*) n, sum(perdu::INT) p FROM (SELECT *, {mt_} + {ga} + {ag} + {se} AS sc FROM p WHERE an >= 2013) GROUP BY 1 ORDER BY 1").df().set_index("k")
check("Prêts par note, refaits en SQL avec les points publiés", list(tes.prets), list(nt.n))
check("Prêts perdus par note, refaits en SQL", list(tes.pertes), [int(x) for x in nt.p])
check("Les pertes augmentent à chaque note", True, bool((nt.p / nt.n).is_monotonic_increasing))
# perte attendue et règle, refaites en SQL : risque de la note x montant x part perdue
sv = lire("part_perdue_si_perte").set_index("montant").part_perdue
sevs = cas("m", {f"m <= {b}": sv[k] for b, k in zip((25000, 50000, 150000, 350000, 1000000), tr)}, sv["plus d'1 million"])
pd_ = " ".join(f"WHEN 'C{i}' THEN {cons.prevu[f'C{i}']}" for i in range(1, 7))
rq = con.sql(f"""SELECT CASE WHEN el > 10000 THEN 'Étude complète' WHEN el > 2000 THEN 'Étude normale' ELSE 'Étude de base' END r, count(*) n, sum(CASE WHEN perdu THEN x ELSE 0 END) x
FROM (SELECT *, (CASE k {pd_} END) * m * {sevs} AS el FROM (SELECT *, CASE {bornes} ELSE 'C6' END k FROM (SELECT *, {mt_} + {ga} + {ag} + {se} AS sc FROM p WHERE an >= 2013))) GROUP BY 1""").df().set_index("r")
rg = lire("regle_de_decision").query("echantillon == 'test 2013-2014'").set_index("regle")
rq = rq.loc[rg.index]
check("Règle : dossiers par type d'étude, refaits en SQL", list(rg.prets), list(rq.n))
check("Règle : part de l'argent perdu par type d'étude (%)", [fr(v) for v in rg.part_perdu], [fr(v) for v in rq.x / rq.x.sum()])
comp = con.sql(f"""SELECT 100.0 * sum((el * (1 - pg) > 10000)::INT) / count(*) FROM (SELECT *, (CASE k {pd_} END) * m * {sevs} AS el FROM (SELECT *, CASE {bornes} ELSE 'C6' END k FROM (SELECT *, {mt_} + {ga} + {ag} + {se} AS sc FROM p WHERE an >= 2013)))""").fetchall()[0][0]
check("Règle : études complètes si l'on compte la part de la banque (%)", fr(lire("regle_part_de_la_banque").set_index("perte_comptee").part_etudes_completes["part de la banque"], 2), fr(comp / 100, 2))
bq = con.sql(f"SELECT CASE {bornes} ELSE 'C6' END k, 100 * sum(CASE WHEN perdu THEN x * (1 - pg) ELSE 0 END) / sum(m) b FROM (SELECT *, {mt_} + {ga} + {ag} + {se} AS sc FROM p WHERE an >= 2013) GROUP BY 1 ORDER BY 1").df()
check("Perte à la charge de la banque pour 100 $, par note", [round(v, 2) for v in tes.perte_banque_pour_100], [round(v, 2) for v in bq.b])
check("Stabilité : PSI le plus élevé (seuil d'alerte 0,10)", "< 0,10", round(lire("stabilite_psi").iloc[:, 1:].max().max(), 3), lire("stabilite_psi").iloc[:, 1:].max().max() < .1)

# 4. Excel : aucune donnée nominative, points identiques à la table
wb = openpyxl.load_workbook(R / "livrables/Grille_de_score_credit_PME.xlsx", read_only=True, data_only=True)
cas_ = [r[0] for r in wb["Noter un dossier"].iter_rows(min_row=5, max_row=12, min_col=6, max_col=6, values_only=True)]
check("Excel : l'exemple est calculé et enregistré (score, note, étude)", (572, 6, "Normale"), (cas_[0], cas_[1], cas_[5]))
check("Excel : scores refaits en formules différents du programme", 0, next(wb["Données nettoyées"].iter_rows(min_row=1, max_row=1, min_col=9, max_col=9, values_only=True))[0])
col = [c for c in next(wb["Données brutes"].iter_rows(min_row=4, max_row=4, values_only=True)) if c]
check("Excel : colonnes de nom ou d'adresse", 0, sum(bool(re.search("Name|Street|City|Zip|County|Congress|Location", c)) for c in col))
ex = [r[5] for r in wb["Grille"].iter_rows(min_row=5, max_row=28, values_only=True) if r[5]]
check("Excel : somme des points de la grille", int(g[g.prets >= 500].points.sum()), int(sum(ex)))

# 5. Textes : les chiffres clés sont les mêmes dans le README, le support et la note
v = pd.read_csv(T / "ou_passer_le_temps.csv").set_index("choisir_selon").part_perdu
clefs = {"note 6, pour 100 $": fr(tes.perte_pour_100["C6"] / 100) + " $", "note 1, pour 100 $": fr(tes.perte_pour_100["C1"] / 100) + " $", "argent perdu, étude complète": fr(rg.part_perdu["Étude complète"], 0) + " %",
         "argent prêté, gros prêts": fr(mt.part_prete, 0) + " %", "argent perdu, gros prêts": fr(mt.part_perdu, 0) + " %", "gros prêts à cinq ans": fr(vu.a_5_ans, 0) + " %"}
z = zipfile.ZipFile(R / "livrables/Grille_de_score_credit_PME.pptx")
deck = " ".join(re.sub("<[^>]+>", "", z.read(f).decode("utf8")) for f in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml", f))
lisez = (R / "README.md").read_text(encoding="utf8")
for nom, k in clefs.items():
    check(f"« {k} » ({nom}) dans le README et le support", "oui, oui", ", ".join("oui" if k in t.replace("\u00a0", " ") else "NON" for t in (lisez, deck)))
liens = [x for x in re.findall(r"\]\(([^)#]+)\)", lisez) if not x.startswith("http") and "journal_des_controles" not in x]  # ce journal est écrit ici
check("Liens internes du README qui n'existent pas", [], [x for x in liens if not (R / x).exists()])
check("Tiret long dans le README, le journal ou le support", 0, sum(t.count("\u2014") + t.count("\u2013") for t in (lisez, deck, (R / "docs/journal_de_bord.md").read_text(encoding="utf8"))))

bons = sum(r[3] for r in rows)
(R / "docs/journal_des_controles.md").write_text("# Journal des contrôles\n\nÉcrit par `scripts/check_results.py`, qui refait les chiffres depuis les fichiers bruts, en SQL.\n\n"
    f"**{bons} contrôles réussis sur {len(rows)}.**\n\n| Contrôle | Attendu | Obtenu | Résultat |\n|---|---|---|---|\n" + "".join(f"| {a} | {b} | {c} | {'ok' if d else 'ÉCHEC'} |\n" for a, b, c, d in rows), encoding="utf8")
for r in rows:
    if not r[3]:
        print("ÉCHEC", r)
print(f"{bons} sur {len(rows)}")
sys.exit(bons != len(rows))
