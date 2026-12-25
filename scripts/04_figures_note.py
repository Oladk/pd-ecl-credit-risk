"""Graphiques et note d'une page du cas 1. Tous les chiffres viennent de tables/."""
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "scripts/support"))
from livrables import BLUE, num, pct  # noqa: E402
from note_simple import SIGNATURE, barres, build_note  # noqa: E402

CLAIR, ROUGE, GRIS = "#A9C1DA", "#C0392B", "#4A5568"
brut = lambda n: pd.read_csv(R / f"tables/{n}.csv")
test = lambda n, i: brut(n).query("echantillon == 'test 2013-2014'").set_index(i)
cl, rg = test("classes_de_risque", "classe"), test("regle_de_decision", "regle")
t = brut("qualite_grille").set_index("echantillon").loc["test 2013-2014"]
cb, pg = brut("quand_arrivent_les_pertes").set_index("montant"), brut("piege_duree").set_index("issue").part_ronde
tri = brut("ou_passer_le_temps").set_index("choisir_selon")
cp = brut("comparaison_modeles").query("cible == 'perte en 120 mois'").set_index("modele").gini


def nettoyer(ax):
    for b in ("top", "right", "left"):
        ax.spines[b].set_visible(False)
    ax.set_yticks([]); ax.tick_params(length=0)


