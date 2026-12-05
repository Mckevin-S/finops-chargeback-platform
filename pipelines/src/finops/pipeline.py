"""Exécution : exports → FOCUS (€) → Data Vault → marts. Utilisé par Airflow et Databricks."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pyspark.sql import functions as F

from finops import focus, marts, vault
from finops.generation import generer
from finops.session import racine, spark

TAUX = [("EUR", 1.0), ("USD", 0.92), ("GBP", 1.17)]


def executer(entree: str | None = None, date_chargement: str = "2027-03-31") -> dict[str, int]:
    s = spark("pipeline-finops")
    r = racine()
    if entree is None:
        entree = str(Path(r) / "exports")
        generer(Path(entree))
    chemins = {"aws": f"{entree}/aws_cur.csv", "azure": f"{entree}/azure.csv", "gcp": f"{entree}/gcp.jsonl"}
    taux = s.createDataFrame(TAUX, "devise STRING, vers_eur DOUBLE").withColumn("vers_eur", F.col("vers_eur").cast("decimal(10,6)"))
    lignes = focus.normaliser(s, chemins, taux).withColumn("source", F.col("fournisseur")) \
        .withColumn("date_chargement", F.lit(date_chargement).cast("date"))
    lignes.write.mode("overwrite").partitionBy("mois").parquet(f"{r}/focus/lignes")
    vault.hub(lignes, "ressource", "hk_ressource").write.mode("overwrite").parquet(f"{r}/vault/hub_ressource")
    vault.satellite(lignes, ["ressource"], ["service", "region", "centre_cout"], "hk_ressource") \
        .write.mode("overwrite").parquet(f"{r}/vault/sat_ressource")
    sorties = {"cout_par_centre": marts.cout_par_centre(lignes), "cout_par_service": marts.cout_par_service(lignes),
               "couts_partages": marts.couts_partages(lignes)}
    for nom, df in sorties.items():
        df.write.mode("overwrite").parquet(f"{r}/marts/{nom}")
    return {nom: df.count() for nom, df in sorties.items()}


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--entree")
    a.add_argument("--date-chargement", default="2027-03-31")
    args = a.parse_args()
    print(executer(args.entree, args.date_chargement), file=sys.stderr)


if __name__ == "__main__":
    main()
