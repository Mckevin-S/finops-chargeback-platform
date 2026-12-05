from unittest.mock import MagicMock

from publication.bigquery import publier


def test_charge_chaque_mart_dans_sa_partition(tmp_path):
    for d in ("cout_par_centre", "cout_par_service"):
        (tmp_path / "marts" / d).mkdir(parents=True)
        (tmp_path / "marts" / d / "part-0.parquet").write_bytes(b"PAR1")
    client = MagicMock()
    tables = publier(client, "projet-demo", "finops", str(tmp_path), "2027-03-01")
    assert tables == ["projet-demo.finops.cout_par_centre_20270301",
                      "projet-demo.finops.cout_par_service_20270301"]
    assert client.load_table_from_file.call_count == 2


def test_mart_absent_ignore(tmp_path):
    assert publier(MagicMock(), "p", "d", str(tmp_path), "2027-03-01") == []
