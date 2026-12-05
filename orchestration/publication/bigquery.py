"""Publication des marts Parquet dans BigQuery (jeu `finops`), une table par jour d'arrêté.

Sans BQ_PROJECT, le script s'arrête proprement (mode local) : aucun identifiant cloud n'est requis pour la démo.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

TABLES = {"cout_par_centre": "cout_par_centre", "cout_par_service": "cout_par_service"}


def publier(client, projet: str, jeu: str, racine: str, date_arrete: str) -> list[str]:
    from google.cloud import bigquery

    publiees = []
    for dossier, table in TABLES.items():
        fichiers = sorted(Path(racine, "marts", dossier).glob("*.parquet"))
        if not fichiers:
            continue
        cible = f"{projet}.{jeu}.{table}_{date_arrete.replace('-', '')}"  # tables journalières (pas de colonne date)
        config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.PARQUET,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )
        for f in fichiers:
            with open(f, "rb") as flux:
                client.load_table_from_file(flux, cible, job_config=config).result()
                config.write_disposition = bigquery.WriteDisposition.WRITE_APPEND
        publiees.append(cible)
    return publiees


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--date-arrete", required=True)
    args = a.parse_args()
    projet = os.environ.get("BQ_PROJECT")
    if not projet:
        print("BQ_PROJECT absent : publication BigQuery ignorée (mode local)")
        return
    from google.cloud import bigquery

    tables = publier(bigquery.Client(project=projet), projet, os.environ.get("BQ_DATASET", "finops"),
                     os.environ.get("LAKE_ROOT", "lake"), args.date_arrete)
    print("Publiées :", ", ".join(tables))


if __name__ == "__main__":
    main()
