from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from billing.api import app
from billing.prevision import prevoir, retro_test


def test_tendance_lineaire_extrapolee():
    p = prevoir([100.0] * 10, 2027, 3, budget=Decimal(2500))
    assert p.projection_fin_de_mois == Decimal("3100.00")  # 31 jours × 100 €
    assert p.depassement_prevu is True and p.marge_eur == Decimal("-600.00")


def test_projection_jamais_inferieure_au_consomme():
    p = prevoir([500.0, 1.0, 1.0, 1.0], 2027, 2)
    assert p.projection_fin_de_mois >= p.consomme


def test_donnees_insuffisantes():
    with pytest.raises(ValueError):
        prevoir([1.0, 2.0], 2027, 3)


def test_retro_test_et_suivi_mlflow(tmp_path, monkeypatch):
    import random

    monkeypatch.setenv("MLFLOW_TRACKING_URI", f"file:{tmp_path / 'mlruns'}")
    rnd = random.Random(3)
    historique = [[100 + rnd.uniform(-10, 10) for _ in range(31)] for _ in range(6)]
    mape = retro_test(historique)
    assert mape < 0.05
    assert any((tmp_path / "mlruns").rglob("mape"))


def test_api_prevision():
    lignes = "\n".join(
        f"1,2027-03-{j:02d}T00:00:00Z,i-1,100.00,EUR,EC2,eu,credit" for j in range(1, 11))
    entete = ("lineItem/UsageAccountId,lineItem/UsageStartDate,lineItem/ResourceId,lineItem/UnblendedCost,"
              "lineItem/CurrencyCode,product/ProductName,product/region,resourceTags/user:centre_cout\n")
    with TestClient(app) as c:
        c.post("/imports/aws", files={"fichier": ("cur.csv", (entete + lignes).encode())})
        r = c.get("/previsions/credit/2027-03", params={"budget": "3000"}).json()
        assert r["projection_fin_de_mois"] == "3100.00" and r["depassement_prevu"] is True
        assert c.get("/previsions/marches/2027-03").status_code == 422
