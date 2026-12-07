"""API : POST /questions {question} → réponse et sources."""
from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel, Field

from assistant.explication import expliquer, recuperer_ecarts
from assistant.index import IndexMemoire, IndexPgvector, decouper
from assistant.reponse import repondre


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class ReponseApi(BaseModel):
    reponse: str
    sources: list[str]
    mode: str


etat: dict = {}


@asynccontextmanager
async def cycle_de_vie(app: FastAPI):
    corpus = Path(os.environ.get("ASSISTANT_CORPUS", Path(__file__).resolve().parents[2] / "corpus"))
    passages = decouper(corpus)
    url = os.environ.get("ASSISTANT_DB_URL")
    etat["index"] = IndexPgvector(passages, url) if url else IndexMemoire(passages)
    try:
        yield
    finally:
        etat.clear()


app = FastAPI(title="agent-facture", version="0.7.0", lifespan=cycle_de_vie)


@app.post("/questions", response_model=ReponseApi)
def question(q: Question) -> ReponseApi:
    r = repondre(q.question, etat["index"].chercher(q.question))
    return ReponseApi(reponse=r.texte, sources=r.sources, mode=r.mode)


class DemandeExplication(BaseModel):
    centre_cout: str = Field(pattern=r"^[A-Za-z0-9-]{1,40}$")
    mois: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")


@app.post("/explications", response_model=ReponseApi)
def explication(d: DemandeExplication) -> ReponseApi:
    ecarts = recuperer_ecarts(d.centre_cout.upper(), d.mois, etat.get("billing"))
    texte = expliquer(d.centre_cout.upper(), d.mois, ecarts)
    regles = etat["index"].chercher("étiquetage ressources partagées répartition")
    return ReponseApi(reponse=texte, sources=["billing-ingest – écarts par service"]
                      + [f"{p.source} – {p.titre}" for p, _ in regles[:1]], mode="calcul")
