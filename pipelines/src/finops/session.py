from __future__ import annotations

import os

from pyspark.sql import SparkSession


def spark(nom: str = "finops") -> SparkSession:
    """Session locale par défaut ; LAKE_ROOT peut viser HDFS (hdfs://namenode:8020/lake) ou un volume Databricks."""
    return (SparkSession.builder.appName(nom)
            .master(os.environ.get("SPARK_MASTER", "local[2]"))
            .config("spark.sql.session.timeZone", "Europe/Paris")
            .config("spark.sql.shuffle.partitions", "4")
            .config("spark.ui.enabled", "false")
            .getOrCreate())


def racine() -> str:
    return os.environ.get("LAKE_ROOT", "lake")
