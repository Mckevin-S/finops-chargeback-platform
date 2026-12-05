"""Exporte les modèles dbt (DuckDB) en CSV pour le rapport Power BI : python powerbi/export_powerbi.py dbt/finops.duckdb"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb

TABLES = ["kpi_finops", "fct_refacturation", "cle_repartition"]


def exporter(base: str, sortie: Path) -> list[Path]:
    sortie.mkdir(parents=True, exist_ok=True)
    cx = duckdb.connect(base, read_only=True)
    fichiers = []
    for t in TABLES:
        f = sortie / f"{t}.csv"
        # t provient de la liste fixe TABLES, f d'un chemin local : aucune entrée externe
        cx.execute(f"COPY (SELECT * FROM {t}) TO '{f}' (HEADER, DELIMITER ';')")  # nosemgrep
        fichiers.append(f)
    return fichiers


if __name__ == "__main__":
    for f in exporter(sys.argv[1], Path(__file__).parent / "donnees"):
        print(f)
