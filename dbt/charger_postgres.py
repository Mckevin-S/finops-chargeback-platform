"""Charge les marts Parquet du lakehouse dans PostgreSQL (schéma `lake`) pour dbt + Elementary.

Elementary ne prend pas en charge DuckDB : la CI exécute donc dbt sur PostgreSQL.
    python charger_postgres.py $LAKE_ROOT marts/cout_par_centre marts/couts_partages marts/cout_par_service
Connexion par les variables standard PGHOST, PGPORT, PGUSER, PGPASSWORD, PGDATABASE.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text


def url() -> str:
    e = os.environ
    return (f"postgresql+psycopg://{e.get('PGUSER', 'postgres')}:{e.get('PGPASSWORD', '')}@"
            f"{e.get('PGHOST', 'localhost')}:{e.get('PGPORT', '5432')}/{e.get('PGDATABASE', 'postgres')}")


def charger(racine: str, chemins: list[str]) -> dict[str, int]:
    moteur = create_engine(url())
    with moteur.begin() as cx:
        cx.execute(text("CREATE SCHEMA IF NOT EXISTS lake"))
    comptes = {}
    for chemin in chemins:
        df = pd.read_parquet(Path(racine) / chemin)
        table = chemin.replace("/", "__")
        df.to_sql(table, moteur, schema="lake", if_exists="replace", index=False)
        comptes[table] = len(df)
    return comptes


if __name__ == "__main__":
    for table, n in charger(sys.argv[1], sys.argv[2:]).items():
        print(f"lake.{table} : {n} lignes")
