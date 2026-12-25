"""Construit la base d'analyse : un prêt versé par ligne, sans nom ni adresse.

Entrée : data/01_brut (jamais modifié). Sortie : data/02_propre/prets.parquet et tables/controles_donnees.csv
"""
from pathlib import Path
import duckdb

R = Path(__file__).resolve().parents[1]
(R / "data/02_propre").mkdir(parents=True, exist_ok=True)
(R / "tables").mkdir(exist_ok=True)
con = duckdb.connect()

fichiers = [str(p).replace("\\", "/") for p in sorted((R / "data/01_brut").glob("FOIA_7a_*.csv"))]
con.sql(f"CREATE TEMP TABLE brut AS SELECT * FROM read_csv({fichiers}, all_varchar=true, union_by_name=true)")
# Il n'y a pas de numéro de prêt : on ne retire que les lignes identiques sur toutes les colonnes.
con.sql("CREATE TEMP TABLE uniques AS SELECT DISTINCT * FROM brut")

con.sql("""
CREATE TEMP TABLE prets AS
SELECT
    md5(CAST(uniques AS VARCHAR)) AS cle,  -- empreinte de la ligne brute, pour la retrouver
    CAST(ApprovalFY AS INT) AS annee,
    CAST(FirstDisbursementDate AS DATE) AS date_versement,
    CAST(ChargeOffDate AS DATE) AS date_perte,
    CAST(GrossApproval AS DOUBLE) AS montant,
    CAST(SBAGuaranteedApproval AS DOUBLE) / CAST(GrossApproval AS DOUBLE) AS part_garantie,
    CAST(InitialInterestRate AS DOUBLE) AS taux,
    CAST(CAST(TermInMonths AS DOUBLE) AS INT) AS duree_mois,
    CAST(CAST(JobsSupported AS DOUBLE) AS INT) AS emplois,
    CAST(GrossChargeOffAmount AS DOUBLE) AS montant_perdu,
    ProcessingMethod AS programme,
    CASE RevolverStatus WHEN 'Y' THEN 'Ligne de crédit' ELSE 'Prêt classique' END AS type_credit,
    CASE CollateralInd WHEN 'Y' THEN 'Avec garantie' ELSE 'Sans garantie' END AS garantie,
    CASE BusinessType WHEN 'CORPORATION' THEN 'Société' WHEN 'PARTNERSHIP' THEN 'Société de personnes'
                      WHEN 'INDIVIDUAL' THEN 'Entreprise individuelle' ELSE 'Inconnu' END AS forme,
    CASE
        WHEN BusinessAge LIKE 'Startup%' OR BusinessAge LIKE 'New%' THEN 'Création ou moins de 1 an'
        WHEN BusinessAge LIKE 'Less than%' THEN '2 à 4 ans'
        WHEN BusinessAge LIKE 'Existing, 5%' THEN '5 ans et plus'
        WHEN BusinessAge LIKE 'Existing or more%' THEN 'Plus de 2 ans (codage 2018)'
        WHEN BusinessAge = 'Change of Ownership' THEN 'Reprise (codage 2018)'
        ELSE 'Non renseigné' END AS anciennete,
    LEFT(NaicsCode, 2) AS secteur,
    LoanStatus AS statut,
    -- mois entre le versement et la perte (vide si le prêt n'est pas perdu)
    CASE WHEN LoanStatus = 'CHGOFF' THEN date_diff('month', CAST(FirstDisbursementDate AS DATE), CAST(ChargeOffDate AS DATE)) END AS mois_avant_perte,
    CASE WHEN LoanStatus = 'P I F' THEN date_diff('month', CAST(FirstDisbursementDate AS DATE), CAST(PaidInFullDate AS DATE)) END AS mois_avant_solde
FROM uniques
WHERE LoanStatus NOT IN ('CANCLD', 'COMMIT')
  AND FirstDisbursementDate IS NOT NULL
  AND NOT (LoanStatus = 'CHGOFF' AND ChargeOffDate IS NULL)
""")
# rangé par empreinte : le fichier est identique à chaque lancement
con.sql(f"COPY (SELECT * FROM prets ORDER BY cle) TO '{(R / 'data/02_propre/prets.parquet').as_posix()}'")

un = lambda sql: con.sql(sql).fetchall()[0][0]
lignes = [
    ("lignes brutes", un("SELECT count(*) FROM brut")),
    ("lignes identiques retirées", un("SELECT count(*) FROM brut") - un("SELECT count(*) FROM uniques")),
    ("annulés ou jamais versés", un("SELECT count(*) FROM uniques WHERE LoanStatus IN ('CANCLD','COMMIT')")),
    ("sans date de versement ou de perte", un("SELECT count(*) FROM uniques WHERE LoanStatus NOT IN ('CANCLD','COMMIT')") - un("SELECT count(*) FROM prets")),
    ("prêts retenus", un("SELECT count(*) FROM prets")),
    ("dernier versement 2010-2019", un("SELECT max(date_versement) FROM prets")),
    ("prêts 2010-2014 versés depuis moins de 120 mois", un("SELECT count(*) FROM prets WHERE annee BETWEEN 2010 AND 2014 AND date_versement > DATE '2016-09-30'")),
]
with open(R / "tables/controles_donnees.csv", "w", encoding="utf-8") as f:
    f.write("controle,valeur\n" + "\n".join(f"{a},{b}" for a, b in lignes) + "\n")
for a, b in lignes:
    print(f"{a:50} {b}")
