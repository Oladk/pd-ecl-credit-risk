# Journal de bord

Ce que j'ai cherché, ce que j'ai trouvé et ce que j'ai changé, dans l'ordre.

## 21 décembre : la question et les données

- Question fixée avant tout calcul : avec ce que l'entreprise dit le jour de sa demande, quels dossiers étudier vite, lesquels étudier à fond ?
- Source choisie : les prêts garantis par l'agence américaine des petites entreprises. Ce sont de vrais prêts, publics, avec la date et le montant de chaque perte. Je n'ai pas trouvé de fichier public de ce type pour l'UEMOA.
- 1 236 084 lignes pour 2000 à 2019. Retirés : 1 414 lignes identiques sur toutes les colonnes, 148 037 prêts annulés ou jamais versés, 1 558 prêts sans date de versement ou de perte.
- Le fichier n'a pas de numéro de prêt. Deux vrais prêts identiques sur toutes les colonnes seraient donc comptés une seule fois.

## 21 décembre : le piège de la durée

- La durée du prêt donnait un résultat presque parfait. C'est trop beau pour être vrai.
- Vérification : 87 % des prêts remboursés ont une durée en nombre rond d'années, contre 10 % des prêts perdus. La durée est donc modifiée après la perte.
- Décision : durée interdite, comme le statut et la revente du prêt.

## 21 décembre : deux choix de prudence

- **Nombre d'emplois écarté.** « 0 ou non renseigné » sortait moins risqué que « 1 à 5 ». Je ne saurais pas l'expliquer à un comité, et l'agence dit ne pas vérifier ce chiffre. Le gain perdu est très faible.
- **Réponses rares neutralisées.** Une réponse vue dans moins de 500 prêts reçoit un poids neutre.

## 25 décembre : l'erreur de fond, cinq ans au lieu de dix

- En cherchant ce qu'un directeur des risques me reprocherait, j'ai tracé la date des pertes selon le montant.
- Au-dessus de 350 000 $, 29 % seulement des pertes connues arrivent dans les cinq premières années, contre 63 % pour les autres prêts.
- Ma première grille mesurait donc en partie *quand* un prêt se perd. Elle rangeait les gros prêts parmi les plus sûrs.
- Décision : tout refaire sur dix ans, avec les mêmes prêts, les mêmes questions et la même méthode. Rien d'autre n'a été réglé après avoir vu le test.
- Conséquence : les gros prêts retrouvent leur vrai niveau de risque. L'ordre des prêts ne change presque pas : jugées toutes les deux sur dix ans, l'ancienne grille et la nouvelle trient aussi bien (0,21). Mais ce chiffre est moins flatteur que celui que j'affichais sur cinq ans (0,32), et elle ne bat plus le taux fixé par la banque. « Accord rapide » est devenu « étude courte », car une grille de ce niveau ne peut pas accorder un prêt seule.

## 25 décembre : pourquoi la grille prévoit trop de pertes

- 6,8 % de pertes prévues sur 2013 et 2014, 5,9 % constatées.
- Une partie de l'écart vient d'un programme arrêté en 2011, Community Express, où 20 % des prêts ont été perdus. Il pesait dans la construction et n'existe plus dans le test.
- Je n'ai pas corrigé la grille après coup : l'écart est montré.

## 25 décembre : la règle dans l'UEMOA

- Mon brouillon disait qu'une créance devient douteuse après 90 jours d'impayé. En lisant les textes de la BCEAO, j'ai vu que le délai passe à 180 jours pour les financements aux petites et moyennes entreprises. Corrigé.

## 25 décembre : la relecture critique, et une règle refaite

J'ai fait relire l'étude avec un œil neuf et sévère, puis j'ai vérifié chaque reproche par le calcul.

- **La règle ne tenait pas.** Je réglais le temps d'étude sur la note pour les prêts jusqu'à 350 000 $. Or un dossier mal noté y perdait en moyenne la même somme qu'un dossier bien noté, environ 4 200 $. Les mauvaises notes vont surtout à de petits prêts.
- **Un chiffre manquait.** J'écrivais que les gros prêts font 64 % de l'argent perdu, sans dire qu'ils font 79 % de l'argent prêté.
- **Le seuil de 350 000 $ n'avait pas de raison.** Aucune cassure n'apparaît à ce montant.
- **L'étude courte allait trop vite.** Elle ne demandait ni les comptes, ni la capacité à payer, ni le passé de remboursement.

Ce que j'ai changé :

- le temps d'étude dépend de la perte attendue (risque x montant x part perdue), et une étude de base est obligatoire pour tous ;
- la note sert à fixer les conditions du prêt ;
- la courbe des pertes utilise seulement 2010-2012, pour ne pas regarder les prêts du test ;
- l'argent perdu est montré avant et après la part remboursée par l'État américain.

La grille elle-même n'a pas bougé. La nouvelle règle a été écrite après avoir vu les prêts de 2013 et 2014. Elle est donc à vérifier sur d'autres prêts.

Une deuxième lecture a encore trouvé trois choses, corrigées aussi : le seuil de l'étude complète était mal justifié (il faut comparer chaque étude à la précédente, pas à la base) ; la note sépare mal les prêts de plus d'1 million de dollars, et je ne le disais pas ; les gros prêts rattrapent une partie de leur retard après cinq ans, mais restent un peu moins risqués.
