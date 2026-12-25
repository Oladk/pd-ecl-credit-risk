# Prêter à une petite entreprise : où passer du temps, à quelles conditions prêter

Une banque reçoit beaucoup de demandes de prêt de petites entreprises. Elle ne peut pas toutes les étudier à fond. **Avec quatre informations simples, peut-on savoir où passer du temps, et quels prêts sont risqués ?**

J'ai construit une grille de score, l'outil que les banques utilisent pour cela, sur de vrais prêts américains accordés de 2010 à 2012. Je l'ai vérifiée sur 85 644 prêts de 2013 et 2014, suivis pendant dix ans.

**Étude personnelle sur données publiques. Le comité de crédit est fictif.**

**À ouvrir :**
- [note d'une page](livrables/Note_credit_PME_cas1.pdf), pour tout comprendre en deux minutes ;
- [support de 15 pages](livrables/Grille_de_score_credit_PME.pdf), aussi en [PowerPoint](livrables/Grille_de_score_credit_PME.pptx) ;
- [fichier Excel](livrables/Grille_de_score_credit_PME.xlsx) : on saisit quatre informations, il donne la note, la perte attendue et l'étude conseillée ;
- [journal de bord](docs/journal_de_bord.md), avec les deux erreurs que j'ai corrigées en route.

## La réponse : trier, oui ; décider sans étude, non

La grille donne une note de 1 (la meilleure) à 6, avec le montant du prêt, la garantie du client, l'âge de l'entreprise et son métier.

| Note | Prêts perdus en dix ans | Argent perdu pour 100 $ prêtés | Dont à la charge de la banque |
|---|---|---|---|
| 1 | 2,9 % | 1,5 $ | 0,4 $ |
| 2 | 3,9 % | 1,9 $ | 0,5 $ |
| 3 | 5,0 % | 2,5 $ | 0,7 $ |
| 4 | 6,5 % | 3,2 $ | 0,9 $ |
| 5 | 7,8 % | 4,4 $ | 1,2 $ |
| 6 | 9,5 % | 6,7 $ | 2,2 $ |

*Prêts de 2013 et 2014. « Perdu » : inscrit en perte dans les dix ans. L'État américain rembourse à la banque une partie des pertes, d'où la dernière colonne.*

L'ordre des notes tient sur des prêts qui n'ont pas servi à construire la grille. Mais même avec la note 6, neuf prêts sur dix n'ont pas été perdus. Et sans les comptes de l'entreprise, ce n'est pas une prévision de défaillance : c'est un tri de profils. La note ne peut donc pas accorder un prêt.

**Trois recommandations au comité :**

1. **Régler le temps d'étude sur la perte attendue**, c'est-à-dire le risque de la note x le montant x la part du prêt perdue en cas de perte. Un tiers des dossiers porte 75 % de l'argent perdu. Une étude de base reste obligatoire pour tous : comptes ou relevés, capacité à payer les échéances, passé de remboursement, garantie vérifiée.
2. **Utiliser la note pour les conditions** : prix, garantie, montant plus faible. Refuser seulement après étude. À montant égal, une mauvaise note perd plus d'argent : de 25 000 $ à 1 million, environ trois fois plus en note 6 qu'en note 1 sur les prêts de 2013 et 2014. Au-dessus d'1 million, qui fait plus de la moitié de l'argent prêté, la note sépare mal les prêts.
3. **Suivre chaque prêt pendant dix ans, pas cinq.** À cinq ans, on ne voit que 29 % des pertes connues des prêts de plus de 350 000 $.

## Pourquoi le montant décide du temps d'étude

![À nombre égal de dossiers, ce que l'on retrouve selon la façon de choisir](figures/ou_passer_le_temps.png)

Les prêts de plus de 350 000 $ font 26 % des dossiers, 79 % de l'argent prêté et 64 % de l'argent perdu. Pour 100 $ prêtés, ils perdent moins que les autres : 2,0 $. Mais par dossier, ils coûtent 23 000 $ en moyenne, parce qu'ils sont gros.

| Étude | Perte attendue du dossier | Part des dossiers | Part de l'argent perdu | Perte prévue par dossier | Perte constatée par dossier |
|---|---|---|---|---|---|
| De base | 2 000 $ au plus | 22 % | 3 % | 1 300 $ | 1 100 $ |
| Normale | 2 000 à 10 000 $ | 44 % | 22 % | 4 900 $ | 4 600 $ |
| Complète | plus de 10 000 $ | 34 % | 75 % | 28 100 $ | 20 700 $ |

La règle est écrite avec les prêts de 2010 à 2012. Sur ceux de la même période gardés de côté, l'étude complète porte 76 % de l'argent perdu, presque comme en 2013 et 2014.

Les seuils viennent d'hypothèses, pas des données : une étude normale coûte 200 $ de plus que la base, une étude complète 1 000 $ de plus que la normale, et chacune évite une perte sur dix de plus. Chaque banque met les siennes dans le fichier Excel. La perte est comptée en entier, comme s'il n'y avait pas de garantie de l'État. Une banque qui ne compterait que sa part ferait bien moins d'études complètes : 6 % des dossiers au lieu de 34 %.

## Les deux erreurs que j'ai corrigées

**1. Regarder cinq ans au lieu de dix.**

![Part des prêts déjà perdus selon le temps passé depuis le versement](figures/quand_arrivent_les_pertes.png)

Ma première version comptait les pertes sur cinq ans. Les gros prêts y semblaient très sûrs, car ils se perdent plus tard. Sans doute parce qu'ils sont remboursés sur plus longtemps, et parce que récupérer une garantie prend du temps ; les données ne permettent pas de le prouver. Passer à dix ans corrige le niveau de risque affiché. L'ordre des prêts, lui, ne change presque pas.

**2. Régler le temps d'étude sur la note.** C'était ma première recommandation. Une relecture critique a montré qu'elle ne tenait pas : pour les prêts jusqu'à 350 000 $, un dossier mal noté perdait en moyenne la même somme qu'un dossier bien noté, environ 4 200 $, parce que les mauvaises notes vont surtout à de petits prêts. J'ai refait la règle avec la perte attendue. Elle est calculée sur 2010-2012 seulement, mais j'avais déjà regardé les prêts de 2013 et 2014 : elle reste à vérifier sur d'autres prêts.

## Un piège dans les données : la durée du prêt

La durée du prêt semble prédire les pertes presque parfaitement (Gini de 0,91). C'est faux : tout indique qu'elle est modifiée après la perte. 87 % des prêts remboursés ont une durée en nombre rond d'années, contre 10 % des prêts perdus. L'utiliser revient à lire la réponse. Elle est interdite dans la grille.

![Durées rondes des prêts remboursés et perdus, et qualité du tri avec et sans la durée](figures/piege_duree.png)

## La grille

| Information | La plus risquée | Points | La moins risquée | Points |
|---|---|---|---|---|
| Montant du prêt | 25 000 $ au plus | 140 | plus d'1 million $ | 154 |
| Garantie du client | sans garantie | 141 | avec garantie | 150 |
| Âge de l'entreprise | création ou moins de 1 an | 140 | 5 ans et plus | 152 |
| Métier | commerce de détail | 139 | finance et immobilier | 162 |

Plus le total est élevé, moins le prêt est risqué. 20 points de plus : le risque est environ divisé par deux. La grille complète est dans [`grille_de_score.csv`](tables/grille_de_score.csv).

Il ne faut jamais augmenter le montant d'un prêt pour gagner des points. Sans le montant, la grille trie presque aussi bien (0,20 au lieu de 0,21).

## Jusqu'où lui faire confiance

| Contrôle sur les prêts de 2013 et 2014 | Résultat | Lecture |
|---|---|---|
| Qualité du tri (Gini, 0 = hasard, 1 = parfait) | 0,21 (entre 0,19 et 0,22) | Un tri modeste : quatre informations ne suffisent pas pour décider |
| Même mesure, prêts jusqu'à 350 000 $, puis au-dessus | 0,18 et 0,17 | À taille proche, le tri est encore plus modeste |
| Taux d'intérêt fixé par la banque | 0,23 | La banque trie un peu mieux, une fois le dossier étudié |
| Grille et taux ensemble | 0,25 | Chacun apporte quelque chose |
| Modèle plus complexe, mêmes données | 0,22 | Le gain est faible : ce sont les informations qui manquent |
| Pertes prévues et constatées | 6,8 % et 5,9 % | La grille prévoit trop de pertes |
| Profil des demandes par rapport à 2010-2012 (PSI) | 0,05 au plus | Stable ; l'alerte commence à 0,10 |

![Part des prêts perdus prévue et constatée, par note](figures/notes_prevu_constate.png)

Pour la note 6, l'écart vient surtout d'un programme arrêté en 2011, Community Express, où 20 % des prêts ont été perdus. Sans lui, elle aurait perdu 9,6 % en 2010-2012, contre 9,5 % ensuite. Ce programme n'explique pas le reste : au-dessus d'1 million de dollars, où il ne prêtait pas, les pertes sont passées de 5,1 % à 3,3 % d'une période à l'autre.

## Et dans l'UEMOA ?

La méthode peut servir, pas ces points. Une banque de l'Union aurait mieux que ces quatre informations, et devrait changer trois choses :

- **L'événement.** Ici, on prédit une perte définitive. La règle de la BCEAO déclare une créance douteuse après plus de 90 jours d'impayé, délai porté à 180 jours pour les financements aux petites et moyennes entreprises, ou plus tôt si la perte est probable ([instruction n° 026-11-2016](https://www.bceao.int/sites/default/files/2017-11/instruction_no_026-11-2016_-_relative_a_la_comptabilisation_et_a_l_evaluation_des_engagements_en_souffrance.pdf), article 8 ; [dispositif prudentiel de 2016](https://www.bceao.int/sites/default/files/2017-11/_annexe_decision_013_24_06_2016-_bceao-dispositif_prudentiel_de_l_umoa-2016-1.pdf), paragraphe 155). C'est plus tôt, et plus utile pour agir. Pour ce texte, une PME est inscrite au registre du commerce, réalise au plus un milliard FCFA de chiffre d'affaires hors taxes et produit des états financiers (paragraphe 105).
- **Les informations.** Ajouter les comptes de l'entreprise et son passé de remboursement, connu du bureau d'information sur le crédit, avec l'accord du client.
- **Les seuils et les points.** Fixer les seuils avec le coût d'une étude dans la banque, et recalculer les points sur ses propres prêts.

## Limites

- On ne voit que les prêts acceptés, avec le montant accordé et la garantie déclarée par la banque. Les demandes refusées ne sont pas publiées, donc la grille ne dit pas quoi faire d'un profil que les banques refusaient.
- Il manque ce qu'un comité regarde d'abord : les comptes, l'objet du prêt, l'apport, les engagements dans les autres banques, la qualité du dirigeant.
- Les retards de paiement ne sont pas publiés. Une perte est enregistrée bien après les premiers impayés, à la date retenue par l'agence publique.
- 6 % des prêts de plus de 350 000 $ accordés de 2010 à 2012 sont encore en cours. Leurs pertes futures ne sont pas comptées.
- En 2020, l'État américain a payé six mois d'échéances. Les pertes de 2020 et 2021 sont sans doute un peu sous-estimées.
- La note aide à fixer les conditions, mais l'étude ne dit pas quel prix demander : elle ne connaît ni la marge ni le coût de l'argent de la banque.
- Ces prêts datent d'après la crise de 2008. Une nouvelle crise donnerait plus de pertes.
- La règle dit où passer du temps. Ce qu'une étude plus longue évite vraiment reste à mesurer en l'appliquant.

## La méthode, pour les spécialistes

- **Événement :** passage en perte dans les 120 mois après le premier versement (années budgétaires américaines, d'octobre à septembre). Tous les prêts retenus sont observés sur 120 mois. Ce n'est pas une probabilité de défaut à 90 jours.
- **Échantillons :** 70 % des prêts de 2010 à 2012 pour construire (86 579), 30 % pour vérifier (37 528), 2013 et 2014 pour tester (85 644).
- **Modèle :** réponses regroupées, poids WoE, sélection par la valeur d'information (seuil de 0,02), régression logistique, conversion en points (600 points pour 20 prêts sans perte contre 1 perdu, 20 points pour doubler ce rapport).
- **Perte attendue :** risque moyen de la note x montant x part perdue par tranche de montant (de 81 % pour les plus petits prêts à 51 % pour les plus gros), mesurés sur la construction seulement.
- **Écarté :** le nombre d'emplois, déclaré et jamais vérifié, dont l'effet ne s'explique pas. Interdits car connus après l'accord : la durée, le statut, la revente. Gardé seulement comme point de comparaison : le taux d'intérêt.
- **Contrôles :** Gini et KS, intervalles à 95 % par rééchantillonnage, pertes prévues contre constatées, ordre des notes, stabilité (PSI). Le script [`check_results.py`](scripts/check_results.py) refait les chiffres clés depuis les fichiers bruts, en SQL ([résultats](docs/journal_des_controles.md)).

## Refaire l'étude

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python scripts/01_telecharger.py
python scripts/02_preparer.py
python scripts/03_grille.py
python scripts/03b_piege_duree.py
python scripts/04_figures_note.py
python scripts/05_modele_excel.py
cd scripts/support && npm install && cd ../..
python scripts/06_support_powerpoint.py
python scripts/check_results.py
```

Le téléchargement pèse 574 Mo. Les données brutes ne sont pas dans le dépôt ; leurs adresses et leurs empreintes sont dans [`sources.csv`](data/sources.csv). L'agence met ses fichiers à jour chaque trimestre, donc l'adresse peut changer. La note utilise Microsoft Edge, et la version PDF du support utilise PowerPoint.

**In brief (English).** A credit scorecard for small business loans, built on U.S. SBA 7(a) loans approved in 2010-2012 and tested on 85,644 loans from 2013-2014, each followed for ten years. Four pieces of information rank the loans in the right order (USD 6.7 lost per 100 lent in the worst grade, 1.5 in the best), but only coarsely (Gini 0.21). Loan size, not the grade, drives how much money a file can lose: one third of files, picked by expected loss, holds 75% of the money lost. So expected loss sets the review time, and the grade helps set the terms. A five-year window hid the risk of large loans, which fail later.

## Source et licence

- Données : U.S. Small Business Administration, [prêts 7(a)](https://data.sba.gov/dataset/7a-504-foia), à jour au 30 septembre 2026, domaine public. Aucun nom d'entreprise ni de banque dans ce dépôt.
- Code et documents : licence MIT.
- Auteur : Ronald Oladé Dossou-Kohi, décembre 2026.
