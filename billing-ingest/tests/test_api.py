from pathlib import Path

from fastapi.testclient import TestClient

from billing.api import app

EX = Path(__file__).parent / "exemples"


def _importer(c, fournisseur, fichier):
    return c.post(f"/imports/{fournisseur}", files={"fichier": (fichier, (EX / fichier).read_bytes())})


def test_import_idempotent_et_consommation_par_centre():
    with TestClient(app) as c:
        r = _importer(c, "aws", "aws_cur.csv").json()
        assert r["lignes_lues"] == 3 and r["lignes_nouvelles"] == 3
        assert r["total_eur"] == "120.06"  # 92.00 + 18.86 + 9.20
        assert r["non_attribue_eur"] == "18.86"
        assert _importer(c, "aws", "aws_cur.csv").json()["lignes_nouvelles"] == 0
        _importer(c, "azure", "azure.csv")
        _importer(c, "gcp", "gcp.jsonl")
        mars = {x["centre_cout"]: x["consomme_eur"] for x in c.get("/consommations", params={"mois": "2027-03"}).json()}
        assert mars == {"CREDIT": "104.35", "MARCHES": "250.00", "NON-ATTRIBUE": "69.95"}
        assert c.get("/consommations/credit/2027-04").json()["consomme_eur"] == "9.20"
        assert c.get("/consommations/INCONNU/2027-03").json()["consomme_eur"] == "0.00"


def test_erreurs():
    with TestClient(app) as c:
        assert c.post("/imports/oracle", files={"fichier": ("x.csv", b"a")}).status_code == 422
        assert c.post("/imports/aws", files={"fichier": ("x.csv", b"a,b\n1,2\n")}).status_code == 422
        assert c.get("/consommations", params={"mois": "mars"}).status_code == 400


def test_ecarts_mois_sur_mois():
    with TestClient(app) as c:
        _importer(c, "aws", "aws_cur.csv")
        e = c.get("/ecarts/credit/2027-04").json()
        assert e == [{"fournisseur": "AWS", "service": "Amazon Elastic Compute Cloud", "mois_precedent": "92.00",
                      "mois_courant": "9.20", "ecart": "-82.80"}]
