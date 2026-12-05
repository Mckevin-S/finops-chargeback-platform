"""API de collecte : webhooks GitHub (signature HMAC vérifiée), builds Jenkins, analyses SARIF, synthèse."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
from contextlib import asynccontextmanager
from decimal import Decimal
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Query, Request
from pydantic import BaseModel

from collecteurs.modeles import depuis_github, depuis_jenkins, resume_sarif, score_risque


class SyntheseDepot(BaseModel):
    depot: str
    executions: int
    echecs: int
    cout_eur: Decimal
    score_risque: int


etat: dict = {}


def base_mongo():
    from pymongo import MongoClient

    return MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))["finops_pipelines"]


@asynccontextmanager
async def cycle_de_vie(app: FastAPI):
    etat.setdefault("db", base_mongo())
    yield


app = FastAPI(title="collecteurs", version="0.5.0", lifespan=cycle_de_vie)


def _verifier_signature(corps: bytes, signature: str | None) -> None:
    secret = os.environ.get("GITHUB_WEBHOOK_SECRET")
    if not secret:
        raise HTTPException(503, "GITHUB_WEBHOOK_SECRET non configuré")
    attendu = "sha256=" + hmac.new(secret.encode(), corps, hashlib.sha256).hexdigest()
    if not signature or not hmac.compare_digest(attendu, signature):
        raise HTTPException(401, "signature invalide")


@app.post("/evenements/github", status_code=202)
async def webhook_github(requete: Request, x_hub_signature_256: Annotated[str | None, Header()] = None):
    corps = await requete.body()
    _verifier_signature(corps, x_hub_signature_256)
    execution = depuis_github(json.loads(corps))
    if execution is None:
        return {"retenu": False}
    etat["db"].executions.replace_one({"_id": execution.document()["_id"]}, execution.document(), upsert=True)
    return {"retenu": True, "cout_eur": str(execution.cout_eur)}


@app.post("/evenements/jenkins", status_code=202)
async def build_jenkins(requete: Request, depot: Annotated[str, Query(min_length=1)]):
    execution = depuis_jenkins(await requete.json(), depot)
    etat["db"].executions.replace_one({"_id": execution.document()["_id"]}, execution.document(), upsert=True)
    return {"retenu": True, "cout_eur": str(execution.cout_eur)}


@app.post("/analyses/{depot:path}", status_code=202)
async def analyse_sarif(depot: str, requete: Request):
    resume = resume_sarif(await requete.json())
    etat["db"].analyses.replace_one({"_id": depot}, {"_id": depot, **resume, "score": score_risque(resume)},
                                    upsert=True)
    return {**resume, "score": score_risque(resume)}


@app.get("/pipelines", response_model=list[SyntheseDepot])
def synthese(mois: Annotated[str, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")]):
    par_depot: dict[str, dict] = {}
    for e in etat["db"].executions.find({"mois": mois}):
        s = par_depot.setdefault(e["depot"], {"executions": 0, "echecs": 0, "cout": Decimal(0)})
        s["executions"] += 1
        s["echecs"] += e["statut"] in ("failure", "failed")
        s["cout"] += Decimal(e["cout_eur"])
    scores = {a["_id"]: a["score"] for a in etat["db"].analyses.find({"_id": {"$in": list(par_depot)}})}
    return [SyntheseDepot(depot=d, executions=s["executions"], echecs=s["echecs"],
                          cout_eur=s["cout"].quantize(Decimal("0.01")), score_risque=scores.get(d, 0))
            for d, s in sorted(par_depot.items())]
