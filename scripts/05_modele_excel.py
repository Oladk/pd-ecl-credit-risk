"""Modèle Excel du cas 1 : noter un dossier, la grille, les classes, la règle, les contrôles et un extrait des données.

Bleu = à saisir, noir = formule ou résultat de tables/. L'extrait de 3 000 prêts permet de refaire le score en formules.
Lancer après 03_grille.py.
"""
import subprocess
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

R = Path(__file__).resolve().parents[1]
T = R / "tables"
lire = lambda n: pd.read_csv(T / f"{n}.csv")
grille, classes, regle, qualite, comp, courbe, montants, severite = map(lire, ["grille_de_score", "classes_de_risque", "regle_de_decision",
                                                                      "qualite_grille", "comparaison_modeles", "quand_arrivent_les_pertes", "pertes_par_montant", "part_perdue_si_perte"])
TEST, CONS = "test 2013-2014", "construction"
MARINE, PALE, SAISIE = "1F4E79", "E8EEF5", "FFF7D6"
fin = Side(style="thin", color="C9CED6")
BORD = Border(left=fin, right=fin, top=fin, bottom=fin)
PCT, NB, D1 = "0.0%", "#,##0", "0.0"
TRANCHES = [(0, "jusqu'à 25 000"), (25_000.01, "25 001 à 50 000"), (50_000.01, "50 001 à 150 000"), (150_000.01, "150 001 à 350 000"),
            (350_000.01, "350 001 à 1 million"), (1_000_000.01, "plus d'1 million")]
NOMS_V = {"montant": "Montant du prêt ($)", "garantie": "Garantie du client", "anciennete": "Âge de l'entreprise", "secteur": "Métier"}

prog = lire("programme_arrete").set_index("groupe").taux_perte
fr = lambda x: f"{x * 100:.1f}".replace(".", ",")

wb = Workbook()


def feuille(nom, titre, sous_titre, largeurs):
    ws = wb.create_sheet(nom)
    ws.sheet_view.showGridLines = False
    ws["A1"], ws["A2"] = titre, sous_titre
    ws["A1"].font, ws["A2"].font = Font(name="Calibri", bold=True, size=14, color=MARINE), Font(name="Calibri", italic=True, size=10, color="4A5568")
    for i, l in enumerate(largeurs, 1):
        ws.column_dimensions[get_column_letter(i)].width = l
    return ws


def entete(ws, l, noms):
    for j, n in enumerate(noms, 1):
        c = ws.cell(l, j, n)
        c.font, c.fill, c.border = Font(name="Calibri", bold=True, color="FFFFFF"), PatternFill("solid", fgColor=MARINE), BORD
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[l].height = 34


def ligne(ws, l, vals, formats=(), gras=False):
    for j, v in enumerate(vals, 1):
        c = ws.cell(l, j, v)
        c.font, c.border = Font(name="Calibri", bold=gras), BORD
        c.alignment = Alignment(wrap_text=isinstance(v, str) and not v.startswith("="), vertical="center")
        if j <= len(formats) and formats[j - 1]:
            c.number_format = formats[j - 1]


