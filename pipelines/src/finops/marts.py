"""Marts FinOps : coût par centre et par mois (avant allocation des ressources partagées), coût par service."""
from __future__ import annotations

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def cout_par_centre(focus: DataFrame) -> DataFrame:
    return (focus.groupBy("mois", "centre_cout")
            .agg(F.sum("cout_eur").cast("decimal(14,2)").alias("cout_eur"), F.count("*").alias("nb_lignes"))
            .orderBy("mois", "centre_cout"))


def cout_par_service(focus: DataFrame) -> DataFrame:
    return (focus.groupBy("mois", "fournisseur", "service")
            .agg(F.sum("cout_eur").cast("decimal(14,2)").alias("cout_eur"))
            .orderBy(F.desc("cout_eur")))


def couts_partages(focus: DataFrame) -> DataFrame:
    """Lignes à répartir par le job Scala d'allocation (étiquette PARTAGE), agrégées par ressource et mois."""
    return (focus.where(F.col("centre_cout") == "PARTAGE")
            .groupBy("mois", "ressource").agg(F.sum("cout_eur").cast("decimal(14,2)").alias("cout_eur")))
