"""Preuve que la durée du prêt a été modifiée après la perte (prêts versés, 2010-2016)."""
from pathlib import Path
import pandas as pd

R = Path(__file__).resolve().parents[1]
d = pd.read_parquet(R / "data/02_propre/prets.parquet")
d = d[d.annee.between(2010, 2016)]
d["issue"] = d.statut.map({"P I F": "Remboursé", "CHGOFF": "Passé en perte", "EXEMPT": "En cours"})
t = d.assign(ronde=d.duree_mois % 12 == 0).groupby("issue").ronde.agg(prets="size", part_ronde="mean")
t.to_csv(R / "tables/piege_duree.csv"); print(t.round(3))
