"""Télécharge les prêts SBA 7(a) (domaine public) et note l'empreinte de chaque fichier.

Source : U.S. Small Business Administration, https://data.sba.gov/dataset/7a-504-foia
Lancer depuis la racine du dépôt : python scripts/01_telecharger.py
"""
import csv
import hashlib
import urllib.request
from pathlib import Path

BRUT = Path(__file__).resolve().parents[1] / "data" / "01_brut"
BASE = "https://data.sba.gov/sites/default/files/uploaded_resources/"
FICHIERS = ["FOIA_7a_FY2000_FY2009_asof_260930.csv", "FOIA_7a_FY2010_FY2019_asof_260930.csv",
            "7a_504_foia_data_dictionary.xlsx"]

BRUT.mkdir(parents=True, exist_ok=True)
lignes = []
for nom in FICHIERS:
    chemin = BRUT / nom
    if not chemin.exists():
        print("téléchargement :", nom)
        urllib.request.urlretrieve(BASE + nom, chemin)
    with open(chemin, "rb") as f:
        empreinte = hashlib.file_digest(f, "sha256").hexdigest()
    lignes.append([nom, BASE + nom, chemin.stat().st_size, empreinte])
with open(BRUT.parent / "sources.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["fichier", "adresse", "octets", "sha256"])
    w.writerows(lignes)
print("ok,", len(lignes), "fichiers")
