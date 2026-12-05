"""Data Vault 2.0 : hubs (clés métier), liens, satellites historisés par hashdiff ; chargement idempotent."""
from __future__ import annotations

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def cle(*colonnes: str):
    """Clé de hachage normalisée (trim, majuscules) – identique à la macro dbt hash_cle."""
    return F.md5(F.concat_ws("||", *[F.upper(F.trim(F.col(c).cast("string"))) for c in colonnes]))


def hub(df: DataFrame, cle_metier: str, nom_hk: str, existant: DataFrame | None = None) -> DataFrame:
    nouveau = (df.select(F.upper(F.trim(F.col(cle_metier))).alias(cle_metier), "source", "date_chargement")
               .withColumn(nom_hk, cle(cle_metier))
               .dropDuplicates([nom_hk]))
    if existant is not None:
        nouveau = nouveau.join(existant.select(nom_hk), nom_hk, "left_anti")
        return existant.unionByName(nouveau)
    return nouveau


def lien(df: DataFrame, a: str, b: str, nom_lk: str) -> DataFrame:
    return (df.select(a, b, "source", "date_chargement")
            .withColumn(nom_lk, cle(a, b))
            .withColumn(f"hk_{a}", cle(a)).withColumn(f"hk_{b}", cle(b))
            .dropDuplicates([nom_lk]))


def satellite(df: DataFrame, cle_metier: list[str], attributs: list[str], nom_hk: str,
              existant: DataFrame | None = None) -> DataFrame:
    """N'ajoute une ligne que si les attributs ont changé (hashdiff) depuis la dernière version connue."""
    nouveau = (df.withColumn(nom_hk, cle(*cle_metier))
               .withColumn("hashdiff", cle(*attributs))
               .select(nom_hk, "hashdiff", *attributs, "source", "date_chargement")
               .dropDuplicates([nom_hk, "hashdiff"]))
    if existant is not None:
        nouveau = nouveau.join(existant.select(nom_hk, "hashdiff"), [nom_hk, "hashdiff"], "left_anti")
        return existant.unionByName(nouveau)
    return nouveau
