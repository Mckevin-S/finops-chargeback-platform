"""API d'import : POST /imports/{aws|azure|gcp} (fichier), GET /consommations?mois=AAAA-MM."""
from __future__ import annotations

import os
import re
from contextlib import asynccontextmanager
from decimal import Decimal
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, Path, Query, UploadFile
from pydantic import BaseModel

from billing import stockage
from billing.change import CacheChange, TauxIntrouvable
from billing.focus import LECTEURS, FormatInvalide

MOIS = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
TAILLE_MAX = 20 * 1024 * 1024


class ResultatImport(BaseModel):
    fournisseur: str
    lignes_lues: int
    lignes_nouvelles: int
    total_eur: Decimal
    non_attribue_eur: Decimal


class Consommation(BaseModel):
    centre_cout: str
    mois: str
    consomme_eur: Decimal


etat: dict = {}


@asynccontextmanager
async def cycle_de_vie(app: FastAPI):
    etat["db"] = stockage.moteur()
    etat["change"] = CacheChange(os.environ.get("CHANGE_DB", ":memory:"))
    yield
    etat.clear()


app = FastAPI(title="billing-ingest", version="0.2.0", lifespan=cycle_de_vie)


@app.get("/sante")
def sante() -> dict:
    return {"statut": "OK"}


@app.post("/imports/{fournisseur}", response_model=ResultatImport)
async def importer(fournisseur: Annotated[str, Path(pattern="^(aws|azure|gcp)$")],
                   fichier: Annotated[UploadFile, File()]):
    brut = await fichier.read()
    if len(brut) > TAILLE_MAX:
        raise HTTPException(413, "fichier trop volumineux (20 Mo maximum)")
    try:
        lignes = LECTEURS[fournisseur](brut.decode("utf-8-sig"))
        converties = [(l, etat["change"].en_euros(l.cout_origine, l.devise, l.date_facturation)) for l in lignes]
    except (FormatInvalide, TauxIntrouvable, UnicodeDecodeError) as e:
        raise HTTPException(422, str(e)) from e
    nouvelles = stockage.inserer(etat["db"], converties)
    total = sum((eur for _, eur in converties), Decimal(0))
    non_attribue = sum((eur for l, eur in converties if l.centre_cout == "NON-ATTRIBUE"), Decimal(0))
    return ResultatImport(fournisseur=fournisseur, lignes_lues=len(lignes), lignes_nouvelles=nouvelles,
                          total_eur=total, non_attribue_eur=non_attribue)


def _verifier_mois(mois: str) -> None:
    if not MOIS.match(mois):
        raise HTTPException(400, "mois invalide, format attendu AAAA-MM")


@app.get("/consommations", response_model=list[Consommation])
def consommations(mois: Annotated[str, Query()]):
    _verifier_mois(mois)
    return [Consommation(centre_cout=c, mois=mois, consomme_eur=v)
            for c, v in sorted(stockage.consommation(etat["db"], mois).items())]


@app.get("/consommations/{centre}/{mois}", response_model=Consommation)
def consommation_centre(centre: str, mois: str):
    _verifier_mois(mois)
    v = stockage.consommation(etat["db"], mois, centre.upper()).get(centre.upper(), Decimal("0.00"))
    return Consommation(centre_cout=centre.upper(), mois=mois, consomme_eur=v)
