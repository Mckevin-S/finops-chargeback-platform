"""« Explique ma facture » : lit les écarts par service dans billing-ingest et les traduit en phrases."""
from __future__ import annotations

import os
from decimal import Decimal

import httpx


def recuperer_ecarts(centre: str, mois: str, client: httpx.Client | None = None) -> list[dict]:
    c = client or httpx.Client(base_url=os.environ.get("BILLING_URL", "http://localhost:8001"), timeout=10)
    r = c.get(f"/ecarts/{centre}/{mois}")
    r.raise_for_status()
    return r.json()


def expliquer(centre: str, mois: str, ecarts: list[dict], seuil_eur: Decimal = Decimal("1.00")) -> str:
    if not ecarts:
        return f"Aucun coût facturé à {centre} sur {mois} ni le mois précédent."
    total = sum(Decimal(e["ecart"]) for e in ecarts)
    sens = "augmenté" if total > 0 else "baissé" if total < 0 else "est resté stable"
    phrases = [f"Le coût de {centre} a {sens} de {abs(total):.2f} € en {mois} par rapport au mois précédent."
               if total else f"Le coût de {centre} est resté stable en {mois}."]
    for e in ecarts[:3]:
        d = Decimal(e["ecart"])
        if abs(d) < seuil_eur:
            continue
        if Decimal(e["mois_precedent"]) == 0:
            phrases.append(f"Nouveau poste : {e['service']} ({e['fournisseur']}), {Decimal(e['mois_courant']):.2f} €.")
        elif Decimal(e["mois_courant"]) == 0:
            phrases.append(f"Poste disparu : {e['service']} ({e['fournisseur']}), -{Decimal(e['mois_precedent']):.2f} €.")
        else:
            phrases.append(f"{e['service']} ({e['fournisseur']}) : {'+' if d > 0 else ''}{d:.2f} € "
                           f"({Decimal(e['mois_precedent']):.2f} → {Decimal(e['mois_courant']):.2f} €).")
    return " ".join(phrases)
