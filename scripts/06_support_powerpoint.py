"""Support de restitution du cas 1. Tous les chiffres viennent de tables/."""
import sys
from pathlib import Path
import re

import pandas as pd

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "scripts/support"))
from livrables import build_deck, num, pct  # noqa: E402

lire = lambda n: pd.read_csv(R / f"tables/{n}.csv")
test = lambda n, i: lire(n).query("echantillon == 'test 2013-2014'").set_index(i)
cl, rg, mt, mn = test("classes_de_risque", "classe"), test("regle_de_decision", "regle"), test("pertes_par_montant", "montant"), test("pertes_par_montant_et_note", ["montant", "classe"])
ql = lire("qualite_grille").set_index("echantillon").loc["test 2013-2014"]
gr, cb = lire("grille_de_score").set_index(["variable", "modalite"]), lire("quand_arrivent_les_pertes").set_index("montant")
vu, pr = lire("pertes_vues_selon_la_fenetre").set_index("prets"), lire("programme_arrete").set_index("groupe").taux_perte
an, tri = lire("risque_par_annee").set_index(["prets", "annee"]).risque, lire("ou_passer_le_temps").set_index("choisir_selon")
cp = lire("comparaison_modeles").query("cible == 'perte en 120 mois'").set_index("modele").gini
sev = lire("part_perdue_si_perte").set_index("montant").part_perdue
base, nor, com = (rg.loc[k] for k in ("Étude de base", "Étude normale", "Étude complète"))
gros = mt.loc[["350 001 à 1 million", "plus d'1 million"]].sum(numeric_only=True)
P, G = "350 000 $ au plus", "plus de 350 000 $"
arr = lambda x, n=-2: num(round(x, n))
d1 = lambda x: num(x, 1)
pts = lambda v, m: str(int(gr.points[(v, m)]))
SRC = "Source : U.S. Small Business Administration, prêts 7(a), données au 30 septembre 2026 ; calculs de l'auteur."
verif_c = lire("regle_de_decision").query("echantillon == 'vérification' and regle == 'Étude complète'").part_perdu.iloc[0]
part_b = lire("regle_part_de_la_banque").set_index("perte_comptee").part_etudes_completes["part de la banque"]
ans = [f"{int(m) // 12} an{'s' if int(m) > 12 else ''}" for m in cb.columns]
exemple = sum(int(gr.points[k]) for k in (("montant", "50 001 à 150 000"), ("garantie", "Sans garantie"), ("anciennete", "Création ou moins de 1 an"), ("secteur", "Hôtels et restaurants")))
assert exemple <= cl.score_max["C6"]
el = cl.prevu["C6"] * 60_000 * sev["50 001 à 150 000"]
assert 2_000 < el < 10_000
GM10, GM13 = pr["plus d'1 million : 2010-2012"], pr["plus d'1 million : 2013-2014"]
LM = [("25 000 $ au plus", "jusqu'à 25 000"), ("25 001 à 50 000 $", "25 001 à 50 000"), ("50 001 à 150 000 $", "50 001 à 150 000"),
      ("150 001 à 350 000 $", "150 001 à 350 000"), ("350 001 $ à 1 million", "350 001 à 1 million"), ("Plus d'1 million $", "plus d'1 million")]
case = lambda m, c: d1(mn.perte_pour_100[(m, c)]) if (m, c) in mn.index and mn.prets[(m, c)] >= 200 else "trop peu"

