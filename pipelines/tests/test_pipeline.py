from finops import pipeline


def test_pipeline_complet(tmp_path, monkeypatch, spark):
    monkeypatch.setenv("LAKE_ROOT", str(tmp_path / "lake"))
    comptes = pipeline.executer()
    assert comptes == {"cout_par_centre": 4, "cout_par_service": 4, "couts_partages": 1}
    assert spark.read.parquet(str(tmp_path / "lake/vault/hub_ressource")).count() == 6
