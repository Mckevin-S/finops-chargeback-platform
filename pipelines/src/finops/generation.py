"""Exports de facturation simulés (un mois) pour AWS, Azure et GCP, avec une ressource partagée."""
from __future__ import annotations

import csv
import json
import random
from datetime import date, timedelta
from pathlib import Path

CENTRES = ["CREDIT", "MARCHES", "ASSURANCE"]


def generer(dossier: Path, mois: date = date(2027, 3, 1), graine: int = 5) -> dict[str, Path]:
    rnd = random.Random(graine)
    dossier.mkdir(parents=True, exist_ok=True)
    jours = [mois + timedelta(days=i) for i in range(28)]
    f = {"aws": dossier / "aws_cur.csv", "azure": dossier / "azure.csv", "gcp": dossier / "gcp.jsonl"}
    with open(f["aws"], "w", newline="", encoding="utf-8") as fa:
        w = csv.writer(fa)
        w.writerow(["lineItem/UsageAccountId", "lineItem/UsageStartDate", "lineItem/ResourceId",
                    "lineItem/UnblendedCost", "lineItem/CurrencyCode", "product/ProductName", "product/region",
                    "resourceTags/user:centre_cout"])
        for j in jours:
            for c in CENTRES:
                w.writerow(["111122223333", f"{j}T00:00:00Z", f"i-{c.lower()}", f"{rnd.uniform(20, 60):.2f}", "USD",
                            "Amazon Elastic Compute Cloud", "eu-west-3", c.lower()])
            w.writerow(["111122223333", f"{j}T00:00:00Z", "cluster-k8s-prod", "150.00", "USD",
                        "Amazon Elastic Kubernetes Service", "eu-west-3", "partage"])
    with open(f["azure"], "w", newline="", encoding="utf-8") as fz:
        w = csv.writer(fz)
        w.writerow(["SubscriptionId", "Date", "ResourceId", "MeterCategory", "ResourceLocation",
                    "CostInBillingCurrency", "BillingCurrency", "Tags"])
        for j in jours:
            w.writerow(["sub-01", j.isoformat(), "/rg/marches/sql", "SQL Database", "francecentral",
                        f"{rnd.uniform(30, 40):.2f}", "EUR", json.dumps({"centre_cout": "MARCHES"})])
    with open(f["gcp"], "w", encoding="utf-8") as fg:
        for j in jours:
            fg.write(json.dumps({"project": {"id": "prj-data"}, "service": {"description": "BigQuery"},
                                 "resource": {"name": "bq/credit"}, "location": {"region": "europe-west9"},
                                 "usage_start_time": f"{j}T00:00:00Z", "cost": round(rnd.uniform(5, 9), 3),
                                 "currency": "EUR", "labels": [{"key": "centre_cout", "value": "credit"}]}) + "\n")
    return f
