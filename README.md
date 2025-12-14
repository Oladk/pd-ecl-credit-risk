# Scorecard PD + ECL (IFRS9) – Modélisation de risque crédit


## Résumé
Ce projet présente un prototype complet de **modélisation du risque de crédit** :
- Scorecard PD (probabilité de défaut à 12 mois) interprétable
- Calibration et validation du modèle
- Calcul de l’Expected Credit Loss (ECL = PD × LGD × EAD)
- Analyse de scénarios (baseline / adverse / optimistic)
- Restitution orientée impact financier (P&L)

---

## Objectif métier
- Évaluer le risque de défaut d’un portefeuille de crédits retail
- Produire des provisions attendues (ECL)
- Comprendre l’impact d’une variation du risque sur les résultats financiers
- Fournir un modèle explicable et gouvernable

---

## Données
Les données sont **synthétiques**, générées via un script Python afin de garantir la reproductibilité.

### Variables principales
- `balance` : encours du crédit
- `income` : revenu mensuel
- `monthly_payment` : mensualité
- `age` : âge du client
- `term` : durée du prêt (mois)
- `arrears_3m` : incidents de paiement récents
- `default_12m` : défaut à 12 mois (variable cible)

---

## Méthodologie
1. Génération et nettoyage des données
2. Feature engineering (DTI, ratios, vintage)
3. Construction d’une scorecard PD (régression logistique)
4. Évaluation et calibration (AUC, KS, courbe de calibration)
5. Calcul ECL (PD × LGD × EAD)
6. Scénarios de stress et analyse d’impact
7. Interprétabilité (coefficients, SHAP)

---

## Hypothèses IFRS9 (simplifiées)
- Horizon : 12 mois
- LGD = 45% (constante, paramétrable)
- EAD ≈ encours (approche conservative)
- Pas de segmentation stage 1 / stage 2 (prototype pédagogique)

---


---

## Installation
```bash
pip install -r requirements.txt
python src/generate_pd.py
jupyter lab

