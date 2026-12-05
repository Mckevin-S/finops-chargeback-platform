import hashlib
import hmac
from pathlib import Path

import mongomock
import pytest
from fastapi.testclient import TestClient

from collecteurs import api

EX = Path(__file__).parent / "exemples"
SECRET = "secret-de-test"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", SECRET)
    api.etat["db"] = mongomock.MongoClient()["finops_pipelines"]
    with TestClient(api.app) as c:
        yield c
    api.etat.clear()


def _signer(corps: bytes) -> str:
    return "sha256=" + hmac.new(SECRET.encode(), corps, hashlib.sha256).hexdigest()


def test_webhook_signe_idempotent_et_synthese(client):
    corps = (EX / "github_workflow_run.json").read_bytes()
    for _ in range(2):  # GitHub peut renvoyer le même événement
        assert client.post("/evenements/github", content=corps,
                           headers={"X-Hub-Signature-256": _signer(corps)}).json()["retenu"]
    client.post("/analyses/Mckevin-S/credit-risk-lakehouse", content=(EX / "resultats.sarif").read_bytes())
    s = client.get("/pipelines", params={"mois": "2027-03"}).json()
    assert s == [{"depot": "Mckevin-S/credit-risk-lakehouse", "executions": 1, "echecs": 0,
                  "cout_eur": "0.10", "score_risque": 20}]


def test_signature_invalide_refusee(client):
    corps = (EX / "github_workflow_run.json").read_bytes()
    assert client.post("/evenements/github", content=corps, headers={"X-Hub-Signature-256": "sha256=faux"}).status_code == 401
    assert client.post("/evenements/github", content=corps).status_code == 401


def test_jenkins_et_echecs(client):
    client.post("/evenements/jenkins", params={"depot": "finops"}, content=(EX / "jenkins_build.json").read_bytes())
    s = client.get("/pipelines", params={"mois": "2027-02"}).json()
    assert s[0]["echecs"] == 1 and s[0]["score_risque"] == 0
    assert client.get("/pipelines", params={"mois": "2027-13"}).status_code == 422