spec = {
    "meta": {"title": "Prêter à une petite entreprise : où passer du temps, à quelles conditions prêter", "author": "Ronald Oladé Dossou-Kohi",
             "footer": "Crédit aux petites entreprises | cas 1 : à qui prêter | décembre 2026"},
    "slides": [
        {"type": "title", "title": "Prêter à une petite entreprise : où passer du temps, à quelles conditions prêter",
         "subtitle": f"Une grille de score construite sur des prêts américains de 2010 à 2012, vérifiée sur {num(ql.prets)} prêts de 2013 et 2014, suivis pendant dix ans",
         "note": "Étude personnelle sur données publiques. Le comité de crédit est fictif. Ronald Oladé Dossou-Kohi, décembre 2026."},
        {"type": "stats", "title": "La note mesure le risque pour 100 $ prêtés ; le montant décide de l'argent perdu par dossier",
         "stats": [
             {"value": d1(cl.perte_pour_100["C6"]) + "\u00a0$", "label": f"perdus en dix ans pour 100 $ prêtés avec la moins bonne note, contre {d1(cl.perte_pour_100['C1'])} $ avec la meilleure", "tone": "bleu"},
             {"value": pct(tri.part_perdu["le montant"]), "label": f"de l'argent perdu se trouve dans le tiers des dossiers les plus gros, contre {pct(tri.part_perdu['la note'])} dans le tiers le plus mal noté", "tone": "bleu"},
             {"value": pct(vu.a_5_ans[G]), "label": "seulement des pertes connues sur les prêts de plus de 350 000 $ sont visibles au bout de cinq ans", "tone": "nuit"},
             {"value": "9/10", "label": "des prêts n'ont pas été perdus, même avec la moins bonne note : elle ne peut pas décider seule", "tone": "nuit"}],
         "takeaway": "Décision proposée : une étude de base pour tous, puis un temps d'étude réglé sur la perte attendue (risque x montant). La note sert à fixer les conditions du prêt."},
        {"type": "twocol", "title": "La question du comité : où passer du temps, et quels prêts sont risqués\u00a0?",
         "left": {"heading": "Ce que le comité veut savoir", "bullets": [
             "Avec quelques informations simples, peut-on repérer les prêts risqués ?",
             "Quelles demandes étudier vite, lesquelles étudier à fond ?",
             "Jusqu'où peut-on faire confiance à une note ?"]},
         "right": {"heading": "Les données", "bullets": [
             "Prêts américains à de petites entreprises, programme public 7(a)",
             "« Perdu » : inscrit en perte dans les dix ans",
             "Garantie du client : un bien donné par l'entreprise, déclaré par la banque. À part : l'État rembourse une partie des pertes à la banque",
             "Ni comptes de l'entreprise, ni retards de paiement, ni demandes refusées"]}},
        {"type": "process", "title": "La méthode est celle des banques : une grille simple, vérifiée sur d'autres prêts",
         "steps": [
             {"h": "Nettoyer", "t": "Prêts annulés ou jamais versés retirés. Informations connues après l'accord interdites."},
             {"h": "Regrouper", "t": "Chaque réponse reçoit un poids selon les pertes de 2010 à 2012."},
             {"h": "Donner des points", "t": "Régression logistique, puis points : 20 de plus, le risque est environ divisé par deux."},
             {"h": "Vérifier ailleurs", "t": f"{num(ql.prets)} prêts de 2013 et 2014, qui n'ont pas servi à construire la grille."},
             {"h": "Passer à l'argent", "t": "Risque x montant x part perdue : la perte attendue de chaque dossier."}],
         "source": "Sept informations testées, quatre gardées. Le nombre d'emplois, déclaré et jamais vérifié, est écarté : son effet ne s'explique pas."},
        {"type": "chart", "title": "Les gros prêts se perdent plus tard : au bout de cinq ans, on les croit plus sûrs qu'ils ne le sont",
         "chart": {"kind": "line", "pct": True, "format": "0%", "name": "Quand arrivent les pertes", "labels": ans, "valMin": 0, "valMax": 0.1,
                   "series": [{"name": "25 000 $ au plus", "values": [round(v, 4) for v in cb.loc["jusqu'à 25 000"]], "tone": "neutre"},
                              {"name": "Plus d'1 million $", "values": [round(v, 4) for v in cb.loc["plus d'1 million"]], "tone": "bleu"}]},
         "heading": "Pourquoi dix ans",
         "bullets": [f"Au-dessus de 350 000 $, {pct(vu.a_5_ans[G])} des pertes connues sont visibles à cinq ans, {pct(vu.a_10_ans[G])} à dix. En dessous : {pct(vu.a_5_ans[P])} et {pct(vu.a_10_ans[P])}.",
                     f"Le retard se réduit : la troisième année, {pct(an[(G, 3)], 1)} des gros prêts en cours sont perdus, contre {pct(an[(P, 3)], 1)} des autres ; la huitième, {pct(an[(G, 8)], 1)} contre {pct(an[(P, 8)], 1)}.",
                     "Ma première version s'arrêtait à cinq ans. J'ai refait l'étude."],
         "source": "Part des prêts de 2010 à 2012 déjà perdus, selon le temps passé depuis le versement. " + SRC},
        {"type": "table", "title": "La grille tient en quatre informations, et c'est le métier qui fait varier le plus les points",
         "header": ["Information", "La plus risquée", "Points", "La moins risquée", "Points", "Exemple : un restaurant", "Points"],
         "colW": [1.5, 1.7, 0.7, 1.6, 0.7, 2.1, 0.7], "fontSize": 12,
         "rows": [["Montant", "25 000 $ au plus", pts("montant", "jusqu'à 25 000"), "Plus d'1 million $", pts("montant", "plus d'1 million"), "60 000 $", pts("montant", "50 001 à 150 000")],
                  ["Garantie du client", "Sans garantie", pts("garantie", "Sans garantie"), "Avec garantie", pts("garantie", "Avec garantie"), "Sans garantie", pts("garantie", "Sans garantie")],
                  ["Âge de l'entreprise", "Moins de 1 an", pts("anciennete", "Création ou moins de 1 an"), "5 ans et plus", pts("anciennete", "5 ans et plus"), "Création", pts("anciennete", "Création ou moins de 1 an")],
                  ["Métier", "Commerce de détail", pts("secteur", "Commerce de détail"), "Finance et immobilier", pts("secteur", "Finance et immobilier"), "Hôtels et restaurants", pts("secteur", "Hôtels et restaurants")],
                  ["Total", "", "", "", "", "Note 6, la moins bonne", str(exemple)],
                  ["Perte attendue", "", "", "", "", f"{pct(cl.prevu['C6'], 1)} x 60 000 $ x {pct(sev['50 001 à 150 000'])}", arr(el) + "\u00a0$"]],
         "source": "Dernière ligne : risque de la note x montant x part du prêt perdue en cas de perte. Grille complète dans le fichier Excel.",
         "message": "Ce restaurant a la moins bonne note, mais demande peu d'argent : étude normale, conditions strictes. Il ne faut jamais augmenter le montant pour gagner des points."},
        {"type": "chart", "title": "Sur d'autres prêts, les pertes augmentent bien d'une note à l'autre",
         "chart": {"kind": "bar", "pct": True, "format": "0.0%", "name": "Prévu et constaté", "labels": [f"Note {i}" for i in range(1, 7)],
                   "series": [{"name": "Prévu par la grille", "values": [round(v, 4) for v in cl.prevu], "tone": "neutre"},
                              {"name": "Constaté", "values": [round(v, 4) for v in cl.taux_perte], "tone": "bleu"}]},
         "heading": "Lecture",
         "bullets": ["L'ordre des six notes tient.",
                     f"La grille prévoit trop de pertes : {pct(ql.taux_prevu, 1)} contre {pct(ql.taux_observe, 1)}.",
                     "Pour la note 6, la raison est surtout un programme arrêté en 2011, où 20 % des prêts ont été perdus.",
                     f"Au-dessus d'1 million $, les pertes ont baissé d'une période à l'autre : {pct(GM10, 1)}, puis {pct(GM13, 1)}."],
         "source": "Part des prêts perdus en dix ans. " + SRC},
        {"type": "table", "title": "À montant égal, une mauvaise note perd plus, mais la note sépare mal les prêts de plus d'1 million",
         "header": ["Montant du prêt"] + [f"Note {i}" for i in range(1, 7)], "colW": [2.4] + [1.1] * 6, "fontSize": 12,
         "rows": [[n] + [case(k, f"C{i}") for i in range(1, 7)] for n, k in LM] + [["Tous les montants"] + [d1(v) for v in cl.perte_pour_100],
                  ["  à la charge de la banque"] + [d1(v) for v in cl.perte_banque_pour_100]],
         "source": "Argent perdu en dix ans pour 100 $ prêtés, 2013 et 2014. « Trop peu » : moins de 200 prêts. Certaines cases ne comptent que 15 à 40 pertes. Dernière ligne : après la part remboursée par l'État américain."},
        {"type": "chart", "title": "Pour retrouver l'argent perdu, le montant compte plus que la note",
         "chart": {"kind": "bar", "pct": True, "format": "0%", "name": "Où passer le temps", "labels": ["Le tiers le plus mal noté", "Le tiers le plus gros", "Le tiers à plus forte perte attendue"],
                   "series": [{"name": "Part des prêts perdus retrouvée", "values": [round(v, 4) for v in tri.part_pertes], "tone": "neutre"},
                              {"name": "Part de l'argent perdu retrouvée", "values": [round(v, 4) for v in tri.part_perdu], "tone": "bleu"}]},
         "heading": "À nombre égal de dossiers",
         "bullets": [f"Les prêts de plus de 350 000 $ font {pct(gros.part_prets)} des dossiers, {pct(gros.part_prete)} de l'argent prêté et {pct(gros.part_perdu)} de l'argent perdu.",
                     f"Ils perdent moins pour 100 $ ({d1(100 * gros.perdu / gros.prete)} $), mais bien plus par dossier ({arr(gros.perdu / gros.prets, -3)} $).",
                     "Ajouter la note au montant aide un peu. Elle sert surtout à fixer les conditions."],
         "source": "Un tiers des prêts de 2013 et 2014, choisi de trois façons. " + SRC},
        {"type": "table", "title": "La règle : régler le temps d'étude sur la perte attendue du dossier",
         "header": ["Étude", "Perte attendue", "Part des dossiers", "Part de l'argent perdu", "Perte prévue par dossier ($)", "Perte constatée par dossier ($)"],
         "colW": [1.5, 1.9, 1.2, 1.4, 1.5, 1.5], "fontSize": 12,
         "rows": [[n, s_, pct(r.part_prets), pct(r.part_perdu), arr(r.attendue_par_dossier), arr(r.perte_par_dossier)]
                  for n, s_, r in (("De base", "2 000 $ au plus", base), ("Normale", "2 000 à 10 000 $", nor), ("Complète", "plus de 10 000 $", com))],
         "source": "Prêts de 2013 et 2014. La règle a été écrite après les avoir regardés. Sur les prêts de 2010 à 2012 gardés de côté, l'étude complète porte presque la même part : " + pct(verif_c) + ".",
         "message": f"Seuils : une étude normale coûte 200 $ de plus que la base, une complète 1 000 $ de plus que la normale, et chacune évite une perte sur dix de plus. Ce sont des hypothèses, à changer dans le fichier Excel. En comptant seulement la part de la banque, l'étude complète ne concernerait que {pct(part_b)} des dossiers."},
        {"type": "table", "title": "Aucun prêt sans étude de base : la perte attendue règle la profondeur, pas le minimum",
         "header": ["Étude", "Ce qu'elle contient"], "colW": [1.6, 7.4], "fontSize": 12,
         "rows": [["De base, pour tous", "Pièces, objet du prêt, derniers comptes ou relevés de compte, capacité à payer les échéances, passé de remboursement auprès du bureau d'information sur le crédit, garantie vérifiée"],
                  ["Normale", "La base, plus les comptes des trois dernières années analysés (rentabilité, dettes comparées au résultat, fonds propres, trésorerie) et une visite de l'entreprise"],
                  ["Complète", "La normale, plus les prévisions de trésorerie, les engagements dans les autres banques, l'évaluation de la garantie et l'avis d'une deuxième personne"]],
         "source": "Contenu proposé par l'auteur d'après les pratiques bancaires courantes. Les données ne permettent pas de le tester.",
         "message": "Une petite demande bien notée passe plus vite. Elle ne passe pas sans vérifier que l'entreprise peut payer ses échéances."},
        {"type": "table", "title": "Trois recommandations au comité de crédit",
         "header": ["Recommandation", "Pourquoi", "Comment savoir si ça marche"], "colW": [3.2, 3.2, 2.6], "fontSize": 12,
         "rows": [
             ["1. Régler le temps d'étude sur la perte attendue, après une étude de base pour tous", f"Un tiers des dossiers porte {pct(com.part_perdu)} de l'argent perdu", "Temps passé et argent perdu par type d'étude, chaque trimestre"],
             ["2. Utiliser la note pour les conditions : prix, garantie, montant plus faible. Refuser seulement après étude", f"La note 6 perd {d1(cl.perte_pour_100['C6'])} $ pour 100 $ prêtés, la note 1 en perd {d1(cl.perte_pour_100['C1'])}", "Marge moins pertes, par note"],
             ["3. Suivre chaque prêt pendant dix ans", f"À cinq ans, on ne voit que {pct(vu.a_5_ans[G])} des pertes connues des gros prêts", "Courbe des pertes par année d'accord"]],
         "source": "Prêts de 2013 et 2014, sauf la ligne 3 : 2010 à 2012.",
         "message": "À mesurer en appliquant la règle : la part des pertes qu'une étude plus longue évite vraiment. Les données publiques ne la donnent pas."},
        {"type": "chart", "title": "Quatre informations ne suffisent pas : la banque trie un peu mieux après avoir étudié le dossier",
         "chart": {"kind": "barH", "format": "0\\,00", "name": "Qualité du tri", "highlight": ["Grille, quatre informations"], "highlightTone": "bleu", "valMin": 0, "baseTone": "neutre",
                   "labels": ["Grille sans le montant", "Grille, quatre informations", "Calcul plus compliqué", "Taux fixé par la banque", "Grille et taux de la banque"],
                   "series": [{"name": "Gini", "values": [round(cp[k] * 100) for k in ("grille sans le montant", "grille", "modèle complexe, mêmes données", "taux d'intérêt seul", "grille + taux d'intérêt")]}]},
         "heading": "Ce que cela veut dire",
         "bullets": ["0 : tri au hasard. 1 : tri parfait. Tous ces tris restent modestes.",
                     "Un calcul plus compliqué gagne peu. Ce sont les informations qui manquent, d'abord les comptes de l'entreprise.",
                     "Le taux porte une partie de ce que la banque a appris en étudiant le dossier."],
         "source": "Coefficient de Gini sur les prêts de 2013 et 2014, pertes en dix ans. " + SRC},
        {"type": "twocol", "title": "Dans l'UEMOA, la méthode peut servir, pas ces points",
         "left": {"heading": "Ce qu'une banque aurait en plus", "bullets": [
             "Les comptes : une PME au sens de la BCEAO est inscrite au registre du commerce, fait au plus un milliard FCFA de chiffre d'affaires et produit des états financiers",
             "Le passé de remboursement, auprès du bureau d'information sur le crédit, avec l'accord du client",
             "Les retards de paiement de ses propres clients"]},
         "right": {"heading": "Ce qu'il faudrait changer", "bullets": [
             "L'événement : une créance est douteuse après plus de 90 jours d'impayé, 180 pour un financement de PME, ou plus tôt si la perte est probable",
             "Les seuils : les fixer avec le coût d'une étude dans la banque",
             "Les points, à recalculer sur ses propres prêts"]},
         "source": "Sources : BCEAO, instruction 026-11-2016, article 8 ; dispositif prudentiel de l'UMOA (2016), paragraphes 105, 135 et 155."},
        {"type": "bullets", "title": "Limites : ce que cette étude ne dit pas",
         "bullets": [
             "Sans les comptes de l'entreprise, ce n'est pas une prévision de défaillance. C'est un tri de profils.",
             "On ne voit que les prêts acceptés, avec le montant accordé. On ne sait rien des demandes refusées.",
             "La date de perte est celle de l'agence publique. Le temps de récupérer une garantie peut la retarder, surtout pour les gros prêts.",
             f"{pct(vu.encore_en_cours[G])} des prêts de plus de 350 000 $ de 2010 à 2012 sont encore en cours. Et en 2020, l'État a payé six mois d'échéances : ces pertes sont un peu sous-estimées.",
             "Ces prêts datent d'après la crise de 2008. Une nouvelle crise donnerait plus de pertes : c'est le sujet du cas 2.",
             "La règle a été refaite après une relecture critique, quand les prêts de 2013 et 2014 avaient déjà été regardés. Elle reste à vérifier sur d'autres prêts."],
         "source": SRC},
    ],
}


def insecables(v):  # jamais de « % », « $ » ou « ; » seul en début de ligne
    if isinstance(v, dict): return {k: x if k in ("format", "chart") else insecables(x) for k, x in v.items()}
    if isinstance(v, list): return [insecables(x) for x in v]
    return re.sub(r" ([;:?!%$»])", "\u00a0\\1", v) if isinstance(v, str) else v


build_deck(insecables(spec), R / "livrables/Grille_de_score_credit_PME.pptx", "contenu_support.json")
print("ok")