def note(ws, l, texte, largeur=8):
    ws.merge_cells(start_row=l, start_column=1, end_row=l, end_column=largeur)
    c = ws.cell(l, 1, texte)
    c.font, c.alignment = Font(name="Calibri", italic=True, size=10, color="4A5568"), Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[l].height = 15 * (1 + len(texte) // 105)


def saisie(c, fmt=None):
    c.font, c.fill, c.border = Font(name="Calibri", bold=True, color="0000FF"), PatternFill("solid", fgColor=SAISIE), BORD
    if fmt:
        c.number_format = fmt


# ---------------------------------------------------------------- Lisez-moi
ws = wb.active
ws.title = "Lisez-moi"
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 30, 95
ws["A1"] = "Prêter à une petite entreprise : où passer du temps, à quelles conditions prêter"
ws["A1"].font = Font(name="Calibri", bold=True, size=15, color=MARINE)
ws["A2"] = "Étude personnelle de Ronald Oladé Dossou-Kohi, décembre 2026. Données publiques américaines, comité de crédit fictif."
ws["A2"].font = Font(name="Calibri", italic=True, color="4A5568")
for l, (a, b) in enumerate([
    ("À quoi sert ce fichier", "Donner une note de risque à une demande de prêt, estimer la perte attendue, et choisir combien de temps l'étudier. La note n'accorde pas un prêt."),
    ("Noter un dossier", "Remplissez les quatre cases jaunes : la note, le risque, la perte attendue et l'étude conseillée se calculent."),
    ("Grille", "Les points de chaque réponse. Plus il y a de points, moins le prêt est risqué."),
    ("Notes", "Les six notes : pertes prévues, pertes constatées sur les prêts de 2013 et 2014, et ce que chaque note perd pour 100 $ prêtés."),
    ("Règle", "Combien de temps passer sur un dossier. Le coût d'une étude et la part des pertes évitées sont à saisir."),
    ("Quand arrivent les pertes", "Pourquoi il faut regarder dix ans et non cinq."),
    ("Qualité", "Jusqu'où on peut faire confiance à la grille, et avec quoi on l'a comparée."),
    ("Données nettoyées", "3 000 prêts de 2013 et 2014 tirés au hasard : le score est refait ici en formules et comparé à celui du programme."),
    ("Données brutes", "Les mêmes 3 000 lignes telles que publiées, sans les colonnes qui nomment ou situent l'emprunteur. Rien d'autre n'est modifié."),
    ("Un prêt perdu", "Un prêt inscrit en perte dans les dix ans après le versement. La date est celle de l'agence publique. Les retards de paiement ne sont pas publiés."),
    ("Garantie du client", "Un bien donné en garantie par l'entreprise, déclaré par la banque. À ne pas confondre avec la garantie de l'État, qui rembourse une partie de la perte à la banque."),
    ("Limite principale", "Ces points viennent de prêts américains déjà acceptés. Dans un autre pays, la méthode sert, les points non."),
    ("Source", "U.S. Small Business Administration, prêts 7(a), data.sba.gov, données au 30 septembre 2026 (domaine public)."),
    ("Couleurs", "Case jaune, texte bleu : à saisir. Le reste est calculé."),
], 4):
    ws.cell(l, 1, a).font = Font(name="Calibri", bold=True, color=MARINE)
    c = ws.cell(l, 2, b); c.font, c.alignment = Font(name="Calibri"), Alignment(wrap_text=True, vertical="top")
    ws.cell(l, 1).alignment = Alignment(vertical="top")
    ws.row_dimensions[l].height = 32

# ---------------------------------------------------------------- Grille
wn = feuille("Noter un dossier", "Noter un dossier", "Remplissez les quatre cases jaunes.", [34, 34, 12, 4, 44, 16])
wg = feuille("Grille", "La grille : les points de chaque réponse", "Construite sur les prêts accordés de 2010 à 2012. 20 points de plus : le risque est environ divisé par deux.", [24, 32, 14, 14, 14, 12])
entete(wg, 4, ["Question", "Réponse", "Prêts", "Prêts perdus", "Part perdue", "Points"])
ordre = {"montant": [n for _, n in TRANCHES], "garantie": ["Avec garantie", "Sans garantie"],
         "anciennete": ["Création ou moins de 1 an", "2 à 4 ans", "5 ans et plus", "Non renseigné"]}
plages, l = {}, 5
for v in ("montant", "garantie", "anciennete", "secteur"):
    g = grille[grille.variable == v].set_index("modalite")
    mods = ordre.get(v) or list(g.sort_values("points").index)
    plages[v] = (l, l + len(mods) - 1)
    for m in mods:
        ligne(wg, l, [NOMS_V[v], m, int(g.prets[m]), int(g.pertes[m]), f"=D{l}/C{l}", int(g.points[m])], (None, None, NB, NB, PCT, "0"))
        l += 1
wg.conditional_formatting.add(f"E5:E{l - 1}", DataBarRule("num", 0, "num", 0.15, color="A9C1DA"))
note(wg, l + 1, f"Ne jamais augmenter le montant d'un prêt pour gagner des points. Entre la plus petite et la plus grande tranche, l'écart est de {int(np.ptp(grille[grille.variable == 'montant'].points))} points.", 6)
note(wg, l + 2, "Non renseigné : gardé comme une réponse, car l'absence d'information est elle-même un signal.", 6)
note(wg, l + 3, "Quelques prêts codés « plus de 2 ans » ont un poids neutre et ne sont pas montrés.", 6)
wg.freeze_panes = "A5"

# ---------------------------------------------------------------- Classes
wc = feuille("Notes", "Six notes de risque : ce qui était prévu, ce qui est arrivé",
             "Bornes fixées sur 2010-2012, lues sur les prêts de 2013 et 2014, qui n'ont pas servi à construire la grille.", [16, 13, 13, 13, 13, 13, 13, 13, 15, 17])
entete(wc, 4, ["Note", "Score à partir de", "Prêts", "Prêts perdus", "Part perdue prévue", "Part perdue constatée", "Au moins", "Au plus", "Perte pour 100 $ prêtés", "Dont à la charge de la banque"])
ct = classes[classes.echantillon == TEST].set_index("classe")
cc = classes[classes.echantillon == CONS].set_index("classe")
for i in range(1, 7):
    r, l = ct.loc[f"C{i}"], 4 + i
    borne = 0 if i == 6 else int(cc.score_min[f"C{i}"])
    ligne(wc, l, [i, borne, int(r.prets), int(r.pertes), r.prevu, f"=D{l}/C{l}", r.taux_bas, r.taux_haut, r.perte_pour_100, r.perte_banque_pour_100], ("0", "0", NB, NB, PCT, PCT, PCT, PCT, D1, D1))
ligne(wc, 11, ["Ensemble", None, "=SUM(C5:C10)", "=SUM(D5:D10)", "=SUMPRODUCT(C5:C10,E5:E10)/C11", "=D11/C11"], (None, None, NB, NB, PCT, PCT), gras=True)
note(wc, 13, "Note 1 : la meilleure. « Au moins » et « au plus » : intervalle à 95 %, dû au hasard de l'échantillon.", 9)
note(wc, 14, f"La grille prévoit trop de pertes. Pour la note 6, la raison principale est un programme arrêté en 2011 (Community Express, {fr(prog['2010-2012, programme Community Express'])} % de pertes) : sans lui, elle aurait perdu {fr(prog['classe C6 : 2010-2012, sans ce programme'])} % en 2010-2012, contre {fr(prog['classe C6 : 2013-2014'])} % ensuite. Pour les autres notes, les prêts de 2013 et 2014 ont simplement été moins souvent perdus.", 10)
note(wc, 15, "Perte pour 100 $ prêtés, sur dix ans : ce que les intérêts et les frais doivent au moins couvrir. À la charge de la banque : après le remboursement d'une partie par l'État américain.", 10)
b = BarChart(); b.type, b.height, b.width, b.gapWidth = "col", 7.5, 17, 60
b.title = "Part des prêts perdus en dix ans, prévue et constatée"
b.add_data(Reference(wc, min_col=5, max_col=6, min_row=4, max_row=10), titles_from_data=True)
b.set_categories(Reference(wc, min_col=1, min_row=5, max_row=10))
for s, c in zip(b.series, ("A9C1DA", MARINE)):
    s.graphicalProperties.solidFill = c
b.y_axis.majorGridlines, b.y_axis.number_format, b.legend.position = None, "0%", "t"
b.legend.overlay = b.title.overlay = False
b.x_axis.delete = b.y_axis.delete = False
wc.add_chart(b, "A18")

# ---------------------------------------------------------------- Règle
wr = feuille("Règle", "Combien de temps étudier un dossier : comparer le coût de l'étude à la perte attendue",
             "Perte attendue = risque de la note x montant x part du prêt perdue en cas de perte.", [50, 14, 13, 13, 13, 18, 18, 18])
for l, (t_, v, f_) in enumerate([("Coût d'une étude normale, de plus que la base ($)", 200, NB), ("Coût d'une étude complète, de plus que la normale ($)", 1000, NB),
                                 ("Part des pertes évitée en plus à chaque étude", 0.10, "0%")], 4):
    wr.cell(l, 1, t_); wr.cell(l, 2, v); saisie(wr.cell(l, 2), f_)
for l, (t_, f_) in enumerate([("Étude normale si la perte attendue dépasse ($)", "=B4/B6"), ("Étude complète si la perte attendue dépasse ($)", "=B5/B6")], 7):
    ligne(wr, l, [t_, f_], (None, NB), gras=True)
note(wr, 9, "Trois hypothèses à saisir (cases jaunes), pas des résultats : chaque banque met les siennes. La perte attendue compte toute la perte, comme s'il n'y avait pas de garantie de l'État.", 8)
rt = regle[regle.echantillon == TEST].set_index("regle")
entete(wr, 11, ["Groupe, avec les hypothèses de départ (2 000 $ et 10 000 $)", "Prêts", "Prêts perdus", "Part des prêts", "Part perdue", "Part de l'argent perdu", "Perte attendue par dossier ($)", "Perte constatée par dossier ($)"])
for l, k in enumerate(("Étude de base", "Étude normale", "Étude complète"), 12):
    x = rt.loc[k]
    ligne(wr, l, [k, int(x.prets), int(x.pertes), f"=B{l}/B$15", f"=C{l}/B{l}", x.part_perdu, x.attendue_par_dossier, x.perte_par_dossier], (None, NB, NB, "0%", PCT, "0%", NB, NB))
tt = rt.sum(numeric_only=True)
ligne(wr, 15, ["Ensemble", "=SUM(B12:B14)", "=SUM(C12:C14)", "=SUM(D12:D14)", "=C15/B15", "=SUM(F12:F14)", tt.attendu / tt.prets, tt.perdu / tt.prets], (None, NB, NB, "0%", PCT, "0%", NB, NB), gras=True)
note(wr, 17, "Prêts de 2013 et 2014. La perte attendue est calculée avec 2010-2012 seulement. Ce tableau ne change pas si vous modifiez les hypothèses ; la feuille « Noter un dossier », si.", 8)
note(wr, 18, "La règle n'a pas été essayée dans une banque : la part des pertes évitées par une étude reste à mesurer.", 8)
entete(wr, 20, ["Étude", "Ce qu'elle contient"])
for l, (a_, b_) in enumerate([("De base, pour tous les dossiers", "Identité et pièces, objet du prêt, derniers comptes ou relevés de compte, capacité à payer les échéances, passé de remboursement auprès du bureau d'information sur le crédit, garantie vérifiée."),
                              ("Normale", "La base, plus l'analyse des comptes des trois dernières années (rentabilité, dettes, fonds propres, trésorerie) et une visite de l'entreprise."),
                              ("Complète", "La normale, plus les prévisions de trésorerie, les engagements dans les autres banques, l'évaluation de la garantie, et l'avis d'une deuxième personne.")], 21):
    wr.merge_cells(start_row=l, start_column=2, end_row=l, end_column=8)
    wr.cell(l, 1, a_).font = Font(name="Calibri", bold=True); wr.cell(l, 2, b_).alignment = Alignment(wrap_text=True, vertical="top"); wr.row_dimensions[l].height = 32
wr.merge_cells("B20:H20")

# ---------------------------------------------------------------- Quand arrivent les pertes
wq = feuille("Quand arrivent les pertes", "Les gros prêts se perdent plus tard : regarder cinq ans ne suffit pas",
             "Part des prêts de 2010 à 2012 déjà perdus, selon le temps passé depuis le versement.", [24] + [9] * 10)
entete(wq, 4, ["Montant ($)"] + [f"{int(m) // 12} an" + ("s" if int(m) > 12 else "") for m in courbe.columns[1:]])
for l, r in enumerate(courbe.itertuples(index=False), 5):
    ligne(wq, l, list(r), (None,) + (PCT,) * 10, gras=r[0] == "ensemble")
c = LineChart(); c.height, c.width, c.title = 8, 19, "Part des prêts perdus, selon l'ancienneté du prêt"
for l, coul in ((5, "A9C1DA"), (10, MARINE)):
    c.add_data(Reference(wq, min_col=1, max_col=11, min_row=l), from_rows=True, titles_from_data=True)
    c.series[-1].graphicalProperties.line.solidFill, c.series[-1].graphicalProperties.line.width, c.series[-1].smooth = coul, 28000, False
c.set_categories(Reference(wq, min_col=2, max_col=11, min_row=4))
c.y_axis.majorGridlines, c.y_axis.number_format, c.legend.position = None, "0%", "t"
c.legend.overlay = c.title.overlay = False
c.x_axis.delete = c.y_axis.delete = False
wq.add_chart(c, "A14")
note(wq, 12, f"Entre 5 et 10 ans, la part perdue passe de {fr(courbe['60'][0])} à {fr(courbe['120'][0])} % pour les plus petits prêts, et de {fr(courbe['60'][5])} à {fr(courbe['120'][5])} % pour les plus gros.", 11)

# ---------------------------------------------------------------- Qualité
wk = feuille("Qualité", "Jusqu'où faire confiance à la grille", "Gini : 0 = tri au hasard, 1 = tri parfait.", [44, 24, 12, 12, 12, 46])
entete(wk, 4, ["Prêts", "Nombre", "Gini", "Au moins", "Au plus", "Part perdue : prévue, puis constatée"])
for l, r in enumerate(qualite.itertuples(), 5):
    ligne(wk, l, [r.echantillon.capitalize(), int(r.prets), r.gini, r.gini_bas, r.gini_haut, f"{r.taux_prevu * 100:.1f} % puis {r.taux_observe * 100:.1f} %".replace(".", ",")], (None, NB, "0.00", "0.00", "0.00"))
entete(wk, 10, ["Ce qui classe les prêts de 2013 et 2014", "Événement", "Gini", "", "", "Lecture"])
lecture = {"grille": "Notre grille, quatre informations.", "grille sans le montant": "Le montant pèse peu dans le tri.",
           "grille + emplois (écartée)": "Gain faible, et réponse impossible à expliquer : écartée.",
           "taux d'intérêt seul": None,
           "grille + taux d'intérêt": "Les deux ensemble trient mieux : la banque sait des choses que les quatre informations ne disent pas.",
           "modèle complexe, mêmes données": "Un calcul plus compliqué gagne peu.", "modèle complexe + programme américain": "Propre aux règles américaines.",
           "modèle complexe + durée (interdit)": "Faux résultat : la durée est réécrite après la perte.",
           }
for l, r in enumerate(comp.itertuples(), 11):
    long = r.cible == "perte en 120 mois"
    lu = {"taux d'intérêt seul": "Le prix fixé par la banque. Il trie un peu mieux que la grille." if long else "Sur cinq ans, le taux trie un peu moins bien que la grille.",
          "grille construite sur 60 mois": "Même tri que notre grille : passer à dix ans corrige le niveau de risque, pas l'ordre." if long else "Chiffre plus flatteur, mais il mesure un autre événement."}.get(r.modele, lecture.get(r.modele))
    ligne(wk, l, [r.modele.capitalize(), r.cible.replace("120 mois", "dix ans").replace("60 mois", "cinq ans"), r.gini, None, None, lu], (None, None, "0.00"))
    wk.row_dimensions[l].height = 32

# ---------------------------------------------------------------- Noter un dossier (formules)
exemple = {"montant": 60_000, "garantie": "Sans garantie", "anciennete": "Création ou moins de 1 an", "secteur": "Hôtels et restaurants"}
entete(wn, 4, ["Question", "Réponse", "Points"])
for l, v in enumerate(("montant", "garantie", "anciennete", "secteur"), 5):
    a, z = plages[v]
    ligne(wn, l, [NOMS_V[v], exemple[v], f"=INDEX(Grille!$F${a}:$F${z},MATCH(B{l},Grille!$B${a}:$B${z},0))"])
    saisie(wn.cell(l, 2), NB if v == "montant" else None)
    if v != "montant":
        dv = DataValidation(type="list", formula1=f"Grille!$B${a}:$B${z}", allow_blank=False); wn.add_data_validation(dv); dv.add(wn.cell(l, 2))
a, z = plages["montant"]
wn["C5"] = f"=INDEX(Grille!$F${a}:$F${z},MATCH(B5,$F$29:$F$34,1))"
dv = DataValidation(type="decimal", operator="greaterThan", formula1="0", showErrorMessage=True, error="Saisir un montant positif, en dollars."); wn.add_data_validation(dv); dv.add(wn["B5"])
wn["E4"], wn["F4"] = "Résultat", ""
for c in (wn["E4"], wn["F4"]):
    c.font, c.fill, c.border = Font(name="Calibri", bold=True, color="FFFFFF"), PatternFill("solid", fgColor=MARINE), BORD
    c.alignment = Alignment(vertical="center")
res = [("Score", "=SUM(C5:C8)", "0"),
       ("Note, de 1 (la meilleure) à 6", "=IF(F5>=Notes!B5,1,IF(F5>=Notes!B6,2,IF(F5>=Notes!B7,3,IF(F5>=Notes!B8,4,IF(F5>=Notes!B9,5,6)))))", "0"),
       ("Risque prévu : prêts perdus en dix ans, pour cette note", "=INDEX(Notes!E5:E10,F6)", PCT),
       ("Part du prêt perdue en cas de perte, à ce montant", "=INDEX(G29:G34,MATCH(B5,F29:F34,1))", "0%"),
       ("Perte attendue ($) : risque x montant x part perdue", "=F7*B5*F8", NB),
       ("Étude conseillée", '=IF(F9>\'Règle\'!B8,"Complète",IF(F9>\'Règle\'!B7,"Normale","De base"))', None),
       ("Cette note a perdu, pour 100 $ prêtés ($)", "=INDEX(Notes!I5:I10,F6)", D1),
       ("  dont à la charge de la banque ($)", "=INDEX(Notes!J5:J10,F6)", D1)]
for l, (n, f_, fmt) in enumerate(res, 5):
    for c, val in ((wn.cell(l, 5), n), (wn.cell(l, 6), f_)):
        c.value, c.border, c.font = val, BORD, Font(name="Calibri", bold=c.column == 6 or l == 10)
    if fmt:
        wn.cell(l, 6).number_format = fmt
    wn.cell(l, 6).fill = PatternFill("solid", fgColor=PALE); wn.cell(l, 6).alignment = Alignment(horizontal="center")
note(wn, 15, "La note classe les demandes entre elles. Elle ne dit pas si ce client-là remboursera : même avec la note 6, neuf prêts sur dix n'ont pas été perdus.", 6)
note(wn, 16, "Le montant et le risque donnent le temps d'étude. La note aide à fixer les conditions : prix, garantie, montant plus faible, ou refus.", 6)
note(wn, 17, "Ne jamais augmenter le montant pour gagner des points. Aucun prêt n'est accordé sans l'étude de base (feuille « Règle »).", 6)
note(wn, 18, "Grille construite sur des prêts américains. Ne pas l'utiliser telle quelle dans une autre banque.", 6)
wn.column_dimensions["E"].width, wn.column_dimensions["G"].width = 52, 14
for c, t_ in zip("EFG", ("Tranches de montant ($)", "Plus de", "Part perdue")):
    wn[f"{c}28"] = t_
for l, ((b0, n), v) in enumerate(zip(TRANCHES, severite.set_index("montant").part_perdue.loc[[n for _, n in TRANCHES]]), 29):
    wn.cell(l, 5, n); wn.cell(l, 6, b0).number_format = NB; wn.cell(l, 7, v).number_format = "0%"
for l in range(28, 35):
    for k in (5, 6, 7):
        wn.cell(l, k).font = Font(name="Calibri", size=9, color="8A94A3")

# ---------------------------------------------------------------- Données
p = pd.read_parquet(R / "data/02_propre/prets_notes.parquet").query("echantillon == 'test'").sort_values("cle")
p = p.drop_duplicates("cle").sample(3000, random_state=2026).reset_index(drop=True)
con = duckdb.connect()
con.register("choix", p[["cle"]].reset_index(names="rang"))
F = [str(x).replace("\\", "/") for x in sorted((R / "data/01_brut").glob("FOIA_7a_*.csv"))]
CACHER = ["LocationID", "BorrName", "BorrStreet", "BorrCity", "BorrZip", "BankName", "BankFDICNumber", "BankNCUANumber", "BankStreet", "BankCity", "BankZip", "FranchiseName", "FranchiseCode",
          "ProjectCounty", "CongressionalDistrict"]
con.sql(f"CREATE TEMP TABLE brut AS SELECT * FROM read_csv({F}, all_varchar=true, union_by_name=true) WHERE ApprovalFY IN ('2013', '2014')")
brut = con.sql("SELECT c.rang, b.* FROM (SELECT brut.*, md5(CAST(brut AS VARCHAR)) AS cle_ FROM brut) b JOIN choix c ON b.cle_ = c.cle ORDER BY c.rang").df()
brut = brut.drop_duplicates("rang")  # lignes identiques sur toutes les colonnes
brut = brut.drop(columns=[c for c in brut.columns if c in CACHER or c == "cle_"])
assert len(brut) == 3000 and brut.rang.is_unique
wd = feuille("Données nettoyées", "Extrait nettoyé : 3 000 prêts de 2013 et 2014 tirés au hasard", "Le score de la colonne J est refait en formules à partir de la feuille Grille.",
             [8, 10, 14, 20, 16, 26, 30, 10, 14, 12, 14, 12])
wd["H1"], wd["I1"] = "Écarts :", '=SUMPRODUCT(--(J5:J3004<>K5:K3004))'
wd["H1"].font = wd["I1"].font = Font(name="Calibri", bold=True, color=MARINE)
entete(wd, 4, ["N°", "Année", "Montant ($)", "Tranche", "Garantie", "Âge de l'entreprise", "Métier", "Perdu en 10 ans", "Montant perdu ($)", "Score, en formules", "Score, programme", "Note"])
cherche = lambda v, cel: f"INDEX(Grille!$F${plages[v][0]}:$F${plages[v][1]},MATCH({cel},Grille!$B${plages[v][0]}:$B${plages[v][1]},0))"
for l, r in enumerate(p.itertuples(), 5):
    vals = [l - 4, int(r.annee), r.montant_prete, r.montant, r.garantie, r.anciennete, r.secteur, int(r.perte), r.perdu,
            "=" + "+".join(cherche(v, f"{k}{l}") for v, k in zip(("montant", "garantie", "anciennete", "secteur"), "DEFG")), int(r.score), int(r.classe[1])]
    for j, v in enumerate(vals, 1):
        wd.cell(l, j, v)
    wd.cell(l, 3).number_format = wd.cell(l, 9).number_format = NB
wd.freeze_panes = "A5"; wd.auto_filter.ref = "A4:L3004"
wb_ = feuille("Données brutes", "Extrait brut : les mêmes 3 000 lignes, telles que publiées", "Colonnes retirées : nom, adresse et ville de l'emprunteur, nom et adresse de la banque, franchise, comté, circonscription.", [8] + [18] * (len(brut.columns) - 1))
entete(wb_, 4, ["N°"] + list(brut.columns[1:]))
for l, r in enumerate(brut.itertuples(index=False), 5):
    wb_.cell(l, 1, l - 4)
    for j, v in enumerate(r[1:], 2):
        wb_.cell(l, j, None if pd.isna(v) else v)
wb_.freeze_panes = "B5"

for w in wb.worksheets:
    w.page_setup.orientation, w.page_setup.fitToWidth, w.page_setup.fitToHeight = "landscape", 1, 0 if w.title.startswith("Données") else 1
    w.sheet_properties.pageSetUpPr.fitToPage = True
wb.move_sheet("Noter un dossier", -(wb.sheetnames.index("Noter un dossier") - 1))
wb.properties.creator = wb.properties.lastModifiedBy = "Ronald Oladé Dossou-Kohi"
wb.save(R / "livrables/Grille_de_score_credit_PME.xlsx")
# Excel recalcule et enregistre, pour que les résultats soient visibles même en lecture seule
ps = "$x=New-Object -ComObject Excel.Application;$x.DisplayAlerts=$false;$w=$x.Workbooks.Open('%s');$x.CalculateFull();$w.Save();$w.Close();$x.Quit()" % (R / "livrables/Grille_de_score_credit_PME.xlsx")
subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
print("ok", wb.sheetnames)
