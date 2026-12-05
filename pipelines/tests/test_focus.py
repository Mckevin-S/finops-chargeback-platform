from decimal import Decimal
from pathlib import Path

import pytest
from pyspark.sql import functions as F

from finops import focus, marts
from finops.generation import generer


@pytest.fixture(scope="module")
def lignes(spark, tmp_path_factory):
    d = tmp_path_factory.mktemp("exports")
    f = generer(Path(d))
    taux = spark.createDataFrame([("EUR", 1.0), ("USD", 0.92)], "devise STRING, vers_eur DOUBLE")
    return focus.normaliser(spark, {k: str(v) for k, v in f.items()}, taux).cache()


def test_trois_fournisseurs_normalises(lignes):
    par_fournisseur = {r.fournisseur: r["count"] for r in lignes.groupBy("fournisseur").count().collect()}
    assert par_fournisseur == {"AWS": 112, "Azure": 28, "GCP": 28}
    assert {r.centre_cout for r in lignes.select("centre_cout").distinct().collect()} == {
        "CREDIT", "MARCHES", "ASSURANCE", "PARTAGE"}


def test_conversion_en_euros(lignes):
    ligne = lignes.where("ressource = 'cluster-k8s-prod'").first()
    assert ligne.cout_eur == Decimal("138.00")  # 150 USD × 0,92


def test_devise_sans_taux_bloquante(spark, lignes):
    taux = spark.createDataFrame([("EUR", 1.0)], "devise STRING, vers_eur DOUBLE")
    with pytest.raises(ValueError, match="USD"):
        focus.en_euros(lignes.drop("cout_eur", "mois"), taux)


def test_marts_coherents(lignes):
    total = lignes.agg(F.sum("cout_eur")).first()[0]
    par_centre = marts.cout_par_centre(lignes)
    assert par_centre.agg(F.sum("cout_eur")).first()[0] == total
    partages = marts.couts_partages(lignes).collect()
    assert len(partages) == 1 and partages[0].cout_eur == Decimal("3864.00")  # 28 × 138


def test_etiquette_vide_non_attribuee(spark, tmp_path):
    csv = tmp_path / "aws.csv"
    csv.write_text("lineItem/UsageAccountId,lineItem/UsageStartDate,lineItem/ResourceId,lineItem/UnblendedCost,"
                   "lineItem/CurrencyCode,product/ProductName,product/region,resourceTags/user:centre_cout\n"
                   "1,2027-03-01T00:00:00Z,r,1.00,EUR,S3,eu,\n", encoding="utf-8")
    assert focus.aws(spark, str(csv)).first().centre_cout == "NON-ATTRIBUE"
