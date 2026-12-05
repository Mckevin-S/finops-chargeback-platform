"""Normalisation FOCUS en Spark des trois formats d'export, conversion en euros par jointure sur les taux."""
from __future__ import annotations

from functools import reduce

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

COLONNES = ["fournisseur", "compte", "service", "ressource", "region", "date_facturation", "cout_origine",
            "devise", "centre_cout"]


def _centre(col):
    return F.coalesce(F.nullif(F.upper(F.trim(col)), F.lit("")), F.lit("NON-ATTRIBUE"))


def aws(spark: SparkSession, chemin: str) -> DataFrame:
    d = spark.read.option("header", True).csv(chemin)
    return d.select(F.lit("AWS").alias("fournisseur"), F.col("`lineItem/UsageAccountId`").alias("compte"),
                    F.col("`product/ProductName`").alias("service"), F.col("`lineItem/ResourceId`").alias("ressource"),
                    F.col("`product/region`").alias("region"),
                    F.to_date(F.substring("`lineItem/UsageStartDate`", 1, 10)).alias("date_facturation"),
                    F.col("`lineItem/UnblendedCost`").cast("decimal(14,4)").alias("cout_origine"),
                    F.col("`lineItem/CurrencyCode`").alias("devise"),
                    _centre(F.col("`resourceTags/user:centre_cout`")).alias("centre_cout"))


def azure(spark: SparkSession, chemin: str) -> DataFrame:
    d = spark.read.option("header", True).option("escape", '"').csv(chemin)
    tags = F.from_json("Tags", "map<string,string>")
    return d.select(F.lit("Azure").alias("fournisseur"), F.col("SubscriptionId").alias("compte"),
                    F.col("MeterCategory").alias("service"), F.col("ResourceId").alias("ressource"),
                    F.col("ResourceLocation").alias("region"), F.to_date("Date").alias("date_facturation"),
                    F.col("CostInBillingCurrency").cast("decimal(14,4)").alias("cout_origine"),
                    F.col("BillingCurrency").alias("devise"), _centre(tags.getItem("centre_cout")).alias("centre_cout"))


def gcp(spark: SparkSession, chemin: str) -> DataFrame:
    d = spark.read.json(chemin)
    centre = F.filter("labels", lambda x: x["key"] == "centre_cout")
    return d.select(F.lit("GCP").alias("fournisseur"), F.col("project.id").alias("compte"),
                    F.col("service.description").alias("service"), F.coalesce("resource.name", F.lit("")).alias("ressource"),
                    F.col("location.region").alias("region"),
                    F.to_date(F.substring("usage_start_time", 1, 10)).alias("date_facturation"),
                    F.col("cost").cast("decimal(14,4)").alias("cout_origine"), F.col("currency").alias("devise"),
                    _centre(F.element_at(centre, 1)["value"]).alias("centre_cout"))


def en_euros(lignes: DataFrame, taux: DataFrame) -> DataFrame:
    """`taux` : devise, vers_eur. Une devise sans taux fait échouer le job (pas de coût silencieusement perdu)."""
    j = lignes.join(F.broadcast(taux), "devise", "left")
    manquantes = [r.devise for r in j.where(F.col("vers_eur").isNull()).select("devise").distinct().collect()]
    if manquantes:
        raise ValueError(f"taux de change manquant pour : {sorted(manquantes)}")
    return j.withColumn("cout_eur", F.round(F.col("cout_origine") * F.col("vers_eur"), 2).cast("decimal(14,2)")) \
        .drop("vers_eur")


def normaliser(spark: SparkSession, chemins: dict[str, str], taux: DataFrame) -> DataFrame:
    lecteurs = {"aws": aws, "azure": azure, "gcp": gcp}
    union = reduce(DataFrame.unionByName, [lecteurs[k](spark, v).select(*COLONNES) for k, v in chemins.items()])
    return en_euros(union, taux).withColumn("mois", F.date_format("date_facturation", "yyyy-MM"))
