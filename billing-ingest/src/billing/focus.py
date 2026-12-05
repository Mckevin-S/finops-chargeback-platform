"""Normalisation des exports de facturation vers un sous-ensemble de la spécification FinOps FOCUS 1.1.

Chaque fournisseur a son format ; la sortie est toujours une `LigneFocus` en euros.
Le centre de coût vient de l'étiquette `centre_cout` (tag AWS/Azure, label GCP) ; sans étiquette : NON-ATTRIBUE.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

NON_ATTRIBUE = "NON-ATTRIBUE"


@dataclass(frozen=True)
class LigneFocus:
    fournisseur: str          # ProviderName
    compte: str               # SubAccountId
    service: str              # ServiceName
    ressource: str            # ResourceId
    region: str               # RegionId
    date_facturation: date    # ChargePeriodStart (jour)
    cout_origine: Decimal     # BilledCost dans la devise de facturation
    devise: str               # BillingCurrency
    centre_cout: str          # étiquette d'allocation

    def empreinte(self) -> str:
        """Identifiant stable d'une ligne : rejouer un import n'ajoute pas de doublon."""
        brut = "|".join([self.fournisseur, self.compte, self.service, self.ressource, self.region,
                         self.date_facturation.isoformat(), str(self.cout_origine), self.devise, self.centre_cout])
        return hashlib.sha256(brut.encode()).hexdigest()


class FormatInvalide(ValueError):
    pass


def _centre(valeur: str | None) -> str:
    v = (valeur or "").strip().upper()
    return v or NON_ATTRIBUE


def _decimal(v: str, contexte: str) -> Decimal:
    try:
        return Decimal(v)
    except Exception as e:
        raise FormatInvalide(f"montant illisible ({contexte}) : {v!r}") from e


def lire_aws_cur(contenu: str) -> list[LigneFocus]:
    lignes = []
    for n, r in enumerate(csv.DictReader(io.StringIO(contenu)), start=2):
        try:
            lignes.append(LigneFocus(
                "AWS", r["lineItem/UsageAccountId"], r["product/ProductName"], r["lineItem/ResourceId"],
                r.get("product/region", ""), date.fromisoformat(r["lineItem/UsageStartDate"][:10]),
                _decimal(r["lineItem/UnblendedCost"], f"ligne {n}"), r["lineItem/CurrencyCode"],
                _centre(r.get("resourceTags/user:centre_cout"))))
        except KeyError as e:
            raise FormatInvalide(f"colonne AWS CUR manquante : {e.args[0]}") from e
    return lignes


def lire_azure(contenu: str) -> list[LigneFocus]:
    lignes = []
    for n, r in enumerate(csv.DictReader(io.StringIO(contenu)), start=2):
        try:
            tags = json.loads(r.get("Tags") or "{}")
            lignes.append(LigneFocus(
                "Azure", r["SubscriptionId"], r["MeterCategory"], r["ResourceId"], r.get("ResourceLocation", ""),
                date.fromisoformat(r["Date"][:10]), _decimal(r["CostInBillingCurrency"], f"ligne {n}"),
                r["BillingCurrency"], _centre(tags.get("centre_cout"))))
        except KeyError as e:
            raise FormatInvalide(f"colonne Azure manquante : {e.args[0]}") from e
        except json.JSONDecodeError as e:
            raise FormatInvalide(f"étiquettes Azure illisibles ligne {n}") from e
    return lignes


def lire_gcp(contenu: str) -> list[LigneFocus]:
    """Export de facturation BigQuery au format JSON Lines (une ligne par enregistrement)."""
    lignes = []
    for n, brut in enumerate(contenu.splitlines(), start=1):
        if not brut.strip():
            continue
        try:
            r = json.loads(brut)
            labels = {x["key"]: x["value"] for x in r.get("labels", [])}
            lignes.append(LigneFocus(
                "GCP", r["project"]["id"], r["service"]["description"], r.get("resource", {}).get("name", ""),
                r.get("location", {}).get("region", ""), date.fromisoformat(r["usage_start_time"][:10]),
                _decimal(str(r["cost"]), f"ligne {n}"), r["currency"], _centre(labels.get("centre_cout"))))
        except (KeyError, json.JSONDecodeError) as e:
            raise FormatInvalide(f"enregistrement GCP invalide ligne {n}") from e
    return lignes


LECTEURS = {"aws": lire_aws_cur, "azure": lire_azure, "gcp": lire_gcp}
