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
from billing.prevision import prevoir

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
    try:
        yield
    finally:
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
        converties = [(ln, etat["change"].en_euros(ln.cout_origine, ln.devise, ln.date_facturation)) for ln in lignes]
    except (FormatInvalide, TauxIntrouvable, UnicodeDecodeError) as e:
        raise HTTPException(422, str(e)) from e
    nouvelles = stockage.inserer(etat["db"], converties)
    total = sum((eur for _, eur in converties), Decimal(0))
    non_attribue = sum((eur for ln, eur in converties if ln.centre_cout == "NON-ATTRIBUE"), Decimal(0))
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


class PrevisionReponse(BaseModel):
    centre_cout: str
    mois: str
    jours_observes: int
    consomme: Decimal
    projection_fin_de_mois: Decimal
    budget: Decimal | None
    depassement_prevu: bool
    marge_eur: Decimal | None


@app.get("/previsions/{centre}/{mois}", response_model=PrevisionReponse)
def prevision(centre: str, mois: str, budget: Annotated[Decimal | None, Query(gt=0)] = None):
    _verifier_mois(mois)
    serie = stockage.couts_journaliers(etat["db"], mois, centre.upper())
    try:
        p = prevoir(serie, int(mois[:4]), int(mois[5:]), budget)
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    d = {k: v for k, v in p.__dict__.items() if k != "jours_du_mois"}
    return PrevisionReponse(centre_cout=centre.upper(), mois=mois, **d)


class EcartService(BaseModel):
    fournisseur: str
    service: str
    mois_precedent: Decimal
    mois_courant: Decimal
    ecart: Decimal


def _mois_precedent(mois: str) -> str:
    a, m = int(mois[:4]), int(mois[5:])
    return f"{a - (m == 1)}-{(m - 2) % 12 + 1:02d}"


@app.get("/ecarts/{centre}/{mois}", response_model=list[EcartService])
def ecarts(centre: str, mois: str):
    """Écart par service entre le mois demandé et le précédent, du plus fort au plus faible (en valeur absolue)."""
    _verifier_mois(mois)
    courant = stockage.cout_par_service(etat["db"], mois, centre.upper())
    precedent = stockage.cout_par_service(etat["db"], _mois_precedent(mois), centre.upper())
    zero = Decimal("0.00")
    lignes = [EcartService(fournisseur=f, service=sv, mois_precedent=precedent.get((f, sv), zero),
                           mois_courant=courant.get((f, sv), zero),
                           ecart=courant.get((f, sv), zero) - precedent.get((f, sv), zero))
              for f, sv in sorted(set(courant) | set(precedent))]
    return sorted(lignes, key=lambda e: abs(e.ecart), reverse=True)