# 1. Quand les pertes arrivent, petits et gros prêts
fig, ax = plt.subplots(figsize=(8, 3.4))
ans = [int(m) // 12 for m in cb.columns]
for m, coul, nom in (("jusqu'à 25 000", CLAIR, "Prêts de 25 000 $ au plus"), ("plus d'1 million", BLUE, "Plus d'1 million $")):
    y = cb.loc[m] * 100
    texte = GRIS if coul == CLAIR else coul
    ax.plot(ans, y, color=coul, lw=2.4); ax.text(10.12, y.iloc[-1], f"{nom} : {pct(y.iloc[-1] / 100, 1)}", va="center", fontsize=9, color=texte)
    ax.text(4.95, y.iloc[4] + .3, pct(y.iloc[4] / 100, 1), ha="right", fontsize=9, color=texte)
ax.axvline(5, color="#C9CED6", lw=1, ls="--", zorder=0)
ax.set_xlim(1, 13.4); ax.set_ylim(0, 10.6); ax.set_xticks(ans, [f"{a} an{'s' if a > 1 else ''}" for a in ans], fontsize=8.5); nettoyer(ax); ax.spines["bottom"].set_bounds(1, 10)
fig.tight_layout(); fig.savefig(R / "figures/quand_arrivent_les_pertes.png", dpi=180)

# 2. Prévu et constaté par note
fig, ax = plt.subplots(figsize=(8, 3.1)); x = range(len(cl))
for dec, col, coul, nom in ((-.2, "prevu", CLAIR, "Prévu par la grille"), (.2, "taux_perte", BLUE, "Constaté sur 2013 et 2014")):
    ax.bar([i + dec for i in x], cl[col] * 100, .38, color=coul, label=nom)
    for i, v in enumerate(cl[col]): ax.text(i + dec, v * 100 + .2, pct(v, 1), ha="center", fontsize=8.5, color=GRIS)
ax.set_xticks(list(x), [f"Note {i + 1}" for i in x], fontsize=9); nettoyer(ax); ax.legend(frameon=False, fontsize=9, loc="upper left")
fig.tight_layout(); fig.savefig(R / "figures/notes_prevu_constate.png", dpi=180)

# 3. Le piège de la durée
fig, a = plt.subplots(1, 2, figsize=(8, 3))
a[0].bar(["Remboursés", "Perdus"], pg[["Remboursé", "Passé en perte"]] * 100, .55, color=[CLAIR, ROUGE])
for i, v in enumerate(pg[["Remboursé", "Passé en perte"]]): a[0].text(i, v * 100 + 1.5, pct(v), ha="center", fontsize=9)
a[0].set_title("Prêts dont la durée est un nombre rond d'années", fontsize=9, loc="left", color=BLUE)
v = [cp["grille"], cp["modèle complexe + durée (interdit)"]]
a[1].bar(["Sans la durée\n(notre grille)", "Avec la durée\n(résultat faux)"], v, .55, color=[BLUE, ROUGE])
for i, k in enumerate(v): a[1].text(i, k + .02, num(k, 2), ha="center", fontsize=9)
a[1].set_title("Qualité du tri (0 = hasard, 1 = parfait)", fontsize=9, loc="left", color=BLUE)
a[0].set_ylim(0, 100); a[1].set_ylim(0, 1.05)
for b in a: nettoyer(b)
fig.tight_layout(); fig.savefig(R / "figures/piege_duree.png", dpi=180)

# 4. À nombre égal de dossiers étudiés à fond : la note ou le montant ?
fig, ax = plt.subplots(figsize=(8, 3))
for k, (c, coul, nom) in enumerate((("part_pertes", CLAIR, "Part des prêts perdus retrouvée"), ("part_perdu", BLUE, "Part de l'argent perdu retrouvée"))):
    pos = [i + (k - .5) * .4 for i in range(3)]
    ax.bar(pos, tri[c] * 100, .37, color=coul, label=nom)
    for q, w in zip(pos, tri[c]): ax.text(q, w * 100 + 1.2, pct(w), ha="center", fontsize=9, color=GRIS)
ax.set_xticks(range(3), ["Le tiers le plus mal noté", "Le tiers le plus gros", "Le tiers avec la plus forte\nperte attendue"], fontsize=9)
ax.set_ylim(0, 96); nettoyer(ax); ax.legend(frameon=False, fontsize=9, loc="upper left", ncols=2); fig.tight_layout()
fig.savefig(R / "figures/ou_passer_le_temps.png", dpi=180)

# 5. La note d'une page
complete, GM = rg.loc["Étude complète"], cb.loc["plus d'1 million"]
p100 = [cl.perte_pour_100[f"C{i}"] for i in range(1, 7)]
graphique = barres([f"Note {i}" + {1: " (la meilleure)", 6: " (la moins bonne)"}.get(i, "") for i in range(1, 7)], p100, [num(v, 1) + "\u00a0$" for v in p100], hauteur=2.0)

build_note(
    R / "livrables/Note_credit_PME_cas1.pdf",
    titre="Prêter à une petite entreprise : où passer du temps, à quelles conditions prêter",
    qui=SIGNATURE + "J'ai construit une note de risque sur de vrais prêts américains, puis je l'ai vérifiée sur d'autres prêts. Outils : Python, SQL, Excel.",
    question="Une banque reçoit beaucoup de demandes de prêt de petites entreprises. Elle n'a pas le temps de toutes les étudier à fond. "
             "Avec quatre informations simples, peut-on savoir où passer du temps, et quels prêts sont risqués ?",
    reponse="<b>Trier, oui. Décider sans étude, non.</b> Quatre informations donnent une note de 1 à 6 : le montant, la garantie donnée par le client, l'âge de l'entreprise et son métier. "
            f"Sur dix ans, {num(p100[5], 1)} $ ont été perdus pour 100 $ prêtés avec la moins bonne note, contre {num(p100[0], 1)} $ avec la meilleure. "
            "Mais même avec la moins bonne note, neuf prêts sur dix ne sont pas perdus.",
    graphique_titre="Argent perdu en dix ans pour 100 $ prêtés, selon la note",
    graphique=graphique,
    constats=[
        ("L'argent perdu se trouve surtout dans les gros prêts.", f"Le tiers des prêts les plus gros porte {pct(tri.part_perdu['le montant'])} de l'argent perdu. Le tiers le plus mal noté n'en porte que {pct(tri.part_perdu['la note'])}, car les mauvaises notes vont surtout à de petits prêts."),
        ("Les gros prêts se perdent plus tard.", f"Au-dessus d'1 million de dollars, {pct(GM.iloc[4], 1)} sont perdus au bout de cinq ans, mais {pct(GM.iloc[9], 1)} au bout de dix."),
        ("Quatre informations ne suffisent pas.", "Il manque les comptes de l'entreprise et ses anciens remboursements. Un calcul plus compliqué n'y change presque rien."),
    ],
    recommandations=[
        ("Étudier à fond les dossiers qui peuvent coûter le plus :", f"le risque de la note, multiplié par le montant. Le premier tiers porte {pct(complete.part_perdu)} de l'argent perdu. Garder une étude de base pour tous."),
        ("Utiliser la note pour les conditions.", "Mauvaise note : prix plus élevé, garantie ou montant réduit. Refuser seulement après étude. Au-dessus d'1 million de dollars, la note sépare mal les prêts."),
        ("Suivre les prêts pendant dix ans, pas cinq.", "Sinon, les gros prêts paraissent plus sûrs qu'ils ne le sont."),
    ],
    reserves=[
        "Ce sont des prêts américains. Ailleurs, il faut reprendre la méthode et recalculer la note.",
        f"Les pertes sont comptées en entier. Aux États-Unis, l'État en rembourse une partie : la banque perd {num(cl.perte_banque_pour_100['C6'], 1)} $ sur 100 $ avec la moins bonne note.",
        "On ne voit que les prêts acceptés. Les demandes refusées ne sont pas publiées.",
    ],
    sources=f"Source : agence américaine des petites entreprises (SBA), prêts « 7(a) », données publiques au 30 septembre 2026. Note construite sur des prêts de 2010 à 2012, vérifiée sur {num(t.prets)} prêts de 2013 et 2014. Étude complète : <a href=\"https://github.com/Oladk/pd-ecl-credit-risk\">github.com/Oladk/pd-ecl-credit-risk</a>",
)
