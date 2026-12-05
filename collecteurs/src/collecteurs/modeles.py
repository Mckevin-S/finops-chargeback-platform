"""Normalisation des événements Jenkins et GitHub Actions, coût d'exécution et score de risque SARIF."""
from __future__ import annotations

import os
from dataclasses import asdict, dataclass
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

# Tarifs à la minute, en euros (paramétrables) : runner GitHub Linux, agent Jenkins sur VM.
TARIFS_MINUTE = {
    "github": Decimal(os.environ.get("TARIF_GITHUB_MINUTE_EUR", "0.0074")),
    "jenkins": Decimal(os.environ.get("TARIF_JENKINS_MINUTE_EUR", "0.0050")),
}


@dataclass(frozen=True)
class Execution:
    source: str
    depot: str
    branche: str
    identifiant: str
    statut: str
    debut: datetime
    duree_s: int

    @property
    def cout_eur(self) -> Decimal:
        minutes = Decimal(max(1, -(-self.duree_s // 60)))  # facturation à la minute entamée
        return (minutes * TARIFS_MINUTE[self.source]).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

    def document(self) -> dict:
        d = asdict(self)
        d["cout_eur"] = str(self.cout_eur)
        d["_id"] = f"{self.source}:{self.depot}:{self.identifiant}"
        d["mois"] = self.debut.strftime("%Y-%m")
        return d


def depuis_github(evt: dict) -> Execution | None:
    """Événement webhook `workflow_run` ; seules les exécutions terminées sont retenues."""
    run = evt.get("workflow_run") or {}
    if evt.get("action") != "completed" or not run:
        return None
    debut = datetime.fromisoformat(run["run_started_at"])
    fin = datetime.fromisoformat(run["updated_at"])
    return Execution("github", evt["repository"]["full_name"], run["head_branch"], str(run["id"]),
                     run.get("conclusion") or "inconnu", debut, int((fin - debut).total_seconds()))


def depuis_jenkins(build: dict, depot: str) -> Execution:
    """JSON de l'API Jenkins (`/job/<nom>/<n>/api/json`) : timestamp et duration en millisecondes."""
    branche = next((p.get("value") for a in build.get("actions", []) if a
                    for p in a.get("parameters", []) if p.get("name") == "BRANCH"), "inconnue")
    return Execution("jenkins", depot, branche, str(build["number"]), (build.get("result") or "EN_COURS").lower(),
                     datetime.fromtimestamp(build["timestamp"] / 1000).astimezone(),
                     int(build["duration"] / 1000))


POIDS = {"error": 10, "warning": 3, "note": 1}
OUTILS_SECRETS = {"gitleaks", "trufflehog"}


def resume_sarif(sarif: dict) -> dict[str, int]:
    """Compte les résultats par niveau ; un secret détecté compte à part (poids fort)."""
    resume = {"error": 0, "warning": 0, "note": 0, "secrets": 0}
    for run in sarif.get("runs", []):
        outil = run.get("tool", {}).get("driver", {}).get("name", "").lower()
        for r in run.get("results", []):
            if outil in OUTILS_SECRETS:
                resume["secrets"] += 1
            else:
                niveau = r.get("level", "warning")
                resume[niveau if niveau in POIDS else "warning"] += 1
    return resume


def score_risque(resume: dict[str, int]) -> int:
    """0 = aucune alerte ; 100 = risque maximal. Un seul secret exposé suffit à atteindre 50."""
    brut = sum(POIDS[k] * resume.get(k, 0) for k in POIDS) + 50 * resume.get("secrets", 0)
    return min(100, brut)
