from pathlib import Path
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from assistant import api
from assistant.explication import expliquer
from assistant.index import IndexMemoire, decouper

CORPUS = Path(__file__).resolve().parents[1] / "corpus"
ECARTS = [
    {"fournisseur": "AWS", "service": "Amazon EKS", "mois_precedent": "1000.00", "mois_courant": "1450.00", "ecart": "450.00"},
    {"fournisseur": "GCP", "service": "BigQuery", "mois_precedent": "0.00", "mois_courant": "120.00", "ecart": "120.00"},
    {"fournisseur": "Azure", "service": "SQL Database", "mois_precedent": "80.00", "mois_courant": "0.00", "ecart": "-80.00"},
    {"fournisseur": "AWS", "service": "S3", "mois_precedent": "10.00", "mois_courant": "10.40", "ecart": "0.40"},
]


def test_explication_des_ecarts():
    t = expliquer("CREDIT", "2027-04", ECARTS)
    assert t.startswith("Le coût de CREDIT a augmenté de 490.40 € en 2027-04")
    assert "Amazon EKS (AWS) : +450.00 € (1000.00 → 1450.00 €)." in t
    assert "Nouveau poste : BigQuery (GCP), 120.00 €." in t
    assert "Poste disparu : SQL Database (Azure), -80.00 €." in t
    assert "S3" not in t  # sous le seuil d'un euro, et au-delà des trois premiers écarts


def test_aucun_cout():
    assert "Aucun coût" in expliquer("X", "2027-04", [])


def test_recherche_regles():
    index = IndexMemoire(decouper(CORPUS))
    assert index.chercher("pourquoi un coût est non attribué ?")[0][0].titre == "Étiquetage obligatoire"


def test_api_explication(monkeypatch):
    monkeypatch.delenv("ASSISTANT_DB_URL", raising=False)
    monkeypatch.setenv("ASSISTANT_CORPUS", str(CORPUS))
    billing = MagicMock()
    billing.get.return_value.json.return_value = ECARTS
    with TestClient(api.app) as c:
        api.etat["billing"] = billing
        r = c.post("/explications", json={"centre_cout": "credit", "mois": "2027-04"}).json()
        assert r["mode"] == "calcul" and "490.40" in r["reponse"]
        billing.get.assert_called_with("/ecarts/CREDIT/2027-04")
        assert c.post("/explications", json={"centre_cout": "credit", "mois": "avril"}).status_code == 422
        q = c.post("/questions", json={"question": "comment sont convertis les dollars ?"}).json()
        assert q["sources"][0].endswith("Conversion des devises")
