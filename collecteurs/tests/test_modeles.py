import json
from decimal import Decimal
from pathlib import Path

from collecteurs.modeles import depuis_github, depuis_jenkins, resume_sarif, score_risque

EX = Path(__file__).parent / "exemples"


def test_github_minute_entamee_facturee():
    e = depuis_github(json.loads((EX / "github_workflow_run.json").read_text()))
    assert e.duree_s == 750 and e.statut == "success" and e.branche == "main"
    assert e.cout_eur == Decimal("0.0962")  # 13 minutes × 0,0074 €
    assert e.document()["mois"] == "2027-03"


def test_github_evenement_non_termine_ignore():
    assert depuis_github({"action": "requested", "workflow_run": {"id": 1}}) is None


def test_jenkins():
    e = depuis_jenkins(json.loads((EX / "jenkins_build.json").read_text()), "finops-chargeback-platform")
    assert e.statut == "failure" and e.branche == "develop" and e.duree_s == 185
    assert e.cout_eur == Decimal("0.0200")  # 4 minutes × 0,005 €


def test_sarif_et_score():
    r = resume_sarif(json.loads((EX / "resultats.sarif").read_text()))
    assert r == {"error": 1, "warning": 3, "note": 1, "secrets": 0}
    assert score_risque(r) == 20
    assert score_risque({"secrets": 1}) == 50
    assert score_risque({"error": 50}) == 100
