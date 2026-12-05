"""Prévision de fin de mois : régression linéaire du coût cumulé, rétro-test suivi dans MLflow.

On ajuste coût_cumulé(jour) sur les jours écoulés et on extrapole au dernier jour du mois.
L'erreur est mesurée en rejouant la méthode sur les mois passés (prévision à mi-mois vs réalisé).
"""
from __future__ import annotations

import calendar
import os
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
from sklearn.linear_model import LinearRegression

CENT = Decimal("0.01")


@dataclass(frozen=True)
class Prevision:
    jours_observes: int
    jours_du_mois: int
    consomme: Decimal
    projection_fin_de_mois: Decimal
    budget: Decimal | None
    depassement_prevu: bool
    marge_eur: Decimal | None


def prevoir(couts_journaliers: list[float], annee: int, mois: int, budget: Decimal | None = None) -> Prevision:
    """`couts_journaliers[i]` = coût du jour i+1 ; au moins 3 jours observés pour extrapoler."""
    n = len(couts_journaliers)
    total_jours = calendar.monthrange(annee, mois)[1]
    if n < 3:
        raise ValueError("au moins 3 jours de données sont nécessaires")
    if n > total_jours:
        raise ValueError("plus de jours observés que de jours dans le mois")
    cumul = np.cumsum(couts_journaliers)
    x = np.arange(1, n + 1).reshape(-1, 1)
    modele = LinearRegression().fit(x, cumul)
    projection = max(float(modele.predict([[total_jours]])[0]), float(cumul[-1]))
    proj = Decimal(str(projection)).quantize(CENT, ROUND_HALF_UP)
    consomme = Decimal(str(float(cumul[-1]))).quantize(CENT, ROUND_HALF_UP)
    return Prevision(n, total_jours, consomme, proj, budget,
                     budget is not None and proj > budget,
                     None if budget is None else (budget - proj).quantize(CENT))


def retro_test(historique: list[list[float]], suivre: bool = True) -> float:
    """Erreur absolue moyenne en % : prévision faite au 15 du mois comparée au total réalisé."""
    erreurs = []
    for serie in historique:
        prev = prevoir(serie[:15], 2027, 1, None).projection_fin_de_mois
        reel = Decimal(str(sum(serie)))
        erreurs.append(abs(float(prev - reel)) / float(reel))
    mape = float(np.mean(erreurs))
    if suivre:
        import mlflow

        os.environ.setdefault("MLFLOW_ALLOW_FILE_STORE", "true")
        mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", "file:./mlruns"))
        mlflow.set_experiment("prevision-couts")
        with mlflow.start_run(run_name="regression-cumul"):
            mlflow.log_params({"methode": "LinearRegression sur coût cumulé", "jour_de_prevision": 15})
            mlflow.log_metric("mape", mape)
            mlflow.log_metric("nb_mois", len(historique))
    return mape
