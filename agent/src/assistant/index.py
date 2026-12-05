"""Découpage du corpus, vecteurs denses (TF-IDF réduit par SVD) et stockage : mémoire ou PostgreSQL + pgvector.

Les vecteurs sont calculés localement : aucune donnée n'est envoyée à un service externe pour l'indexation.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer

DIMENSION = 64


@dataclass(frozen=True)
class Passage:
    source: str
    titre: str
    texte: str


def decouper(dossier: Path) -> list[Passage]:
    """Un passage par section Markdown (titre de niveau 2) : unité de citation lisible."""
    passages = []
    for f in sorted(dossier.glob("*.md")):
        for bloc in re.split(r"\n(?=## )", f.read_text(encoding="utf-8")):
            lignes = bloc.strip().splitlines()
            if not lignes:
                continue
            titre = lignes[0].lstrip("# ").strip()
            texte = " ".join(ln.strip() for ln in lignes[1:] if ln.strip())
            if texte:
                passages.append(Passage(f.name, titre, texte))
    return passages


class Vectoriseur:
    def __init__(self, passages: list[Passage]):
        textes = [f"{p.titre}. {p.texte}" for p in passages]
        n_comp = max(2, min(DIMENSION, len(textes) - 1))
        self.modele = make_pipeline(TfidfVectorizer(strip_accents="unicode", sublinear_tf=True, ngram_range=(1, 2)),
                                    TruncatedSVD(n_components=n_comp, random_state=0), Normalizer())
        self.matrice = self.modele.fit_transform(textes)
        self.dimension = n_comp

    def encoder(self, texte: str) -> np.ndarray:
        return self.modele.transform([texte])[0]


class IndexMemoire:
    def __init__(self, passages: list[Passage]):
        self.passages = passages
        self.vect = Vectoriseur(passages)

    def chercher(self, question: str, k: int = 3) -> list[tuple[Passage, float]]:
        scores = self.vect.matrice @ self.vect.encoder(question)
        ordre = np.argsort(-scores)[:k]
        return [(self.passages[i], float(scores[i])) for i in ordre if scores[i] > 0.05]


class IndexPgvector(IndexMemoire):
    """Même vectoriseur, recherche par distance cosinus dans PostgreSQL (extension pgvector)."""

    def __init__(self, passages: list[Passage], url: str):
        super().__init__(passages)
        import psycopg
        from pgvector.psycopg import register_vector

        self.cx = psycopg.connect(url, autocommit=True)
        self.cx.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(self.cx)
        d = self.vect.dimension
        self.cx.execute("DROP TABLE IF EXISTS passage")
        # d est un entier calculé localement (dimension du vecteur), jamais une saisie utilisateur
        ddl = f"CREATE TABLE passage (id serial PRIMARY KEY, source text, titre text, texte text, embedding vector({int(d)}))"
        self.cx.execute(ddl)  # nosemgrep
        with self.cx.cursor() as cur:
            for p, v in zip(passages, self.vect.matrice):
                cur.execute("INSERT INTO passage (source, titre, texte, embedding) VALUES (%s, %s, %s, %s)",
                            (p.source, p.titre, p.texte, np.asarray(v, dtype=np.float32)))

    def chercher(self, question: str, k: int = 3) -> list[tuple[Passage, float]]:
        q = np.asarray(self.vect.encoder(question), dtype=np.float32)
        lignes = self.cx.execute("SELECT source, titre, texte, 1 - (embedding <=> %s) AS score FROM passage "
                                 "ORDER BY embedding <=> %s LIMIT %s", (q, q, k)).fetchall()
        return [(Passage(s, t, x), float(sc)) for s, t, x, sc in lignes if sc > 0.05]
