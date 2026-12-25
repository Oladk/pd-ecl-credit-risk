# Journal des contrôles

Écrit par `scripts/check_results.py`, qui refait les chiffres depuis les fichiers bruts, en SQL.

**32 contrôles réussis sur 32.**

| Contrôle | Attendu | Obtenu | Résultat |
|---|---|---|---|
| Empreinte de FOIA_7a_FY2000_FY2009_asof_260930.csv | e0122bce7e46 | e0122bce7e46 | ok |
| Empreinte de FOIA_7a_FY2010_FY2019_asof_260930.csv | 39aa32b71fb5 | 39aa32b71fb5 | ok |
| Empreinte de 7a_504_foia_data_dictionary.xlsx | 777ba97a6f92 | 777ba97a6f92 | ok |
| Prêts du test, refaits en SQL | 85644 | 85644 | ok |
| Prêts perdus du test, refaits en SQL | 5063 | 5063 | ok |
| Prêts et pertes 2010-2012, refaits en SQL | (124107, 8695) | (124107, 8695) | ok |
| Prêts de plus de 350 000 $ : part des dossiers (%) | 25,70 | 25,70 | ok |
| Prêts de plus de 350 000 $ : part de l'argent prêté (%) | 78,79 | 78,79 | ok |
| Prêts de plus de 350 000 $ : part de l'argent perdu (%) | 64,09 | 64,09 | ok |
| Prêts de plus de 350 000 $ : perte moyenne par dossier | 23018 | 23018 | ok |
| Pertes connues des gros prêts vues à cinq et dix ans (%) | ('29,4', '83,7') | ('29,4', '83,7') | ok |
| Pertes du programme arrêté en 2011 (%) | 19,9 | 19,9 | ok |
| Prêts par note, refaits en SQL avec les points publiés | [7905, 19443, 14163, 17009, 18453, 8671] | [7905, 19443, 14163, 17009, 18453, 8671] | ok |
| Prêts perdus par note, refaits en SQL | [229, 764, 714, 1101, 1433, 822] | [229, 764, 714, 1101, 1433, 822] | ok |
| Les pertes augmentent à chaque note | True | True | ok |
| Règle : dossiers par type d'étude, refaits en SQL | [28728, 19083, 37833] | [28728, 19083, 37833] | ok |
| Règle : part de l'argent perdu par type d'étude (%) | ['75,1', '2,7', '22,2'] | ['75,1', '2,7', '22,2'] | ok |
| Règle : études complètes si l'on compte la part de la banque (%) | 6,08 | 6,08 | ok |
| Perte à la charge de la banque pour 100 $, par note | [0.37, 0.51, 0.69, 0.93, 1.24, 2.23] | [0.37, 0.51, 0.69, 0.93, 1.24, 2.23] | ok |
| Stabilité : PSI le plus élevé (seuil d'alerte 0,10) | < 0,10 | 0.049 | ok |
| Excel : l'exemple est calculé et enregistré (score, note, étude) | (572, 6, 'Normale') | (572, 6, 'Normale') | ok |
| Excel : scores refaits en formules différents du programme | 0 | 0 | ok |
| Excel : colonnes de nom ou d'adresse | 0 | 0 | ok |
| Excel : somme des points de la grille | 3549 | 3549 | ok |
| « 6,7 $ » (note 6, pour 100 $) dans le README et le support | oui, oui | oui, oui | ok |
| « 1,5 $ » (note 1, pour 100 $) dans le README et le support | oui, oui | oui, oui | ok |
| « 75 % » (argent perdu, étude complète) dans le README et le support | oui, oui | oui, oui | ok |
| « 79 % » (argent prêté, gros prêts) dans le README et le support | oui, oui | oui, oui | ok |
| « 64 % » (argent perdu, gros prêts) dans le README et le support | oui, oui | oui, oui | ok |
| « 29 % » (gros prêts à cinq ans) dans le README et le support | oui, oui | oui, oui | ok |
| Liens internes du README qui n'existent pas | [] | [] | ok |
| Tiret long dans le README, le journal ou le support | 0 | 0 | ok |
